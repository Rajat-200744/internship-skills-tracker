"""Collect data internship postings from companies' public job board feeds.

Run:  python collect.py        (run it weekly; new postings are added, old ones are kept)
"""
import html
import json
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

import requests

from db import connect

BOARDS = json.loads((Path(__file__).parent / "boards.json").read_text())
INTERN = re.compile(r"\b(intern|interns|internship|co-?op)\b", re.I)
DATA = re.compile(r"\bdata\b|analytics|\b(business|reporting|product|operations|marketing) analyst\b"
                  r"|business intelligence|\bBI\b", re.I)
SKIP = re.compile(r"data ?cent(er|re)", re.I)
# Job sites write locations in many ways, so we drop clearly non-US places and keep the rest.
ABROAD = re.compile(
    r"canada|toronto|vancouver|montr|ottawa|waterloo|calgary|ontario|quebec|\b(ON|BC|QC|AB)\b|mexico|m[eé]xico|brazil|brasil|"
    r"s[aã]o paulo|argentina|colombia|bogot|chile|santiago|\buk\b|united kingdom|england|london(?!, (oh|ky))|scotland|ireland|"
    r"dublin(?!, (oh|ca))|france|paris(?!, tx)|germany|berlin|munich|m[uü]nchen|hamburg|netherlands|amsterdam|belgium|spain|"
    r"madrid|barcelona|portugal|lisbon|italy|milan|switzerland|zurich|z[uü]rich|austria|vienna(?!, va)|poland|warsaw|krak|"
    r"sweden|stockholm|denmark|copenhagen|norway|oslo|finland|czech|prague|hungary|budapest|romania|greece|turkey|istanbul|"
    r"israel|tel aviv|dubai|\buae\b|egypt|nigeria|kenya|south africa|india\b|bengaluru|bangalore|mumbai|hyderabad|gurugram|"
    r"pune|singapore|hong kong|china|shanghai|beijing|shenzhen|taiwan|taipei|japan|tokyo|korea|seoul|vietnam|hanoi|"
    r"abu dhabi|\bperu\b(?!, i[ln])|ho chi minh|thailand|bangkok|malaysia|kuala|indonesia|jakarta|philippines|manila|australia|sydney|melbourne|new zealand|"
    r"\b(apac|emea|latam)\b", re.I)


def wanted(title, location=""):
    return bool(INTERN.search(title) and DATA.search(title) and not SKIP.search(title)
                and not ABROAD.search(f"{title} | {location or ''}"))


def clean(text):
    """Turn HTML into plain text, keeping line breaks."""
    text = html.unescape(html.unescape(text or ""))
    text = re.sub(r"</(p|li|div|h\d|ul)>|<br\s*/?>", "\n", text)
    text = re.sub(r"<[^>]+>", " ", text).replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\s*\n\s*", "\n", text).strip()


def get(url):
    for attempt in range(4):
        r = requests.get(url, timeout=20)
        if r.status_code != 429:      # 429 = "slow down"
            break
        wait = r.headers.get("Retry-After", "")
        time.sleep(min(int(wait), 20) if wait.isdigit() else 3 * (attempt + 1))
    r.raise_for_status()
    return r.json()


def greenhouse(board):
    base = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs"
    for j in get(base)["jobs"]:
        if wanted(j["title"], (j.get("location") or {}).get("name")):
            full = get(f"{base}/{j['id']}")
            yield j["id"], j["title"], (j.get("location") or {}).get("name"), j["absolute_url"], full["content"]


def lever(board):
    for j in get(f"https://api.lever.co/v0/postings/{board}?mode=json"):
        if wanted(j["text"], j["categories"].get("location")):
            body = j.get("description", "") + "".join(
                f"<p>{x['text']}</p>{x['content']}" for x in j.get("lists", [])) + (j.get("additional") or "")
            yield j["id"], j["text"], j["categories"].get("location"), j["hostedUrl"], body


def ashby(board):
    for j in get(f"https://api.ashbyhq.com/posting-api/job-board/{board}")["jobs"]:
        if wanted(j["title"], j.get("location")):
            yield j["id"], j["title"], j.get("location"), j["jobUrl"], j.get("descriptionHtml")


def fetch(source, board):
    """Return (rows, error) for one company."""
    try:
        reader = {"greenhouse": greenhouse, "lever": lever, "ashby": ashby}[source]
        return [(f"{source}:{board}:{i}", source, board, title.strip(), loc, url, clean(body))
                for i, title, loc, url, body in reader(board)], None
    except requests.HTTPError as e:
        return [], str(e.response.status_code)   # 404 = the company closed or moved its board
    except (requests.RequestException, KeyError, ValueError, TypeError) as e:
        return [], type(e).__name__


def main():
    con = connect()
    before = con.execute("SELECT COUNT(*) FROM postings").fetchone()[0]
    today, errors, seen = date.today().isoformat(), Counter(), 0
    print(f"Checking {sum(map(len, BOARDS.values()))} company job boards (about a minute)...")
    # Each job site gets its own small pool, so none of them is hit too hard.
    pools = {s: ThreadPoolExecutor(3) for s in BOARDS}
    waiting = [pools[s].submit(fetch, s, b) for s, boards in BOARDS.items() for b in boards]
    try:
        for job in as_completed(waiting):
            rows, error = job.result()
            if error:
                errors[error] += 1
            for row in rows:
                if len(row[-1]) < 300:    # too short to be a real description
                    continue
                seen += 1
                con.execute(
                    """INSERT INTO postings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                       ON CONFLICT(id) DO UPDATE SET last_seen = excluded.last_seen""",
                    (*row, today, today))
            con.commit()
    finally:
        for p in pools.values():
            p.shutdown(cancel_futures=True)
    total = con.execute("SELECT COUNT(*) FROM postings").fetchone()[0]
    print(f"Open now: {seen}. New: {total - before}. Total saved: {total}.")
    if errors:
        print("Boards skipped, by reason:", dict(errors))


if __name__ == "__main__":
    main()
