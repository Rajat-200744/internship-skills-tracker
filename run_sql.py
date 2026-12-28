"""Run the queries in queries.sql and print the results."""
import re
from pathlib import Path

from db import connect

PATH = Path(__file__).parent / "queries.sql"


def queries():
    """{'Q1': 'SELECT ...'} with comments removed; unanswered questions are ''."""
    parts = re.split(r"^-- (Q\d+)\.", PATH.read_text(), flags=re.M)
    return {q: re.sub(r"--.*", "", body.partition("\n")[2]).strip() for q, body in zip(parts[1::2], parts[2::2])}


if __name__ == "__main__":
    con = connect()
    for q, sql in queries().items():
        print(f"\n{q}")
        if not sql:
            print("  (not answered yet)")
            continue
        try:
            rows = con.execute(sql).fetchall()
            for r in rows[:20]:
                print("  ", dict(r))
        except Exception as e:
            print("   Error:", e)
