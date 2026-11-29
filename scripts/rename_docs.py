import re, sys
from pathlib import Path
alt = "entities|chart_of_accounts|trial_balances|fx_rates|opening_translated_equity|equity_events|intercompany_balances|intercompany_transactions|ppe_rollforward_lc"
for rel in sys.argv[1:]:
    p = Path(rel); t = p.read_text(encoding="utf-8")
    t, a = re.subn(rf"(?<=data/)({alt})\.csv", r"data_\1.csv", t)
    t, b = re.subn(rf"(?<![\w/])({alt})(?!\w)", r"data_\1", t)
    assert "data_data_" not in t
    p.write_bytes(t.encode("utf-8")); print(a + b, rel)
