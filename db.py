"""Creates and opens the SQLite database."""
import sqlite3
from pathlib import Path

from skills import SKILLS

DB_PATH = Path(__file__).parent / "data" / "tracker.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS postings (
    id          TEXT PRIMARY KEY,   -- e.g. greenhouse:acme:12345
    source      TEXT NOT NULL,      -- greenhouse, lever or ashby
    company     TEXT NOT NULL,
    title       TEXT NOT NULL,
    location    TEXT,
    url         TEXT NOT NULL,
    description TEXT NOT NULL,
    first_seen  TEXT NOT NULL,      -- the dates let you track trends over time
    last_seen   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS skills (
    skill    TEXT PRIMARY KEY,
    category TEXT NOT NULL
);
-- One row per skill found in a posting, by one method ('hand', 'keyword' or 'llm:<model>').
CREATE TABLE IF NOT EXISTS posting_skills (
    posting_id TEXT NOT NULL REFERENCES postings(id),
    skill      TEXT NOT NULL REFERENCES skills(skill),
    method     TEXT NOT NULL,
    PRIMARY KEY (posting_id, skill, method)
);
-- Which postings each method has finished, so a posting with zero skills still counts.
CREATE TABLE IF NOT EXISTS processed (
    posting_id TEXT NOT NULL REFERENCES postings(id),
    method     TEXT NOT NULL,
    split      TEXT,                -- hand labels only: 'practice' or 'test'
    done_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (posting_id, method)
);
"""


def connect(path=DB_PATH):
    Path(path).parent.mkdir(exist_ok=True)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    con.executemany("INSERT OR IGNORE INTO skills VALUES (?, ?)",
                    [(s, cat) for cat, group in SKILLS.items() for s in group])
    con.commit()
    return con


def save_skills(con, posting_id, method, skills, split=None):
    """Replace what `method` found in this posting."""
    with con:  # all or nothing
        con.execute("DELETE FROM posting_skills WHERE posting_id = ? AND method = ?", (posting_id, method))
        con.executemany("INSERT INTO posting_skills VALUES (?, ?, ?)",
                        [(posting_id, s, method) for s in sorted(set(skills))])
        con.execute("INSERT OR REPLACE INTO processed (posting_id, method, split) VALUES (?, ?, ?)",
                    (posting_id, method, split))
