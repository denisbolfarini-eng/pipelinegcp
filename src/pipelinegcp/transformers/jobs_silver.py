import re
from datetime import UTC, date, datetime
from typing import Any

TECH_KEYWORDS: tuple[str, ...] = (
    "python",
    "sql",
    "gcp",
    "bigquery",
    "airflow",
    "spark",
    "dbt",
    "docker",
    "terraform",
    "fabric",
)

_TECH_PATTERNS: dict[str, re.Pattern[str]] = {
    tech: re.compile(rf"\b{re.escape(tech)}\b", re.IGNORECASE)
    for tech in TECH_KEYWORDS
}


def extract_stacks(text: str) -> list[str]:
    """Extrai tecnologias conhecidas de um texto usando word boundaries."""
    if not text:
        return []
    return [tech for tech, pattern in _TECH_PATTERNS.items() if pattern.search(text)]


def transform_greenhouse_jobs(
    raw_jobs: list[dict[str, Any]],
    company_slug: str,
    ingestion_date: date | None = None,
) -> list[dict[str, Any]]:
    """Normaliza, deduplica e extrai stacks das vagas brutas do Greenhouse."""
    ref_date = (ingestion_date or datetime.now(UTC).date()).isoformat()
    seen_ids: set[str] = set()
    silver_records: list[dict[str, Any]] = []

    for job in raw_jobs:
        job_id = str(job.get("id", "")).strip()
        if not job_id or job_id in seen_ids:
            continue
        seen_ids.add(job_id)

        title = str(job.get("title", "")).strip()
        content = str(job.get("content", ""))
        location = (job.get("location") or {}).get("name", "")
        stacks = extract_stacks(f"{title} {content}")

        silver_records.append(
            {
                "job_id": job_id,
                "source": f"greenhouse_{company_slug}",
                "title": title,
                "location": str(location).strip(),
                "url": str(job.get("absolute_url", "")).strip(),
                "stacks": stacks,
                "ingestion_date": ref_date,
            }
        )

    return silver_records


def transform_arbeitnow_jobs(
    raw_jobs: list[dict[str, Any]],
    ingestion_date: date | None = None,
) -> list[dict[str, Any]]:
    """Normaliza, deduplica e extrai stacks das vagas brutas do Arbeitnow."""
    ref_date = (ingestion_date or datetime.now(UTC).date()).isoformat()
    seen_ids: set[str] = set()
    silver_records: list[dict[str, Any]] = []

    for job in raw_jobs:
        job_id = str(job.get("slug", "")).strip()
        if not job_id or job_id in seen_ids:
            continue
        seen_ids.add(job_id)

        title = str(job.get("title", "")).strip()
        description = str(job.get("description", ""))
        location = str(job.get("location", "")).strip()
        stacks = extract_stacks(f"{title} {description}")

        silver_records.append(
            {
                "job_id": job_id,
                "source": "arbeitnow",
                "title": title,
                "location": location,
                "url": str(job.get("url", "")).strip(),
                "stacks": stacks,
                "ingestion_date": ref_date,
            }
        )

    return silver_records
