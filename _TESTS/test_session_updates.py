"""Consulta por conversa: contratos da CLI, estado e pacotes isolados, sem rede."""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "_DESIGN_SYSTEM/scripts/check_updates.py"
spec = importlib.util.spec_from_file_location("session_updates_test", SCRIPT)
CHECK = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CHECK)


class FirstUseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="eric first use ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cache = self.root / "user cache/catalog.json"
        self.session_temp = self.root / "session temp"
        self.session_temp.mkdir()
        self.skills = {}
        for name in ("workshop-4d", "relatorio-4d"):
            skill = self.root / "installed skills" / name
            (skill / "scripts").mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                f'---\nname: {name}\nmetadata:\n  author: "GEIN-CCEE"\n  version: "1.0.0"\n---\n',
                encoding="utf-8")
            shutil.copyfile(SCRIPT, skill / "scripts/check_updates.py")
            self.skills[name] = skill
        self.catalog = self.root / "catalog.json"
        self.catalog.write_text(json.dumps({"skills": {
            name: {"version": "1.0.0", "sha256": CHECK.skill_hash(skill)}
            for name, skill in self.skills.items()}}), encoding="utf-8")

    def run_check(self, *extra, skill="workshop-4d", session="test:conversation-A", once=True, env=None,
                  codex_temp_root=None):
        args = ["check_updates.py", "--catalog", str(self.catalog)]
        if once:
            args.append("--once-per-session")
        if session is not None:
            args.extend(["--session-id", session])
        args.extend(extra)
        output = io.StringIO()
        with mock.patch.object(CHECK, "__file__", str(self.skills[skill] / "scripts/check_updates.py")), \
                mock.patch.object(CHECK, "CACHE", self.cache), \
                mock.patch.object(CHECK, "CODEX_TEMP_ROOT", codex_temp_root or self.session_temp, create=True), \
                mock.patch.object(CHECK.tempfile, "gettempdir", return_value=str(self.session_temp)), \
                mock.patch.dict(os.environ, {"CODEX_THREAD_ID": "", "CODEX_SESSION_ID": "not-a-thread", **(env or {})}), \
                mock.patch.object(sys, "argv", args), contextlib.redirect_stdout(output):
            code = CHECK.main()
        return code, output.getvalue()

    def records(self):
        return [(p, json.loads(p.read_text(encoding="utf-8")))
                for p in self.cache.parent.rglob("*.json") if p != self.cache]

    def codex_records(self):
        return [(p, json.loads(p.read_text(encoding="utf-8"))) for p in self.session_temp.rglob("*.json")]

    def block_cache_writes(self):
        mkdir = Path.mkdir

        def checked_mkdir(path, *args, **kwargs):
            if path.is_relative_to(self.cache.parent):
                raise PermissionError("cache somente para leitura")
            return mkdir(path, *args, **kwargs)

        return mock.patch.object(Path, "mkdir", checked_mkdir)

    def cache_catalog(self, age, now):
        self.cache.parent.mkdir(exist_ok=True)
        shutil.copyfile(self.catalog, self.cache)
        os.utime(self.cache, (now - age, now - age))

    def test_first_use_only_current_skill(self):
        before = {p: p.read_bytes() for s in self.skills.values() for p in s.rglob("*") if p.is_file()}
        code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("workshop-4d: atualizada (1.0.0)", output)
        self.assertNotIn("relatorio-4d", output)
        records = self.records()
        self.assertEqual(len(records), 1)
        path, record = records[0]
        self.assertEqual(record["schema_version"], 1)
        self.assertEqual(record["state"], "checked")
        self.assertRegex(path.stem, r"^[a-f0-9]{64}$")
        self.assertNotIn("conversation-A", path.read_text())
        self.assertEqual(before, {p: p.read_bytes() for s in self.skills.values() for p in s.rglob("*") if p.is_file()})

    def test_repeat_does_not_read_catalog(self):
        self.run_check()
        self.catalog.unlink()
        with mock.patch.object(CHECK, "load_catalog", side_effect=AssertionError("repeated lookup")) as read:
            self.assertEqual(self.run_check(), (0, ""))
        read.assert_not_called()

    def test_other_skill_same_session(self):
        self.run_check()
        code, output = self.run_check(skill="relatorio-4d")
        self.assertEqual(code, 0)
        self.assertIn("relatorio-4d: atualizada", output)
        self.assertEqual(len(self.records()), 2)

    def test_other_session_same_skill(self):
        self.run_check()
        self.assertIn("atualizada", self.run_check(session="test:conversation-B")[1])
        self.assertEqual(len(self.records()), 2)
        self.assertEqual(self.run_check(), (0, ""))

    def test_codex_identity_and_explicit_override(self):
        code, output = self.run_check(session=None, env={"CODEX_THREAD_ID": "thread-A", "CODEX_TOOL_CALL_ID": "call-1"})
        self.assertEqual(code, 0)
        self.assertIn("atualizada", output)
        self.assertEqual(self.run_check(session=None, env={"CODEX_THREAD_ID": "thread-A", "CODEX_TOOL_CALL_ID": "call-2"}), (0, ""))
        self.assertIn("atualizada", self.run_check(session="claude:explicit", env={"CODEX_THREAD_ID": "thread-A"})[1])
        self.assertEqual(len(self.records()), 1)
        self.assertEqual(len(self.codex_records()), 1)

    def test_codex_reserves_outside_read_only_cache(self):
        for missing_default in (False, True):
            with self.subTest(fallback=missing_default), self.block_cache_writes():
                root = self.root / "absent system root" / "temp" if missing_default else self.session_temp
                code, output = self.run_check(session=None, env={"CODEX_THREAD_ID": f"thread-{missing_default}"},
                                              codex_temp_root=root)
                self.assertEqual(code, 0)
                self.assertIn("workshop-4d: atualizada", output)
        records = self.codex_records()
        self.assertEqual([record["state"] for _, record in records], ["checked", "checked"])
        self.assertEqual(self.records(), [])
        self.assertTrue(all(not path.is_relative_to(self.skills["workshop-4d"]) for path, _ in records))

    def test_codex_catalog_cache_age_boundary(self):
        now = int(time.time())
        for age in (23 * 3600, 24 * 3600):
            with self.subTest(age=age):
                self.cache_catalog(age, now)
                with self.block_cache_writes(), mock.patch.object(CHECK.time, "time", return_value=now), \
                        mock.patch.object(CHECK.urllib.request, "build_opener") as opener:
                    response = opener.return_value.open.return_value.__enter__.return_value
                    response.read.return_value = self.catalog.read_bytes()
                    code, output = self.run_check("--catalog", CHECK.CATALOG_URL, session=f"codex:age-{age}")
                self.assertEqual(code, 0)
                self.assertIn("workshop-4d: atualizada", output)
                if age < 24 * 3600:
                    opener.assert_not_called()
                else:
                    opener.return_value.open.assert_called_once()
        self.assertCountEqual((record["state"] for _, record in self.codex_records()), ["checked", "checked"])

    def test_codex_offline_without_fresh_catalog(self):
        for name in ("absent", "expired"):
            with self.subTest(cache=name):
                if name == "expired":
                    self.cache_catalog(25 * 3600, int(time.time()))
                with self.block_cache_writes(), mock.patch.object(CHECK.urllib.request, "build_opener") as opener:
                    fetch = opener.return_value.open
                    fetch.side_effect = urllib.error.URLError("rede bloqueada")
                    args = ("--catalog", CHECK.CATALOG_URL)
                    code, output = self.run_check(*args, session=f"codex:{name}")
                    self.assertEqual(code, 0)
                    self.assertIn("versão não foi confirmada", output)
                    self.assertNotIn("atualizada", output)
                    self.assertEqual(self.run_check(*args, session=f"codex:{name}"), (0, ""))
                    fetch.assert_called_once()
        self.assertCountEqual((record["state"] for _, record in self.codex_records()), ["unavailable", "unavailable"])

    def test_codex_existing_states_and_isolation(self):
        for state in ("checked", "unavailable", "started"):
            with self.subTest(state=state):
                options = {"session": f"codex:{state}"}
                if state == "started":
                    with mock.patch.object(CHECK, "load_catalog", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
                        self.run_check(**options)
                elif state == "unavailable":
                    self.run_check("--catalog", str(self.root / "absent.json"), **options)
                else:
                    self.run_check(**options)
                with mock.patch.object(CHECK, "load_catalog", side_effect=AssertionError("repeated lookup")) as read:
                    self.assertEqual(self.run_check(**options), (0, ""))
                    read.assert_not_called()
        self.assertIn("relatorio-4d: atualizada", self.run_check(skill="relatorio-4d", session="codex:checked")[1])
        self.assertIn("workshop-4d: atualizada", self.run_check(session="codex:new-conversation")[1])
        self.assertCountEqual((record["state"] for _, record in self.codex_records()),
                              ["checked", "unavailable", "started", "checked", "checked"])

    def test_codex_recognizes_legacy_marker_read_only(self):
        skill = self.skills["workshop-4d"].resolve()
        key = hashlib.sha256(json.dumps(["codex:legacy", str(skill)], ensure_ascii=False,
                                       separators=(",", ":")).encode("utf-8")).hexdigest()
        path = self.cache.parent / "first-use" / "v1" / f"{key}.json"
        path.parent.mkdir(parents=True)
        for state in ("checked", "unavailable", "started"):
            with self.subTest(state=state):
                original = json.dumps({"schema_version": 1, "state": state, "updated_at": 1})
                path.write_text(original, encoding="utf-8")
                with self.block_cache_writes(), mock.patch.object(CHECK, "load_catalog") as read:
                    self.assertEqual(self.run_check(session="codex:legacy"), (0, ""))
                    read.assert_not_called()
                self.assertEqual(path.read_text(encoding="utf-8"), original)
                self.assertEqual(self.codex_records(), [])
        path.write_bytes(b"")
        with self.block_cache_writes():
            self.assertIn("workshop-4d: atualizada", self.run_check(session="codex:legacy")[1])
        self.assertEqual([record["state"] for _, record in self.codex_records()], ["checked"])
        self.assertEqual(path.read_bytes(), b"")

    def test_codex_rejects_unusable_session_directory(self):
        self.assertIn("atualizada", self.run_check(session="codex:initial")[1])
        [(marker, _)] = self.codex_records()
        marker_dir = marker.parent
        marker_dir.rename(self.root / "retained-markers")
        skill = self.skills["workshop-4d"]
        before = set(skill.rglob("*"))

        def assert_refused(case):
            with mock.patch.object(CHECK, "load_catalog") as read:
                code, output = self.run_check(session=f"codex:{case}")
            self.assertEqual(code, 0)
            self.assertIn("versão não foi confirmada", output)
            self.assertEqual(set(skill.rglob("*")), before)
            self.assertEqual(list(marker_dir.rglob("*.json")), [])
            read.assert_not_called()

        with mock.patch.object(Path, "mkdir", side_effect=PermissionError("restricted")):
            assert_refused("inaccessible")
        target = self.root / "unexpected-target"
        target.mkdir()
        try:
            marker_dir.symlink_to(target, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                raise
        else:
            assert_refused("redirected")
            self.assertEqual(list(target.iterdir()), [])
            marker_dir.unlink()
        if hasattr(os, "getuid"):
            marker_dir.mkdir()
            info = marker_dir.lstat()
            lstat = Path.lstat

            def different_owner(path):
                if path == marker_dir:
                    return SimpleNamespace(st_uid=info.st_uid + 1, st_mode=info.st_mode)
                return lstat(path)

            with mock.patch.object(Path, "lstat", different_owner):
                assert_refused("foreign-owner")
            marker_dir.chmod(0o744)
            assert_refused("readable-by-others")


    def test_missing_or_placeholder_session(self):
        for value in (None, "", "  ", "${CLAUDE_SESSION_ID}", "claude:${CLAUDE_SESSION_ID}", "claude:"):
            with self.subTest(session=value), mock.patch.object(CHECK, "load_catalog") as read:
                code, output = self.run_check(session=value)
                self.assertEqual(code, 0)
                self.assertIn("sessão", output)
                self.assertNotIn("atualizada", output)
                self.assertEqual(self.records(), [])
                read.assert_not_called()

    def test_unavailable_is_recorded_once(self):
        self.catalog.unlink()
        code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("Não foi possível ler o catálogo", output)
        self.assertNotIn("atualizada", output)
        self.assertEqual(self.records()[0][1]["state"], "unavailable")
        self.assertEqual(self.run_check(), (0, ""))

    def test_started_is_not_confirmed(self):
        with mock.patch.object(CHECK, "load_catalog", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.run_check()
        self.assertEqual(self.records()[0][1]["state"], "started")
        self.assertEqual(self.run_check(), (0, ""))
        self.assertEqual(self.records()[0][1]["state"], "started")

    def concurrent_commands(self, session):
        counter = self.root / "lookups.txt"
        bootstrap = self.root / "invoke.py"
        bootstrap.write_text('''import importlib.util, pathlib, sys
spec = importlib.util.spec_from_file_location("checker", sys.argv.pop(1))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.CACHE = pathlib.Path(sys.argv.pop(1))
m.CODEX_TEMP_ROOT = pathlib.Path(sys.argv.pop(1))
counter = pathlib.Path(sys.argv.pop(1))
original = m.load_catalog
def lookup(*args):
    with counter.open("a", encoding="utf-8") as f:
        f.write("lookup\\n")
    return original(*args)
m.load_catalog = lookup
raise SystemExit(m.main())
''', encoding="utf-8")
        command = [sys.executable, str(bootstrap), str(self.skills["workshop-4d"] / "scripts/check_updates.py"),
                   str(self.cache), str(self.session_temp), str(counter), "--catalog", str(self.catalog),
                   "--once-per-session", "--session-id", session]
        env = {**os.environ, "TMPDIR": str(self.session_temp), "TEMP": str(self.session_temp)}
        processes = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
                     for _ in range(12)]
        outputs = [p.communicate(timeout=30) for p in processes]
        self.assertEqual([p.returncode for p in processes], [0] * 12, outputs)
        self.assertEqual(counter.read_text().splitlines(), ["lookup"])
        self.assertEqual(sum("atualizada" in out for out, _ in outputs), 1)
        self.assertEqual(sum(bool(out) for out, _ in outputs), 1, outputs)
        return command, env, counter

    def test_concurrent_processes_one_attempt(self):
        self.concurrent_commands("test:parallel")
        self.assertEqual(self.records()[0][1]["state"], "checked")

    def test_codex_concurrent_processes_and_resume(self):
        command, env, counter = self.concurrent_commands("codex:parallel")
        self.assertEqual(self.records(), [])
        self.assertEqual([record["state"] for _, record in self.codex_records()], ["checked"])
        next_temp = self.root / "new process temp"
        next_temp.mkdir()
        env.update(TMPDIR=str(next_temp), TEMP=str(next_temp))
        resumed = subprocess.run(command, env=env, capture_output=True, text=True, timeout=20)
        self.assertEqual((resumed.returncode, resumed.stdout, resumed.stderr), (0, "", ""))
        self.assertEqual(counter.read_text().splitlines(), ["lookup"])
        self.assertEqual(list(next_temp.iterdir()), [])

    def test_strict_outdated_is_checked(self):
        catalog = json.loads(self.catalog.read_text())
        catalog["skills"]["workshop-4d"]["version"] = "1.1.0"
        self.catalog.write_text(json.dumps(catalog))
        code, output = self.run_check("--strict")
        self.assertEqual(code, 1)
        self.assertIn("disponível 1.1.0", output)
        self.assertEqual(self.records()[0][1]["state"], "checked")
        self.assertEqual(self.run_check("--strict"), (0, ""))

    def test_manual_bypasses_marker_and_refresh_is_forwarded(self):
        self.run_check()
        with mock.patch.object(CHECK, "load_catalog", wraps=CHECK.load_catalog) as read:
            code, output = self.run_check("--refresh", once=False, session=None)
        self.assertEqual(code, 0)
        self.assertIn("workshop-4d: atualizada", output)
        self.assertIn("relatorio-4d: atualizada", output)
        self.assertTrue(read.call_args.args[1])
        self.assertEqual(len(self.records()), 1)

    def test_manual_refresh_bypasses_fresh_cache(self):
        self.run_check(session="codex:manual")
        self.cache_catalog(0, int(time.time()))
        with mock.patch.object(CHECK.urllib.request, "build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = self.catalog.read_bytes()
            code, output = self.run_check("--refresh", "--catalog", CHECK.CATALOG_URL,
                                          once=False, session=None, env={"CODEX_THREAD_ID": "manual"})
        self.assertEqual(code, 0)
        self.assertIn("workshop-4d: atualizada", output)
        opener.return_value.open.assert_called_once()
        self.assertEqual(len(self.codex_records()), 1)
        self.assertEqual(self.records(), [])

    def test_session_argument_requires_once_mode(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            self.run_check(once=False)
        self.assertEqual(error.exception.code, 2)

    def test_marker_io_failure(self):
        with mock.patch.object(CHECK.os, "open", side_effect=PermissionError("read-only")), \
                mock.patch.object(CHECK, "load_catalog") as read:
            code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("registro", output)
        self.assertNotIn("atualizada", output)
        read.assert_not_called()

    def test_corrupt_marker_is_not_confirmed(self):
        self.run_check()
        path = self.records()[0][0]
        path.write_text("invalid-json")
        with mock.patch.object(CHECK, "load_catalog") as read:
            code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("registro", output)
        self.assertNotIn("atualizada", output)
        self.assertEqual(path.read_text(), "invalid-json")
        read.assert_not_called()

    def test_malformed_catalog_is_unavailable(self):
        original = json.loads(self.catalog.read_text())
        invalid_entry = json.loads(self.catalog.read_text())
        invalid_entry["skills"]["workshop-4d"]["version"] = "bad-version"
        for index, catalog in enumerate(([], {"skills": []}, {"skills": {"workshop-4d": {}}}, invalid_entry)):
            with self.subTest(catalog=catalog):
                self.catalog.write_text(json.dumps(catalog))
                code, output = self.run_check(session=f"test:invalid-{index}")
                self.assertEqual(code, 0)
                self.assertIn("Não foi possível", output)
                self.assertNotIn("atualizada", output)
        self.assertEqual({r["state"] for _, r in self.records()}, {"unavailable"})
        self.catalog.write_text(json.dumps(original))

    def test_final_record_write_failure_keeps_started(self):
        with mock.patch.object(CHECK.os, "replace", side_effect=PermissionError("read-only")):
            code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("registro", output)
        self.assertEqual(self.records()[0][1]["state"], "started")
        self.assertEqual(self.run_check(), (0, ""))

    def test_invalid_record_shapes_do_not_crash(self):
        self.run_check()
        path = self.records()[0][0]
        invalid_records = [[], {"schema_version": 1, "state": ["checked"]},
                           {"schema_version": 1, "state": {}},
                           {"schema_version": True, "state": "checked"},
                           {"schema_version": "1", "state": "checked"}]
        for record in invalid_records:
            with self.subTest(record=record), mock.patch.object(CHECK, "load_catalog") as read:
                raw = json.dumps(record)
                path.write_text(raw)
                code, output = self.run_check()
                self.assertEqual(code, 0)
                self.assertIn("registro", output)
                self.assertNotIn("atualizada", output)
                self.assertEqual(path.read_text(), raw)
                read.assert_not_called()

    def test_explicit_session_independent_of_codex_fallback(self):
        first = self.run_check(session="claude:stable-id", env={"CODEX_THREAD_ID": "thread-A"})
        self.assertEqual(first[0], 0)
        self.assertIn("atualizada", first[1])
        with mock.patch.object(CHECK, "load_catalog", side_effect=AssertionError("repeated explicit identity")) as read:
            self.assertEqual(self.run_check(session="claude:stable-id", env={"CODEX_THREAD_ID": "thread-B"}), (0, ""))
        read.assert_not_called()
        self.assertEqual(len(self.records()), 1)


class PackageIntegrationTests(unittest.TestCase):
    def test_all_fourteen_packages_first_use(self):
        self.check_all_packages("test")

    def test_all_fourteen_packages_codex_first_use(self):
        self.check_all_packages("codex")

    def check_all_packages(self, host):
        catalog = json.loads((ROOT / "catalog.json").read_text())
        guide = (ROOT / "_SHARED/atualizacoes.md").read_bytes()
        self.assertEqual(len(catalog["skills"]), 14)
        with tempfile.TemporaryDirectory(prefix="eric isolated packages ") as temp:
            base = Path(temp)
            state_dir = base / "session-temp"
            state_dir.mkdir()
            env = {**os.environ, "TMPDIR": str(state_dir), "TEMP": str(state_dir)}
            if host == "codex":
                for instruction in ("informe ao usuário que a versão não foi confirmada",
                                    "continue a tarefa", "reutilize esse resultado na conversa"):
                    self.assertIn(instruction, guide.decode("utf-8"))
            for name in catalog["skills"]:
                with self.subTest(skill=name):
                    target = base / name
                    with zipfile.ZipFile(ROOT / "_SKILLS_PRONTAS" / f"{name}.skill") as archive:
                        self.assertEqual(archive.read(f"{name}/references/atualizacoes.md"), guide)
                        archive.extractall(target)
                    skill = target / name
                    text = (skill / "SKILL.md").read_text()
                    self.assertIn("](references/atualizacoes.md)", text)
                    script = skill / "scripts/check_updates.py"
                    session = f"{host}:isolated-package"
                    code = '''import importlib.util, pathlib, sys
spec = importlib.util.spec_from_file_location("checker", sys.argv.pop(1))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.CACHE = pathlib.Path(sys.argv.pop(1))
m.CODEX_TEMP_ROOT = pathlib.Path(sys.argv.pop(1))
raise SystemExit(m.main())
'''
                    args = [sys.executable, "-c", code, str(script), str(base / "cache/catalog.json"),
                            str(state_dir), "--catalog", str(ROOT / "catalog.json"), "--once-per-session",
                            "--session-id", session]
                    first = subprocess.run(args, capture_output=True, text=True, cwd=base, env=env, timeout=20)
                    self.assertEqual(first.returncode, 0, first.stderr)
                    self.assertEqual(first.stdout.strip(), f"{name}: atualizada ({catalog['skills'][name]['version']})")
                    again = subprocess.run(args, capture_output=True, text=True, cwd=base, env=env, timeout=20)
                    self.assertEqual((again.returncode, again.stdout, again.stderr), (0, "", ""))
            if host == "codex":
                self.assertEqual(len(list(state_dir.rglob("*.json"))), 14)
                self.assertFalse((base / "cache").exists())


if __name__ == "__main__":
    unittest.main()
