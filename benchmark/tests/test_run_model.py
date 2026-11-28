"""Tests for benchmark/run_model.py with small fake model scripts."""

import json
import os
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

from benchmark.run_model import ENVIRONMENTS, resolve_python, run_turn, sandbox_env
from benchmark.settings import interpreter_key

GOOD_SCRIPT = textwrap.dedent("""\
    import csv
    from pathlib import Path
    rows = list(csv.DictReader(open("data/data_entities.csv", encoding="utf-8")))
    out = Path("output/turn1")
    out.mkdir(parents=True, exist_ok=True)
    (out / "entities_seen.csv").write_text("n\\n%d\\n" % len(rows), encoding="utf-8")
    Path("scratch.txt").write_text("x", encoding="utf-8")
    print("\\u2502 entities \\u2502", len(rows), "\\u2502")
    print("answer key visible:", Path("benchmark").exists() or Path("../benchmark/answer_key").exists())
""")


class RunModelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.model = Path(self.tmp.name) / "fake_model"
        self.model.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, turn, source):
        (self.model / f"turn{turn}.py").write_text(source, encoding="utf-8")

    def test_successful_run_is_captured(self):
        self.write(1, GOOD_SCRIPT)
        run = run_turn(self.model, 1, python=Path(sys.executable))
        self.assertEqual((run / "exit_code.txt").read_text(encoding="utf-8"), "0")
        stdout = (run / "stdout.txt").read_text(encoding="utf-8")
        self.assertIn("│ entities │ 6", stdout)
        self.assertIn("answer key visible: False", stdout)
        self.assertTrue((run / "output" / "turn1" / "entities_seen.csv").exists())
        info = json.loads((run / "run_info.json").read_text(encoding="utf-8"))
        self.assertEqual(info["inputs_modified"], [])
        self.assertEqual(info["files_outside_output"], ["scratch.txt"])
        self.assertEqual(info["python_version"], sys.version.split()[0])

    def test_crash_and_modified_input_are_recorded(self):
        self.write(2, 'open("data/data_fx_rates.csv", "a").write("x")\nraise ValueError("boom")\n')
        run = run_turn(self.model, 2, python=Path(sys.executable))
        self.assertEqual((run / "exit_code.txt").read_text(encoding="utf-8"), "1")
        self.assertIn("ValueError: boom", (run / "stderr.txt").read_text(encoding="utf-8"))
        info = json.loads((run / "run_info.json").read_text(encoding="utf-8"))
        self.assertEqual(info["inputs_modified"], ["data/data_fx_rates.csv"])

    def test_rerun_replaces_previous_results(self):
        self.write(1, GOOD_SCRIPT)
        run_turn(self.model, 1, python=Path(sys.executable))
        self.write(1, 'print("second")\n')
        run = run_turn(self.model, 1, python=Path(sys.executable))
        self.assertFalse((run / "output").exists())
        self.assertEqual((run / "stdout.txt").read_text(encoding="utf-8").strip(), "second")

    def test_timeout_is_recorded(self):
        self.write(3, "import time\ntime.sleep(30)\n")
        run = run_turn(self.model, 3, python=Path(sys.executable), timeout=2)
        self.assertEqual((run / "exit_code.txt").read_text(encoding="utf-8"), "timeout")

    def test_test_interpreter_is_python_3_13_15(self):
        try:
            python = resolve_python("3.13.15", ENVIRONMENTS)
        except FileNotFoundError as missing:
            self.skipTest(str(missing))
        self.write(1, "import sys\nprint(sys.version.split()[0])\n")
        run = run_turn(self.model, 1, python=python)
        self.assertEqual((run / "stdout.txt").read_text(encoding="utf-8").strip(), "3.13.15")

    def test_settings_override_the_interpreter_of_meta_json(self):
        (self.model / "meta.json").write_text(json.dumps({"test_python_version": "3.13.15"}), encoding="utf-8")
        self.write(1, "import sys\nprint(sys.executable)\n")
        settings = {interpreter_key("3.13.15"): sys.executable}
        run = run_turn(self.model, 1, settings=settings)
        info = json.loads((run / "run_info.json").read_text(encoding="utf-8"))
        self.assertEqual(Path(info["python_path"]), Path(sys.executable))
        with self.assertRaisesRegex(FileNotFoundError, "FINCODE_PYTHON_3_13_15"):
            resolve_python("3.13.15", ENVIRONMENTS, {interpreter_key("3.13.15"): "~/no/such/python.exe"})
        with self.assertRaises(KeyError):
            resolve_python("2.7.18", ENVIRONMENTS, {interpreter_key("2.7.18"): sys.executable})

    def test_sandbox_does_not_see_fincode_settings(self):
        with mock.patch.dict(os.environ, {"FINCODE_RUN_TIMEOUT": "5", "PYTHONPATH": "x"}):
            env = sandbox_env()
        self.assertFalse(any(k.startswith("FINCODE_") or k == "PYTHONPATH" for k in env))
        self.assertEqual(env["PYTHONIOENCODING"], "utf-8")


if __name__ == "__main__":
    unittest.main()
