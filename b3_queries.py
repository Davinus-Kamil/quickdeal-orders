"""B3: runs every statement in queries.sql and prints readable results.
Also prints the query plan for Q3 before and after creating the index.
Run:  py -c "import b3_queries"   (or python b3_queries.py)"""
import re
from pathlib import Path
from repository import SqliteOrderRepository

repo = SqliteOrderRepository()
repo.initialise()
text = (Path(__file__).parent / "queries.sql").read_text(encoding="utf-8") if "__file__" in globals() \
    else Path("queries.sql").read_text(encoding="utf-8")
blocks = re.split(r"^-- (?=Q\d)", text, flags=re.M)[1:]
q3_sql = None


def show(sql):
    cur = repo.execute(sql)
    if cur.description:
        rows = cur.fetchall()
        heads = [d[0] for d in cur.description]
        cells = [[str(v) for v in r] for r in rows]
        widths = [max(len(h), *(len(r[i]) for r in cells)) if cells else len(h) for i, h in enumerate(heads)]
        print("  " + " | ".join(h.ljust(w) for h, w in zip(heads, widths)))
        print("  " + "-+-".join("-" * w for w in widths))
        for r in cells:
            print("  " + " | ".join(v.ljust(w) for v, w in zip(r, widths)))
        print(f"  ({len(rows)} row(s))")
    else:
        print(f"  OK, rows affected: {cur.rowcount}" if cur.rowcount >= 0 else "  OK")


def plan(label):
    print(f"\n  Query plan for Q3 {label}:")
    for r in repo.query("EXPLAIN QUERY PLAN " + q3_sql):
        print("   ", r[3])


for block in blocks:
    title, _, body = block.partition("\n")
    print("\n" + "=" * 78 + f"\nQ{title[1:]}\n" + "=" * 78)
    for stmt in [s.strip() for s in body.split(";") if s.strip()]:
        if title.startswith("Q3"):
            q3_sql = stmt
        if stmt.upper().startswith("CREATE INDEX"):
            plan("BEFORE the index")
        print("\n  SQL: " + " ".join(stmt.split())[:110] + (" ..." if len(" ".join(stmt.split())) > 110 else ""))
        show(stmt)
        if stmt.upper().startswith("CREATE INDEX"):
            plan("AFTER the index")
