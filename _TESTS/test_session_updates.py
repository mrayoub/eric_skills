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
import unittest
import zipfile
from pathlib import Path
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

    def run_check(self, *extra, skill="workshop-4d", session="test:conversation-A", once=True, env=None):
        args = ["check_updates.py", "--catalog", str(self.catalog)]
        if once:
            args.append("--once-per-session")
        if session is not None:
            args.extend(["--session-id", session])
        args.extend(extra)
        output = io.StringIO()
        with mock.patch.object(CHECK, "__file__", str(self.skills[skill] / "scripts/check_updates.py")), \
                mock.patch.object(CHECK, "CACHE", self.cache), \
                mock.patch.dict(os.environ, {"CODEX_THREAD_ID": "", "CODEX_SESSION_ID": "not-a-thread", **(env or {})}), \
                mock.patch.object(sys, "argv", args), contextlib.redirect_stdout(output):
            code = CHECK.main()
        return code, output.getvalue()

    def records(self):
        return [(p, json.loads(p.read_text(encoding="utf-8")))
                for p in self.cache.parent.rglob("*.json") if p != self.cache]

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
        self.assertEqual(len(self.records()), 2)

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

    def test_concurrent_processes_one_attempt(self):
        counter = self.root / "lookups.txt"
        bootstrap = self.root / "invoke.py"
        bootstrap.write_text('''import importlib.util, pathlib, sys
spec = importlib.util.spec_from_file_location("checker", sys.argv.pop(1))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.CACHE = pathlib.Path(sys.argv.pop(1))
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
                   str(self.cache), str(counter), "--catalog", str(self.catalog),
                   "--once-per-session", "--session-id", "test:parallel"]
        processes = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                     for _ in range(12)]
        outputs = [p.communicate(timeout=30) for p in processes]
        self.assertEqual([p.returncode for p in processes], [0] * 12, outputs)
        self.assertEqual(counter.read_text().splitlines(), ["lookup"])
        self.assertEqual(sum("atualizada" in out for out, _ in outputs), 1)
        self.assertEqual(sum(bool(out) for out, _ in outputs), 1, outputs)
        self.assertEqual(self.records()[0][1]["state"], "checked")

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
        catalog = json.loads((ROOT / "catalog.json").read_text())
        guide = (ROOT / "_SHARED/atualizacoes.md").read_bytes()
        self.assertEqual(len(catalog["skills"]), 14)
        with tempfile.TemporaryDirectory(prefix="eric isolated packages ") as temp:
            base = Path(temp)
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
                    session = "test:isolated-package"
                    code = '''import importlib.util, pathlib, sys
spec = importlib.util.spec_from_file_location("checker", sys.argv.pop(1))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.CACHE = pathlib.Path(sys.argv.pop(1))
raise SystemExit(m.main())
'''
                    args = [sys.executable, "-c", code, str(script), str(base / "cache/catalog.json"),
                            "--catalog", str(ROOT / "catalog.json"), "--once-per-session", "--session-id", session]
                    first = subprocess.run(args, capture_output=True, text=True, cwd=base, timeout=20)
                    self.assertEqual(first.returncode, 0, first.stderr)
                    self.assertEqual(first.stdout.strip(), f"{name}: atualizada ({catalog['skills'][name]['version']})")
                    again = subprocess.run(args, capture_output=True, text=True, cwd=base, timeout=20)
                    self.assertEqual((again.returncode, again.stdout, again.stderr), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
