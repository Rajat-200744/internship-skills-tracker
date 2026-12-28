"""Find skills with keyword patterns. This is the free baseline the LLM has to beat.

Run:  python keywords.py
"""
import re

# One regular expression per skill. \\b means "word boundary", so \\bjava\\b does not match "JavaScript".
PATTERNS = {
    "SQL": r"\bsql\b|\b(my|postgre)sql\b",
    "Python": r"\bpython\b",
    "Java": r"\bjava\b",
    "Scala": r"\bscala\b",
    "JavaScript": r"\bjavascript\b|\btypescript\b",
    "Power BI": r"\bpower\s?bi\b",
    "Tableau": r"\btableau\b",
    "Looker": r"\blooker\b",
    "Alteryx": r"\balteryx\b",
    "ETL/pipelines": r"\b(etl|elt)\b|\bdata (\w+ )?pipelines?\b",
    "Data modeling": r"\bdata model(s|ing)?\b|\bdimensional model",
    "Data quality": r"\bdata (quality|governance|integrity|validation)\b",
    "Snowflake": r"\bsnowflake\b",
    "Databricks": r"\bdatabricks\b",
    "Spark": r"\b(py)?spark\b",
    "dbt": r"\bdbt\b",
    "Airflow": r"\bairflow\b",
    "Kafka": r"\bkafka\b",
    "AWS": r"\baws\b|\bamazon web services\b",
    "Azure": r"\bazure\b",
    "Google Cloud": r"\bgcp\b|\bgoogle cloud\b|\bbigquery\b",
    "Statistics": r"\bstatistic(s|al)\b",
    "Machine learning": r"\bmachine learning\b|\bML\b",
    "Forecasting": r"\bforecast(s|ing)?\b",
    "A/B testing": r"\ba/b test|\bexperimentation\b",
    "Generative AI/LLMs": r"\bllms?\b|\bgenerative ai\b|\bgen ?ai\b|\blarge language model",
    "Git": r"\bgit(hub|lab)?\b",
    "Docker": r"\bdocker\b",
    "pandas": r"\bpandas\b",
}
# These depend on capital letters: "Excel" is the program, "excel" is a verb.
# R must not be part of "R&D", and must not be an initial such as "R. Smith".
CASE_SENSITIVE = {
    "Excel": r"\bExcel\b|\bEXCEL\b",
    "R": r"(?<![\w&.'’/-])R(?! equired)(?![\w&'’-]|\s*&|\.\s?[A-Z])|(?<=Python/)R\b|\bR(?=/Python)",
}
COMPILED = {s: re.compile(p, re.I) for s, p in PATTERNS.items()} | {
    s: re.compile(p) for s, p in CASE_SENSITIVE.items()}


def find_skills(text):
    """Return the set of skills whose pattern appears in the text."""
    return {skill for skill, pattern in COMPILED.items() if pattern.search(text)}


def main():
    from db import connect, save_skills

    con = connect()
    rows = con.execute("SELECT id, title, description FROM postings").fetchall()
    for r in rows:
        save_skills(con, r["id"], "keyword", find_skills(r["title"] + "\n" + r["description"]))
    print(f"Saved keyword skills for {len(rows)} postings.")


if __name__ == "__main__":
    main()
