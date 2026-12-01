#!/usr/bin/env python3
"""Compara as skills GEIN-CCEE instaladas com o catálogo publicado e avisa o que tem versão nova.

Não instala atualizações. Pode gravar catálogo e tentativas no cache do usuário.
Sem rede ou sem acesso ao catálogo, explica e sai com 0.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

CATALOG_URL = "https://raw.githubusercontent.com/mrayoub/eric_skills/main/catalog.json"
CACHE = Path.home() / ".cache" / "eric-skills" / "catalog.json"
CACHE_SECONDS = 24 * 3600
CODEX_TEMP_ROOT = (Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "Temp"
                   if os.name == "nt" else Path("/tmp"))
VERSION_LINE = re.compile(r'^  version: "(\d+)\.(\d+)\.(\d+)"$', re.M)
AUTHOR = re.compile(r'^  author: "GEIN-CCEE"$', re.M)
EXCLUDED_DIRS = {"__pycache__", "node_modules"}
EXCLUDED_FILES = {".DS_Store"}
TOKEN_HOSTS = {"raw.githubusercontent.com", "api.github.com"}
ATTEMPT_STATES = {"started", "checked", "unavailable"}


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old = urllib.parse.urlsplit(req.full_url)
        new = urllib.parse.urlsplit(newurl)
        if new.scheme != "https":
            raise ValueError("redirecionamento do catálogo para URL sem HTTPS recusado")
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None and new.hostname != old.hostname:
            redirected.remove_header("Authorization")
        return redirected


# Mesma regra de _TOOLS/build_catalog.py (este script é distribuído sem _TOOLS).
def distributable_files(skill_dir: Path) -> list[Path]:
    files = []
    # Ordena pelas partes do caminho, com maiúsculas distintas: o Windows compara caminhos sem diferenciar
    # maiúsculas, o que mudaria a ordem e o hash. Assim a ordem é a mesma em qualquer sistema.
    for path in sorted(skill_dir.rglob("*"), key=lambda item: item.relative_to(skill_dir).parts):
        rel = path.relative_to(skill_dir)
        if not path.is_file() or path.name in EXCLUDED_FILES or path.suffix == ".pyc":
            continue
        if any(part in EXCLUDED_DIRS for part in rel.parts) or rel.parts[0] == "evals":
            continue
        files.append(path)
    return files


def skill_hash(skill_dir: Path) -> str:
    lines = []
    for path in distributable_files(skill_dir):
        data = path.read_bytes()
        if path == skill_dir / "SKILL.md":
            data = VERSION_LINE.sub("  version: \"\"", data.decode("utf-8")).encode("utf-8")
        lines.append(f"{path.relative_to(skill_dir).as_posix()} {hashlib.sha256(data).hexdigest()}")
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def installed(paths: list[Path]) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for base in paths:
        for skill in sorted(p.resolve() for p in base.iterdir() if (p / "SKILL.md").is_file()):
            try:
                text = (skill / "SKILL.md").read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            if AUTHOR.search(text) and VERSION_LINE.search(text):
                found.setdefault(skill.name, skill)
    return found


def load_catalog(source: str, refresh: bool) -> dict:
    if source.startswith("http://"):
        raise ValueError("catálogo remoto exige HTTPS")
    if not source.startswith("https://"):
        return json.loads(Path(source).read_text(encoding="utf-8"))
    if source == CATALOG_URL and not refresh and CACHE.is_file() and time.time() - CACHE.stat().st_mtime < CACHE_SECONDS:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    request = urllib.request.Request(source, headers={"User-Agent": "eric-skills-check"})
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    host = urllib.parse.urlsplit(source).hostname
    if token and host in TOKEN_HOSTS:
        request.add_header("Authorization", f"Bearer {token}")
    opener = urllib.request.build_opener(SafeRedirectHandler())
    with opener.open(request, timeout=5) as response:
        data = response.read()
    catalog = json.loads(data)
    if source == CATALOG_URL:
        try:
            CACHE.parent.mkdir(parents=True, exist_ok=True)
            CACHE.write_bytes(data)
        except OSError:
            pass
    return catalog


def as_tuple(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def session_identity(explicit: str | None) -> str | None:
    """Use a identidade da conversa, nunca a de um turno ou processo."""
    value = explicit if explicit is not None else (
        f"codex:{os.environ['CODEX_THREAD_ID']}" if os.environ.get("CODEX_THREAD_ID") else "")
    value = value.strip()
    host, separator, identity = value.partition(":")
    if (not separator or not host.strip() or not identity.strip()
            or any(char in value for char in ("$", "{", "}", "<", ">", "\n", "\r", "\x00"))):
        return None
    return value


def attempt_data(state: str) -> dict:
    return {"schema_version": 1, "state": state, "updated_at": time.time()}


def validate_attempt(path: Path, *, allow_empty: bool = False) -> None:
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("registro de sessão não é um arquivo regular")
    raw = path.read_text(encoding="utf-8")
    # O vencedor pode ainda estar escrevendo a reserva inicial.
    if allow_empty and not raw.strip():
        return
    record = json.loads(raw)
    if (not isinstance(record, dict) or type(record.get("schema_version")) is not int
            or record["schema_version"] != 1 or not isinstance(record.get("state"), str)
            or record["state"] not in ATTEMPT_STATES):
        raise ValueError("estado de tentativa desconhecido")


def create_attempt_directory(root: Path, name: str, skill: Path) -> Path:
    root = root.resolve()
    if root == Path.cwd().resolve() or root.is_relative_to(skill.resolve()):
        raise PermissionError("área temporária fora do diretório de trabalho indisponível")
    directory = root / name
    directory.mkdir(mode=0o700, exist_ok=True)
    return directory


def codex_attempt_directory(skill: Path) -> Path:
    uid = os.getuid() if hasattr(os, "getuid") else None
    name = f"eric-skills-first-use-v1-{uid}" if uid is not None else "eric-skills-first-use-v1"
    # Preferir uma raiz fixa evita nova consulta se TMPDIR mudar ao retomar a conversa.
    try:
        directory = create_attempt_directory(CODEX_TEMP_ROOT, name, skill)
    except (FileNotFoundError, PermissionError):
        directory = create_attempt_directory(Path(tempfile.gettempdir()), name, skill)
    info = directory.lstat()
    if (not stat.S_ISDIR(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or (uid is not None and (info.st_uid != uid or info.st_mode & 0o077))):
        raise PermissionError("diretório do registro de sessão não é privativo")
    return directory


def reserve_attempt(identity: str, skill: Path) -> Path | None:
    """Criação exclusiva decide qual processo consulta; None indica repetição/limitação."""
    key = hashlib.sha256(json.dumps([identity, str(skill.resolve())],
                                   ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()
    filename = f"{key}.json"
    path = CACHE.parent / "first-use" / "v1" / filename
    try:
        if identity.startswith("codex:"):
            try:
                validate_attempt(path)
            except (OSError, ValueError, UnicodeError):
                pass  # Um registro antigo ilegível não impede a reserva no diretório atual.
            else:
                return None
            path = codex_attempt_directory(skill) / filename
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
        try:
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            validate_attempt(path, allow_empty=True)
            return None
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(attempt_data("started"), stream)
        return path
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"Não foi possível usar o registro de sessão ({type(exc).__name__}). "
              "A versão não foi confirmada; a tarefa pode continuar. "
              "Para tentar novamente, use a consulta manual.")
        return None


def finish_attempt(path: Path, state: str) -> None:
    """Substituição atômica preserva started se a gravação final falhar."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix="attempt-", suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(attempt_data(state), stream)
        os.replace(temporary, path)
    except OSError as exc:
        print(f"Não foi possível concluir o registro de sessão ({type(exc).__name__}). "
              "O resultado acima não ficou registrado como consulta concluída.")
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass  # Falha de limpeza do cache não impede a tarefa da skill.


