"""Build docs/index.html (the web dashboard) and exports/*.csv (for Tableau).

Run:  python dashboard.py
Uses the LLM's skills once llm_extract.py has covered every posting, otherwise the keyword skills.
"""
import csv
import json
from pathlib import Path

from db import connect

ROOT = Path(__file__).parent
ROLE = """CASE WHEN lower(title) LIKE '%engineer%' THEN 'Engineering'
               WHEN lower(title) LIKE '%scien%' THEN 'Science'
               ELSE 'Analytics/Other' END"""


def pick_method(con):
    total = con.execute("SELECT COUNT(*) FROM postings").fetchone()[0]
    row = con.execute("""SELECT method FROM processed WHERE method LIKE 'llm:%'
                         GROUP BY method HAVING COUNT(*) = ? ORDER BY MAX(done_at) DESC""", (total,)).fetchone()
    return row[0] if row else "keyword"


def main():
    con = connect()
    method = pick_method(con)
    postings = [dict(r) for r in con.execute(
        f"SELECT id, company, title, {ROLE} AS role, location, url, first_seen, last_seen FROM postings ORDER BY company, title")]
    if not postings:
        raise SystemExit("No postings yet. Run:  python collect.py")
    skills = {}
    for r in con.execute("SELECT posting_id, skill FROM posting_skills WHERE method = ? ORDER BY skill", (method,)):
        skills.setdefault(r[0], []).append(r[1])
    category = dict(con.execute("SELECT skill, category FROM skills").fetchall())

    (ROOT / "exports").mkdir(exist_ok=True)
    (ROOT / "docs").mkdir(exist_ok=True)
    with open(ROOT / "exports" / "postings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, postings[0].keys())
        w.writeheader()
        w.writerows(postings)
    with open(ROOT / "exports" / "posting_skills.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "company", "title", "role", "skill", "category"])
        w.writerows([p["id"], p["company"], p["title"], p["role"], s, category[s]]
                    for p in postings for s in skills.get(p["id"], []))

    data = [{"c": p["company"], "t": p["title"], "r": p["role"], "l": p["location"] or "", "u": p["url"],
             "s": skills.get(p["id"], [])} for p in postings]
    how = "keyword matching" if method == "keyword" else f"an LLM ({method[4:]})"
    page = (ROOT / "dashboard_template.html").read_text()
    page = page.replace("__DATA__", json.dumps(data).replace("<", "\\u003c")).replace("__HOW__", how)
    page = page.replace("__UPDATED__", max(p["last_seen"] for p in postings))
    (ROOT / "docs" / "index.html").write_text(page)
    print(f"Wrote docs/index.html and exports/ from {len(postings)} postings, skills found by {how}.")


if __name__ == "__main__":
    main()
