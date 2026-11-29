"""Consistency tests: prompts, meta.json files and the answer key agree on one output contract."""

import csv
import json
import re
import unittest
from pathlib import Path

from benchmark.grade import KEYS, MANDATORY_CASH_FLOW, TURN_FILES
from benchmark.reference_solver import ANSWER_DIR
from benchmark.run_model import ENVIRONMENTS

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = ROOT / "benchmark" / "prompts"
CHAT_MODELS = ("claude_fable_5.2_xhigh", "claude_haiku_5.5_medium", "claude_opus_5.5_xhigh", "claude_sonet_5.5_medium",
               "gemini_flash_3.8_medium", "gemini_hydrogen_4_high", "gemini_neon_4_high", "librechat_gpt_5_medium",
               "librechat_gpt_6.2_astra_pro_xhigh", "openai_gpt_5.6_terra_xhigh", "openai_gpt_6_luna_medium",
               "openai_gpt_6_luna_thinking")
HARNESSES = {"claude_": ("claude_code_cli_", "Claude Code CLI"), "gemini_": ("agy_cli_", "Antigravity CLI"),
             "openai_": ("codex_cli_", "Codex CLI")}
AGENTIC_COPIES = {model: new + model.removeprefix(old) for model in CHAT_MODELS
                  for old, (new, _) in HARNESSES.items() if model.startswith(old)}
AGENT_ONLY = {"codex_cli_gpt_6_terra_xhigh": "Codex CLI", "grok_cli_grok_4.7_xhigh": "Grok CLI",
              "opencode_cli_deepseek_4.1_flash_high": "OpenCode CLI",
              "opencode_cli_nemotron_3_ultra_high": "OpenCode CLI"}
MODELS = CHAT_MODELS + tuple(AGENTIC_COPIES.values()) + tuple(AGENT_ONLY)
META_KEYS = {"model_folder", "vendor", "model_name", "interface", "provider", "model_id", "reasoning",
             "harness_python_version", "test_python_version", "libraries", "conversation_date",
             "prompt_version", "data_version", "official_submission", "notes"}


def prompt(turn):
    """Text of benchmark/prompts/turnN.md."""
    return (PROMPTS / f"turn{turn}.md").read_text(encoding="utf-8")


def answer_lines(turn, name):
    """Distinct line items of an answer-key file."""
    with (ANSWER_DIR / f"turn{turn}" / f"{name}.csv").open(encoding="utf-8", newline="") as handle:
        return list(dict.fromkeys(r["line_item"] for r in csv.DictReader(handle)))


class PromptTests(unittest.TestCase):
    def test_each_prompt_names_its_script_and_output_folder(self):
        for turn in (1, 2, 3):
            text = prompt(turn)
            self.assertIn(f"named `turn{turn}.py`", text)
            self.assertIn(f"output/turn{turn}/", text)
            self.assertIn("functional style", text)
            self.assertIn("Python 3.13 or later", text)
            self.assertIn("Read inputs only from the original CSV files", text)

    def test_graded_files_are_requested_in_the_prompts(self):
        requested = " ".join(prompt(t) for t in (1, 2, 3))
        for name in KEYS:
            self.assertIn(f"`{name}.csv`", requested)

    def test_prompt_line_items_match_answer_key(self):
        cases = [(1, "entity_balance_sheet_usd"), (2, "consolidated_income_statement"),
                 (2, "consolidated_balance_sheet"), (2, "equity_rollforward"), (3, "ppe_rollforward_usd")]
        for turn, name in cases:
            text = prompt(turn)
            for line in answer_lines(turn, name):
                self.assertIn(line, text, f"{name}: {line}")
        for line in MANDATORY_CASH_FLOW:
            self.assertIn(line, prompt(3))

    def test_prompts_are_english_ascii(self):
        for turn in (1, 2, 3):
            offenders = sorted({c for c in prompt(turn) if ord(c) > 127})
            self.assertEqual(offenders, [], f"turn{turn}.md")

    def test_prompts_do_not_leak_answer_values(self):
        for turn in (1, 2, 3):
            self.assertIsNone(re.search(r"\d{6,}", prompt(turn)), f"turn{turn}.md contains a large number")


