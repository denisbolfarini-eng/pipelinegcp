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
    tech: re.compile(rf"\b{re.escape(tech)}\b", re.IGNORECASE) for tech in TECH_KEYWORDS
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


def transform_github_issues_jobs(
    raw_issues: list[dict[str, Any]],
    repo: str = "backend-br/vagas",
    ingestion_date: date | None = None,
) -> list[dict[str, Any]]:
    """Normaliza, deduplica e extrai stacks das vagas do GitHub Issues (Brasil)."""
    ref_date = (ingestion_date or datetime.now(UTC).date()).isoformat()
    seen_ids: set[str] = set()
    silver_records: list[dict[str, Any]] = []

    for issue in raw_issues:
        job_id = str(issue.get("id", "")).strip()
        if not job_id or job_id in seen_ids:
            continue
        seen_ids.add(job_id)

        title = str(issue.get("title", "")).strip()
        body = str(issue.get("body") or "")
        stacks = extract_stacks(f"{title} {body}")

        silver_records.append(
            {
                "job_id": job_id,
                "source": f"github_{repo.replace('/', '_')}",
                "title": title,
                "location": "Brasil",
                "url": str(issue.get("html_url", "")).strip(),
                "stacks": stacks,
                "ingestion_date": ref_date,
            }
        )

    return silver_records


def transform_lever_jobs(
    raw_jobs: list[dict[str, Any]],
    company_slug: str,
    ingestion_date: date | None = None,
) -> list[dict[str, Any]]:
    """Normaliza, deduplica e extrai stacks das vagas brutas do Lever."""
    ref_date = (ingestion_date or datetime.now(UTC).date()).isoformat()
    seen_ids: set[str] = set()
    silver_records: list[dict[str, Any]] = []

    for job in raw_jobs:
        job_id = str(job.get("id", "")).strip()
        if not job_id or job_id in seen_ids:
            continue
        seen_ids.add(job_id)

        title = str(job.get("text", "")).strip()
        description = str(job.get("descriptionPlain", ""))
        location = (job.get("categories") or {}).get("location", "")
        stacks = extract_stacks(f"{title} {description}")

        silver_records.append(
            {
                "job_id": job_id,
                "source": f"lever_{company_slug}",
                "title": title,
                "location": str(location).strip(),
                "url": str(job.get("hostedUrl", "")).strip(),
                "stacks": stacks,
                "ingestion_date": ref_date,
            }
        )

    return silver_records


def transform_adzuna_jobs(
    raw_jobs: list[dict[str, Any]],
    ingestion_date: date | None = None,
) -> list[dict[str, Any]]:
    """Normaliza, deduplica e extrai stacks das vagas brutas da Adzuna BR."""
    ref_date = (ingestion_date or datetime.now(UTC).date()).isoformat()
    seen_ids: set[str] = set()
    silver_records: list[dict[str, Any]] = []

    for job in raw_jobs:
        job_id = str(job.get("id", "")).strip()
        if not job_id or job_id in seen_ids:
            continue
        seen_ids.add(job_id)

        title = str(job.get("title", "")).strip()
        description = str(job.get("description", ""))
        location = (job.get("location") or {}).get("display_name", "Brasil")
        stacks = extract_stacks(f"{title} {description}")

        silver_records.append(
            {
                "job_id": job_id,
                "source": "adzuna_br",
                "title": title,
                "location": str(location).strip(),
                "url": str(job.get("redirect_url", "")).strip(),
                "stacks": stacks,
                "ingestion_date": ref_date,
            }
        )

    return silver_records
