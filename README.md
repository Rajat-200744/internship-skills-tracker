# Internship Skills Tracker

Which skills do data internships really ask for? This project collects live US postings from public company
job boards, finds the skills in each one, and shows the results by type of role.

## Results so far (110 postings, December 2026)

| Role | Postings | Top skills |
|---|---|---|
| Analytics/Other | 59 | SQL 53%, Python 51%, Statistics 42%, Excel 41% |
| Engineering | 25 | SQL 80%, Python 76%, ETL/pipelines 72%, Data quality 56% |
| Science | 26 | Python 100%, Statistics 77%, SQL 73%, Machine learning 62% |

Across all postings, Python (68%) and SQL (64%) come up most. These numbers use keyword matching.

**How reliable is that?** The check uses AI-generated labels for 20 random postings. Compared with those
labels, the keyword finder had 94% precision and 92% recall. This is a small sample, and no person has
checked the labels. The finder most often missed generative AI and data quality, and wrongly added Statistics
when it was only listed as a major.

The dashboard is `docs/index.html`.

## How it works
| File | What it does |
|---|---|
| `collect.py` | Saves data internship postings from Greenhouse, Lever and Ashby feeds to SQLite |
| `db.py`, `skills.py` | Database tables and the list of 31 tracked skills |
| `keywords.py` | Finds skills with regular expressions (the baseline) |
| `llm_extract.py` | Optional: finds skills with an LLM API. Not run yet |
| `label.py` | Optional: lets a person label postings by hand |
| `reference_labels.json` | AI-generated labels for 20 random postings |
| `accuracy.py` | Precision, recall and F1 of each method against the labels |
| `queries.sql`, `run_sql.py` | SQL analysis |
| `dashboard.py` | Builds the web dashboard and the CSV files for Tableau |

## Run it
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python collect.py
python keywords.py
python run_sql.py
python accuracy.py
python dashboard.py
pytest
```
`python llm_extract.py` is optional. It costs money and needs an API key:
set `ANTHROPIC_API_KEY` in your terminal first.

## Limits
- Only companies on the boards in `boards.json`. Large employers that use Workday are missing.
- Non-US postings are filtered by location name, which can miss some.
- Keyword matching makes known mistakes. For example, it counts "majoring in Statistics" as the skill Statistics.
- Roles are grouped by words in the job title.
- Posting text belongs to the employers, so `data/` is not uploaded. `exports/` has only titles, links and skills.
