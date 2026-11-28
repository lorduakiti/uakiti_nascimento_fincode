"""Tests for benchmark/settings.py, the .env_example template and the .gitignore rules."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from benchmark.run_model import known_settings
from benchmark.settings import load_settings, parse_env, positive_int

ROOT = Path(__file__).resolve().parents[2]


class ParseEnvTests(unittest.TestCase):
    def test_reads_pairs_comments_quotes_and_export(self):
        text = ("# comment\n\nFINCODE_A=1\nexport FINCODE_B = two \n"
                'FINCODE_C="C:/Program Files/Python/python.exe"\r\nFINCODE_D=\'x=y\'\nFINCODE_E=\n')
        self.assertEqual(parse_env(text), {"FINCODE_A": "1", "FINCODE_B": "two",
                                           "FINCODE_C": "C:/Program Files/Python/python.exe",
                                           "FINCODE_D": "x=y", "FINCODE_E": ""})

    def test_rejects_a_line_without_key_and_value(self):
        for line in ("FINCODE_A", "=1", "NOT A KEY=1"):
            with self.assertRaisesRegex(ValueError, "line 2"):
                parse_env(f"# ok\n{line}\n")


class LoadSettingsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env_file = Path(self.tmp.name) / ".env"

    def tearDown(self):
        self.tmp.cleanup()

    def test_process_environment_wins_and_only_non_empty_fincode_keys_survive(self):
        self.env_file.write_text("FINCODE_A=file\nFINCODE_B=file\nFINCODE_C=\nOTHER=file\n", encoding="utf-8")
        environ = {"FINCODE_B": "shell", "FINCODE_A": "", "PATH": "x"}
        self.assertEqual(load_settings(self.env_file, environ), {"FINCODE_A": "file", "FINCODE_B": "shell"})

    def test_missing_file_and_byte_order_mark(self):
        self.assertEqual(load_settings(self.env_file, {}), {})
        self.env_file.write_text("FINCODE_A=1\n", encoding="utf-8-sig")
        self.assertEqual(load_settings(self.env_file, {}), {"FINCODE_A": "1"})

    def test_malformed_file_names_the_file(self):
        self.env_file.write_text("FINCODE_A\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, r"\.env: line 1"):
            load_settings(self.env_file, {})

    def test_positive_int(self):
        self.assertEqual(positive_int({}, "FINCODE_T", 600), 600)
        self.assertEqual(positive_int({"FINCODE_T": "90"}, "FINCODE_T", 600), 90)
        for bad in ("0", "-5", "1.5", "ten"):
            with self.assertRaisesRegex(ValueError, "FINCODE_T"):
                positive_int({"FINCODE_T": bad}, "FINCODE_T", 600)


class TemplateTests(unittest.TestCase):
    def test_env_example_lists_exactly_the_settings_the_runner_reads(self):
        example = parse_env((ROOT / ".env_example").read_text(encoding="utf-8"))
        self.assertEqual(set(example), known_settings())
        self.assertEqual(example["FINCODE_RUN_TIMEOUT"], "600")
        self.assertTrue(all(v == "" for k, v in example.items() if k.startswith("FINCODE_PYTHON_")))

    def test_gitignore_hides_local_files_and_keeps_deliverables(self):
        if shutil.which("git") is None or not (ROOT / ".git").exists():
            self.skipTest("git repository not available")
        ignored = {".env", ".env.local", ".venv/Scripts/python.exe", "benchmark/__pycache__/grade.cpython-315.pyc",
                   "output/turn1/checks.csv", "uakiti_nascimento_fincode.zip", ".claude/settings.local.json",
                   "data/multinational_balance.sqlite3-journal"}
        kept = {".env_example", ".gitignore", "conversation.json", "explanation.pdf", "explanation.md", "turn3.py",
                "data/data_entities.csv", "data/multinational_balance.sqlite3", "data/multinational_balance.sql",
                "data/multinational_balance.md", "benchmark/answer_key/turn3/consolidated_cash_flow.csv",
                "scripts/librechat_gpt_5_medium/turn3.py", "scripts/librechat_gpt_5_medium/runs/turn3/grade.json",
                "scripts/librechat_gpt_5_medium/runs/turn3/output/turn3/checks.csv"}
        result = subprocess.run(["git", "check-ignore", "--no-index", *sorted(ignored | kept)],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        self.assertEqual(set(result.stdout.split()), ignored)


if __name__ == "__main__":
    unittest.main()