def compare_skills(skills: dict[str, Path], source: str, refresh: bool) -> tuple[int, bool]:
    """Devolve contagem de updates e confirmação, separada dos códigos da CLI."""
    try:
        catalog = load_catalog(source, refresh)["skills"]
        if not isinstance(catalog, dict):
            raise ValueError("skills deve ser objeto")
        for name in skills:
            entry = catalog.get(name)
            if entry is not None and (not isinstance(entry, dict)
                    or not isinstance(entry.get("version"), str)
                    or not re.fullmatch(r"\d+\.\d+\.\d+", entry["version"])
                    or not isinstance(entry.get("sha256"), str)
                    or not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])):
                raise ValueError(f"entrada de versão inválida para {name}")
    except Exception as exc:  # rede, acesso privado, JSON ou versão inválidos
        print(f"Não foi possível ler o catálogo ({type(exc).__name__}: {exc}), "
              "e a versão não foi confirmada. "
              "Sem acesso ao repositório, defina GITHUB_TOKEN ou consulte quem mantém as skills.")
        return 0, False
    outdated = 0
    confirmed = True
    for name, skill in sorted(skills.items()):
        try:
            local = ".".join(VERSION_LINE.search((skill / "SKILL.md").read_text(encoding="utf-8")).groups())
            entry = catalog.get(name)
            if entry is None:
                confirmed = False
                print(f"{name}: instalada {local}; fora do catálogo")
            elif as_tuple(entry["version"]) > as_tuple(local):
                outdated += 1
                print(f"{name}: instalada {local}; disponível {entry['version']}")
            elif entry["version"] == local and entry["sha256"] != skill_hash(skill):
                print(f"{name}: {local} alterada localmente (difere da versão publicada)")
            else:
                print(f"{name}: atualizada ({local})")
        except (OSError, UnicodeDecodeError, AttributeError) as exc:
            confirmed = False
            print(f"{name}: não foi possível ler esta skill ({type(exc).__name__}); ignorada")
    if outdated:
        print("Para atualizar: `npx skills update` (instalação por npx) ou baixe os .skill na página de Releases.")
    return outdated, confirmed


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # UTF-8 também no console do Windows (cp1252)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", action="append", type=Path, default=[],
                        help="pasta com skills instaladas (pode repetir); padrão: a pasta desta skill")
    parser.add_argument("--catalog", default=CATALOG_URL, help="URL ou arquivo do catálogo")
    parser.add_argument("--refresh", action="store_true", help="ignora o cache de 24 h")
    parser.add_argument("--strict", action="store_true", help="sai com 1 se houver atualização")
    parser.add_argument("--once-per-session", action="store_true",
                        help="consulta só esta skill uma vez por conversa e instalação")
    parser.add_argument("--session-id", help="identidade estável host:id; padrão: codex:CODEX_THREAD_ID")
    args = parser.parse_args()
    if args.session_id is not None and not args.once_per_session:
        parser.error("--session-id exige --once-per-session")
    here = Path(__file__).resolve()
    if args.once_per_session:
        identity = session_identity(args.session_id)
        if identity is None:
            print("Não foi possível identificar a sessão. A versão não foi confirmada; "
                  "não invente um identificador por turno. Consulte o guia para seu ambiente.")
            return 0
        skill = here.parent.parent
        if here.parent.name != "scripts" or not (skill / "SKILL.md").is_file():
            print("Não foi possível identificar a skill desta sessão. "
                  "Execute scripts/check_updates.py dentro do pacote instalado.")
            return 0
        try:
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            text = ""
        if not AUTHOR.search(text) or not VERSION_LINE.search(text):
            print("Não foi possível identificar esta skill GEIN-CCEE; a versão não foi confirmada.")
            return 0
        skills = {skill.name: skill}
        attempt = reserve_attempt(identity, skill)
        if attempt is None:
            return 0
        outdated, confirmed = compare_skills(skills, args.catalog, args.refresh)
        finish_attempt(attempt, "checked" if confirmed else "unavailable")
        return 1 if outdated and args.strict else 0
    if here.parent.name == "scripts" and (here.parent.parent / "SKILL.md").is_file():
        default_path = here.parent.parent.parent
    else:
        default_path = here.parents[4] if len(here.parents) > 4 else Path.cwd()
    paths = args.path or [default_path]
    skills = installed([path for path in paths if path.is_dir()])
    if not skills:
        print("Nenhuma skill GEIN-CCEE encontrada nas pastas informadas.")
        return 0
    outdated, _ = compare_skills(skills, args.catalog, args.refresh)
    return 1 if outdated and args.strict else 0


if __name__ == "__main__":
    raise SystemExit(main())
