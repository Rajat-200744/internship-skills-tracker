import pytest

from keywords import COMPILED, find_skills
from skills import ALL_SKILLS


def test_every_skill_has_a_pattern():
    assert set(ALL_SKILLS) - set(COMPILED) == set()


@pytest.mark.parametrize("text, expected", [
    ("Experience with SQL and Python", {"SQL", "Python"}),
    ("Build PowerBI or Tableau dashboards", {"Power BI", "Tableau"}),
    ("You will excel in a fast-paced environment", set()),
    ("Proficiency in Microsoft Excel", {"Excel"}),
    ("Join our R&D team", set()),
    ("Programming in R or Python", {"R", "Python"}),
    ("JavaScript experience", {"JavaScript"}),
    ("Exposure to AWS, Azure, or GCP", {"AWS", "Azure", "Google Cloud"}),
    ("Maintain data pipelines in Airflow and dbt", {"ETL/pipelines", "Airflow", "dbt"}),
    ("Interest in LLMs and generative AI", {"Generative AI/LLMs"}),
    ("Python/R and Java", {"Python", "R", "Java"}),
    ("Contact R. Smith in R & D", set()),
    ("Alteryx or Tableau preferred", {"Alteryx", "Tableau"}),
    ("We value teamwork", set()),
])
def test_find_skills(text, expected):
    assert find_skills(text) == expected
