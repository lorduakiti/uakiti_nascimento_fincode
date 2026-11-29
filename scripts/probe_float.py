import sqlite3
from decimal import Decimal
c = sqlite3.connect(":memory:")
c.execute("CREATE TABLE t (k TEXT PRIMARY KEY, v REAL NOT NULL) STRICT")
for k, v in [("int", 5), ("jpy_rate", 0.0064), ("jpy_amt", 12500000000.0), ("tiny", 1e-7), ("cents", -1234567.89), ("third", 1/3)]:
    c.execute("INSERT INTO t VALUES (?, ?)", (k, v))
def fmt(x):
    """Shortest round-trip repr, forced to plain (non-scientific) notation."""
    s = format(Decimal(repr(x)), "f")
    return s
for k, v, ty in c.execute("SELECT k, v, typeof(v) FROM t"):
    print(f"{k:9} typeof={ty:5} repr={v!r:22} csv={fmt(v):24} roundtrip={float(fmt(v)) == v}")
try:
    c.execute("INSERT INTO t VALUES ('txt', 'abc')")
except Exception as e:
    print("text into REAL ->", type(e).__name__, e)
