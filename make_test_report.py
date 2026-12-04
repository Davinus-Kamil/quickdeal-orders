"""Runs the real unit tests and writes docs/test_report.md (Test ID, Scenario, Input, Expected, Actual, Result).
Run with:  py -c "import make_test_report"   (it runs when imported)."""
import io
import platform
import re
import sqlite3
import sys
import unittest
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent

# Test ID: (Scenario, Input, Expected). TC01 to TC10 come from the assessment PDF.
CASES = {
    "TC01": ("Standard discount", "Gross 134,000, 5 percent", "127300.00"),
    "TC02": ("Bulk discount applies", "50,000 with quantity 20", "49000.00"),
    "TC03": ("Bulk discount does not apply", "50,000 with quantity 19", "50000.00"),
    "TC04": ("Invalid discount", "35 percent", "InvalidDiscountError"),
    "TC05": ("Reduce stock", "Stock 120, reduce 10", "110"),
    "TC06": ("Insufficient stock", "Stock 40, reduce 50", "InsufficientStockError, stock stays 40"),
    "TC07": ("Duplicate item in order", "Add P002 twice", "ValueError: Duplicate product P002 in order"),
    "TC08": ("Rollback on failed shipping", "Order with P003 x 3 and P001 x 50", "P003 stays at its original stock (120)"),
    "TC09": ("Foreign key protects customer", "Delete customer 1", "Delete rejected, customer still present"),
    "TC10": ("Priority label", "Net 99,999.99 and 100,000.00", "Standard and High Value"),
    "TC11": ("Duplicate customer email (extra)", "Add customer with accounts@apex.example", "Already exists, no row added"),
    "TC12": ("SQL injection text (extra)", "Search text ' OR '1'='1", "No customers found"),
    "TC13": ("Salted password hash (extra)", "Same password for two users", "Two different hashes"),
    "TC14": ("Manager gives 20 percent (extra)", "MANAGER, customer 1, P001 x 1, 20 percent", "Order created, net 52000.00"),
    "TC15": ("Only MANAGER cancels Approved (extra)", "Approved order, CLERK then MANAGER cancels", "CLERK denied, MANAGER succeeds"),
    "IT01": ("Integration: scenario S1 to S11", "Typed menu inputs S1 to S11 on a fresh database",
             "Stock 110/190/40; orders Shipped/Cancelled/Submitted; 6 orders, total 3664050.00"),
}


def test_id(test):
    name = test.id().split(".")[-1]
    match = re.match(r"test_(tc\d+)", name)
    return match.group(1).upper() if match else "IT01"


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


suite = unittest.defaultTestLoader.discover(str(HERE / "tests"))
result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
actual = sys.modules["test_quickdeal"].ACTUAL
failed = {test_id(t) for t, _ in result.failures + result.errors}

rows = []
for tid, (scenario, given, expected) in CASES.items():
    outcome = "FAIL" if tid in failed else ("PASS" if tid in actual else "NOT RUN")
    rows.append((tid, scenario, given, expected, actual.get(tid, "(not recorded)"), outcome))

passed = sum(1 for r in rows if r[5] == "PASS")
lines = ["# Test report", "",
         f"Generated: {datetime.now():%Y-%m-%d %H:%M} | Python {platform.python_version()} | "
         f"SQLite {sqlite3.sqlite_version} | {platform.system()}",
         f"Run: {result.testsRun} tests, {len(result.failures)} failures, {len(result.errors)} errors. "
         f"All tests use an in-memory SQLite database seeded from seed.sql.", "",
         "| Test ID | Scenario | Input | Expected | Actual | Result |", "|---|---|---|---|---|---|"]
lines += ["| " + " | ".join(cell(c) for c in row) + " |" for row in rows]
lines += ["", f"**Summary: {passed} of {len(rows)} PASS.**"]
(HERE / "docs").mkdir(exist_ok=True)
(HERE / "docs" / "test_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
