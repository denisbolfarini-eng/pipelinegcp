from datetime import date

from pipelinegcp.transformers.jobs_silver import (
    extract_stacks,
    transform_greenhouse_jobs,
)


def test_extract_stacks() -> None:
    """Deve extrair tecnologias ignorando maiúsculas/minúsculas e respeitando word boundaries."""
    text = "Buscamos pessoa com experiência em Python, SQL e BigQuery na GCP."
    stacks = extract_stacks(text)

    assert stacks == ["python", "sql", "gcp", "bigquery"]
    assert extract_stacks("") == []


def test_transform_greenhouse_jobs_deduplication_and_fields() -> None:
    """Deve deduplicar por job_id, normalizar campos e preencher ingestion_date."""
    raw_jobs = [
        {
            "id": 101,
            "title": "Senior Data Engineer",
            "content": "Experiência com Spark e Airflow.",
            "location": {"name": "São Paulo, SP"},
            "absolute_url": "https://boards.greenhouse.io/nubank/jobs/101",
        },
        {
            "id": 101,
            "title": "Senior Data Engineer (Duplicada)",
            "content": "Spark",
            "location": {"name": "São Paulo, SP"},
            "absolute_url": "https://boards.greenhouse.io/nubank/jobs/101",
        },
        {
            "id": "",
            "title": "Vaga sem ID",
        },
    ]

    result = transform_greenhouse_jobs(
        raw_jobs=raw_jobs,
        company_slug="nubank",
        ingestion_date=date(2026, 12, 10),
    )

    assert len(result) == 1
    assert result[0]["job_id"] == "101"
    assert result[0]["source"] == "greenhouse_nubank"
    assert result[0]["stacks"] == ["airflow", "spark"]
    assert result[0]["ingestion_date"] == "2026-12-10"
