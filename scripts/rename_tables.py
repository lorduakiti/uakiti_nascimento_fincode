"""One-off: add the data_ prefix to the 9 data tables and their CSV files (targeted replacements)."""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
names = ("entities", "chart_of_accounts", "trial_balances", "fx_rates", "opening_translated_equity",
         "equity_events", "intercompany_balances", "intercompany_transactions", "ppe_rollforward_lc")
alt = "|".join(names)

rules = {
    # SQL: every bare identifier (no English prose in the file uses these words)
    "data/multinational_balance.sql": [(rf"(?<![\w/])({alt})(?!\w)", r"data_\1")],
    # Python: exact string literals, backticked names, (name) and the two prose mentions
    "benchmark/build_db.py": [(rf'"({alt})"', r'"data_\1"'), (r"match intercompany_transactions", "match data_intercompany_transactions")],
    "benchmark/build_data_dictionary.py": [(rf'"({alt})"', r'"data_\1"'), (rf"`({alt})`", r"`data_\1`"),
                                           (rf"\(({alt})\)", r"(data_\1)")],
    "benchmark/reference_solver.py": [(rf'"({alt})"', r'"data_\1"'),
                                      (r"equals opening_translated_equity", "equals data_opening_translated_equity")],
    "benchmark/tests/test_build_db.py": [(rf'"({alt})"', r'"data_\1"')],
    "benchmark/tests/test_migrate.py": [(rf'"({alt})"', r'"data_\1"')],
    "benchmark/tests/test_run_model.py": [(rf"data/({alt})\.csv", r"data/data_\1.csv")],
    "benchmark/tests/test_settings.py": [(rf"data/({alt})\.csv", r"data/data_\1.csv")],
    "benchmark/prompts/turn1.md": [(rf"`({alt})\.csv`", r"`data_\1.csv`")],
}

for rel, subs in rules.items():
    path = root / rel
    text = path.read_text(encoding="utf-8")
    total = 0
    for pattern, repl in subs:
        text, n = re.subn(pattern, repl, text)
        total += n
    if "data_data_" in text:
        raise SystemExit(f"{rel}: double prefix")
    path.write_bytes(text.encode("utf-8"))
    print(f"{total:3d}  {rel}")
