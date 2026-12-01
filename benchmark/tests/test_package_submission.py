"""Tests for benchmark/package_submission.py on a fake project root."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from benchmark.package_submission import SUBMISSION_ID, VALIDATION_WORKBOOK, main_exit_code, plan_package

ROOT = Path(__file__).resolve().parents[2]
PDF = b"%PDF-1.7\n1 0 obj << >> endobj\n%%EOF\n"


def conversation(users=3, models=3, model_id="openai/gpt-5", nested=True):
    """LibreChat-like export: user and model messages, nested under their parent or in sequence."""
    flags = [flag for turn in range(max(users, models))
             for flag, count in ((True, users), (False, models)) if turn < count]
    messages = [{"messageId": str(i), "isCreatedByUser": f, "model": None if f else model_id, "text": "..."}
                for i, f in enumerate(flags)]
    if nested:
        for parent, child in zip(messages, messages[1:]):
            parent["children"] = [child]
        messages = messages[:1]
    return {"conversationId": "c1", "endpoint": "OpenRouter", "model": model_id, "messages": messages}


def workbook(path):
    """Smallest file the packager accepts as an XLSX workbook (a ZIP package with xl/workbook.xml)."""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("xl/workbook.xml", "<workbook/>")


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / SUBMISSION_ID
        shutil.copytree(ROOT / "data", self.root / "data", ignore=shutil.ignore_patterns(VALIDATION_WORKBOOK))
        workbook(self.root / "data" / VALIDATION_WORKBOOK)
        (self.root / "conversation.json").write_text(json.dumps(conversation()), encoding="utf-8")
        (self.root / "explanation.pdf").write_bytes(PDF)
        script = self.root / "scripts" / "librechat_gpt_5_medium" / "turn3.py"
        script.parent.mkdir(parents=True)
        script.write_text('import pandas as pd\nfx = pd.read_csv("data/data_fx_rates.csv")\n', encoding="utf-8")
        self.out = self.root / f"{SUBMISSION_ID}.zip"

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *extra):
        with contextlib.redirect_stdout(io.StringIO()):
            return main_exit_code(["--root", str(self.root), "--out", str(self.out), *extra])

    def test_zip_holds_only_the_deliverables_byte_for_byte(self):
        self.assertEqual(self.run_main(), 0)
        with zipfile.ZipFile(self.out) as archive:
            names = set(archive.namelist())
            csvs = sorted(p.name for p in (self.root / "data").glob("*.csv"))
            expected = {f"{SUBMISSION_ID}/", f"{SUBMISSION_ID}/data/", f"{SUBMISSION_ID}/conversation.json",
                        f"{SUBMISSION_ID}/explanation.pdf", f"{SUBMISSION_ID}/data/{VALIDATION_WORKBOOK}",
                        *(f"{SUBMISSION_ID}/data/{n}" for n in csvs)}
            self.assertEqual(names, expected)
            self.assertEqual(len(csvs), 9)
            self.assertEqual(archive.read(f"{SUBMISSION_ID}/data/{VALIDATION_WORKBOOK}"),
                             (self.root / "data" / VALIDATION_WORKBOOK).read_bytes())
            self.assertEqual(archive.read(f"{SUBMISSION_ID}/explanation.pdf"), PDF)
            self.assertEqual(archive.read(f"{SUBMISSION_ID}/conversation.json"),
                             (self.root / "conversation.json").read_bytes())
        self.assertFalse(any(n.endswith((".md", ".sql", ".sqlite3", ".py")) for n in names))

    def test_empty_placeholders_are_refused_and_nothing_is_written(self):
        (self.root / "conversation.json").write_bytes(b"")
        (self.root / "explanation.pdf").write_bytes(b"")
        plan = plan_package(self.root)
        self.assertTrue(any("conversation.json" in e and "empty" in e for e in plan["errors"]))
        self.assertTrue(any("explanation.pdf" in e and "empty" in e for e in plan["errors"]))
        self.assertEqual(self.run_main(), 1)
        self.assertFalse(self.out.exists())

    def test_conversation_needs_three_user_turns_three_answers_and_gpt5(self):
        cases = [(conversation(users=4, models=4), "4 user"), (conversation(models=2), "2 model"),
                 (conversation(model_id="openai/gpt-5.1"), "openai/gpt-5")]
        for content, message in cases:
            (self.root / "conversation.json").write_text(json.dumps(content), encoding="utf-8")
            self.assertTrue(any(message in e for e in plan_package(self.root)["errors"]), message)
        (self.root / "conversation.json").write_text(json.dumps(conversation(nested=False)), encoding="utf-8")
        self.assertEqual(plan_package(self.root)["errors"], [])
        (self.root / "conversation.json").write_text("{not json", encoding="utf-8")
        self.assertTrue(any("not valid JSON" in e for e in plan_package(self.root)["errors"]))

    def test_unrecognised_export_is_a_warning_that_can_be_skipped(self):
        (self.root / "conversation.json").write_text(json.dumps({"chat": []}), encoding="utf-8")
        plan = plan_package(self.root)
        self.assertEqual(plan["errors"], [])
        self.assertTrue(any("isCreatedByUser" in w for w in plan["warnings"]))

    def test_stale_or_unprefixed_data_and_missing_expected_input_are_refused(self):
        path = self.root / "data" / "data_fx_rates.csv"
        path.write_text(path.read_text(encoding="utf-8") + "EUR,SPOT,2025-01-01,,1.0\n", encoding="utf-8")
        (self.root / "data" / "rates.json").write_text("{}", encoding="utf-8")
        script = self.root / "scripts" / "librechat_gpt_5_medium" / "turn3.py"
        script.write_text('read("data/data_fx_rates.csv"); read("data/data_budget.xlsx")\n', encoding="utf-8")
        errors = plan_package(self.root)["errors"]
        self.assertTrue(any("data_fx_rates.csv" in e and "SQLite" in e for e in errors), errors)
        self.assertTrue(any("rates.json" in e and "data_" in e for e in errors), errors)
        self.assertTrue(any("data_budget.xlsx" in e for e in errors), errors)

    def test_validation_workbook_is_required_and_must_be_an_xlsx(self):
        path = self.root / "data" / VALIDATION_WORKBOOK
        workbook_errors = lambda: [e for e in plan_package(self.root)["errors"] if VALIDATION_WORKBOOK in e]  # noqa: E731
        path.unlink()
        self.assertTrue(any("missing" in e for e in workbook_errors()))
        path.write_bytes(b"")
        self.assertTrue(any("empty" in e for e in workbook_errors()))
        path.write_bytes(b"not a zip")
        self.assertTrue(any("not a ZIP" in e for e in workbook_errors()))
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("word/document.xml", "<document/>")
        self.assertTrue(any("no xl/workbook.xml" in e for e in workbook_errors()))
        self.assertEqual(self.run_main(), 1)
        self.assertFalse(self.out.exists())

    def test_check_mode_writes_nothing(self):
        self.assertEqual(self.run_main("--check"), 0)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
