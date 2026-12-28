"""The fixed list of skills we track. Everything (hand labels, keywords, LLM) uses these names."""

SKILLS = {
    "Languages": ["SQL", "Python", "R", "Java", "Scala", "JavaScript"],
    "BI": ["Excel", "Power BI", "Tableau", "Looker", "Alteryx"],
    "Data engineering": ["ETL/pipelines", "Data modeling", "Data quality", "Snowflake", "Databricks",
                         "Spark", "dbt", "Airflow", "Kafka"],
    "Cloud": ["AWS", "Azure", "Google Cloud"],
    "Analysis": ["Statistics", "Machine learning", "Forecasting", "A/B testing"],
    "AI": ["Generative AI/LLMs"],
    "Tools": ["Git", "Docker", "pandas"],
}
ALL_SKILLS = [s for group in SKILLS.values() for s in group]