class MetaTests(unittest.TestCase):
    def test_every_model_has_complete_meta(self):
        interpreters = json.loads(ENVIRONMENTS.read_text(encoding="utf-8"))["interpreters"]
        for model in MODELS:
            meta = json.loads((ROOT / "scripts" / model / "meta.json").read_text(encoding="utf-8"))
            self.assertEqual(set(meta), META_KEYS, model)
            self.assertEqual(meta["model_folder"], model)
            self.assertEqual(meta["test_python_version"], "3.13.15")
            self.assertIn(meta["test_python_version"], interpreters)

    def test_official_submission_is_gpt5_on_librechat(self):
        official = [m for m in MODELS
                    if json.loads((ROOT / "scripts" / m / "meta.json").read_text(encoding="utf-8"))["official_submission"]]
        self.assertEqual(official, ["librechat_gpt_5_medium"])
        meta = json.loads((ROOT / "scripts" / "librechat_gpt_5_medium" / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual((meta["model_id"], meta["reasoning"], meta["provider"], meta["interface"]),
                         ("openai/gpt-5", "medium", "OpenRouter", "LibreChat"))

    def test_scripts_holds_exactly_the_listed_model_folders(self):
        folders = {p.parent.name for p in (ROOT / "scripts").glob("*/meta.json")}
        self.assertEqual(folders, set(MODELS))
        self.assertEqual((len(CHAT_MODELS), len(AGENTIC_COPIES) + len(AGENT_ONLY), len(MODELS)), (12, 14, 26))

    def test_agentic_copies_mirror_their_chat_model(self):
        """claude_ -> claude_code_cli_, gemini_ -> agy_cli_, openai_ -> codex_cli_; only the harness fields change."""
        self.assertEqual(len(AGENTIC_COPIES), 10)
        self.assertNotIn("librechat_gpt_5_medium", AGENTIC_COPIES)
        harness_fields = {"model_folder", "interface", "harness_python_version", "notes"}
        for source, copy in AGENTIC_COPIES.items():
            chat = json.loads((ROOT / "scripts" / source / "meta.json").read_text(encoding="utf-8"))
            agent = json.loads((ROOT / "scripts" / copy / "meta.json").read_text(encoding="utf-8"))
            interface = next(name for old, (_, name) in HARNESSES.items() if source.startswith(old))
            self.assertEqual({k: v for k, v in agent.items() if k not in harness_fields},
                             {k: v for k, v in chat.items() if k not in harness_fields}, copy)
            self.assertEqual((agent["model_folder"], agent["interface"]), (copy, interface))
            self.assertIn(source, agent["notes"])
            self.assertIn("outside this repository", agent["notes"])

    def test_agent_only_folders_have_no_chat_twin(self):
        """Agentic folders without a chat source: harness interface and the clean-folder rule."""
        self.assertEqual(len(AGENT_ONLY), 4)
        for folder, interface in AGENT_ONLY.items():
            meta = json.loads((ROOT / "scripts" / folder / "meta.json").read_text(encoding="utf-8"))
            self.assertNotIn(folder, AGENTIC_COPIES.values())
            self.assertEqual(meta["interface"], interface, folder)
            self.assertIn("no chat folder", meta["notes"], folder)
            self.assertIn("outside this repository", meta["notes"], folder)

    def test_turn_files_cover_answer_key(self):
        for turn, names in TURN_FILES.items():
            for name in names:
                self.assertTrue((ANSWER_DIR / f"turn{turn}" / f"{name}.csv").exists(), f"turn{turn}/{name}")


if __name__ == "__main__":
    unittest.main()
