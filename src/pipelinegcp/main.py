import logging
import os
from typing import Any

import httpx

from pipelinegcp.extractors.adzuna import fetch_adzuna_jobs
from pipelinegcp.extractors.arbeitnow import fetch_arbeitnow_jobs
from pipelinegcp.extractors.github_issues import fetch_github_issues_jobs
from pipelinegcp.extractors.greenhouse import fetch_greenhouse_jobs
from pipelinegcp.extractors.lever import fetch_lever_jobs
from pipelinegcp.loaders.bq_silver import load_silver_to_bigquery
from pipelinegcp.storage.gcs_bronze import read_companies_config, upload_json_to_bronze
from pipelinegcp.transformers.jobs_silver import (
    transform_adzuna_jobs,
    transform_arbeitnow_jobs,
    transform_github_issues_jobs,
    transform_greenhouse_jobs,
    transform_lever_jobs,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def run_pipeline() -> None:
    """Executa o pipeline completo com resiliência por fonte."""
    bucket_name = os.environ["BUCKET_NAME"]
    table_id = os.environ["BQ_TABLE_ID"]

    slugs = read_companies_config(bucket_name) or [
        s.strip()
        for s in os.getenv(
            "COMPANY_SLUGS",
            "brex,btgpactual,stone,quintoandar,gympass,ebanx,vtex,wildlifestudios,remote,rdstation",
        ).split(",")
        if s.strip()
    ]

    all_silver_records: list[dict[str, Any]] = []

    for slug in slugs:
        try:
            logger.info("Iniciando Greenhouse para '%s'", slug)
            raw_jobs = fetch_greenhouse_jobs(slug)
            upload_json_to_bronze(
                raw_jobs, bucket_name, source_name=f"greenhouse_{slug}"
            )
            all_silver_records.extend(
                transform_greenhouse_jobs(raw_jobs, company_slug=slug)
            )
        except httpx.HTTPError:
            logger.warning("Falha ao processar Greenhouse '%s'; seguindo para próxima.", slug)

    for repo in ("backend-br/vagas", "frontendbr/vagas", "datascience-br/vagas"):
        try:
            logger.info("Iniciando GitHub Issues (%s)", repo)
            gh_raw = fetch_github_issues_jobs(repo)
            upload_json_to_bronze(
                gh_raw, bucket_name, source_name=f"github_{repo.replace('/', '_')}"
            )
            all_silver_records.extend(transform_github_issues_jobs(gh_raw, repo=repo))
        except httpx.HTTPError:
            logger.warning("Falha ao processar GitHub Issues '%s'; seguindo.", repo)

    lever_slugs = [
        s.strip()
        for s in os.getenv("LEVER_SLUGS", "buser,neon").split(",")
        if s.strip()
    ]
    for slug in lever_slugs:
        try:
            logger.info("Iniciando Lever para '%s'", slug)
            lever_raw = fetch_lever_jobs(slug)
            upload_json_to_bronze(
                lever_raw, bucket_name, source_name=f"lever_{slug}"
            )
            all_silver_records.extend(
                transform_lever_jobs(lever_raw, company_slug=slug)
            )
        except httpx.HTTPError:
            logger.warning("Falha ao processar Lever '%s'; seguindo.", slug)

    try:
        logger.info("Iniciando Arbeitnow")
        arbeitnow_raw = fetch_arbeitnow_jobs()
        upload_json_to_bronze(arbeitnow_raw, bucket_name, source_name="arbeitnow")
        all_silver_records.extend(transform_arbeitnow_jobs(arbeitnow_raw))
    except httpx.HTTPError:
        logger.warning("Falha ao processar Arbeitnow; seguindo.")

    adzuna_id = os.getenv("ADZUNA_APP_ID", "").strip()
    adzuna_key = os.getenv("ADZUNA_APP_KEY", "").strip()
    if adzuna_id and adzuna_key:
        try:
            logger.info("Iniciando Adzuna BR")
            adzuna_raw = fetch_adzuna_jobs(adzuna_id, adzuna_key)
            upload_json_to_bronze(adzuna_raw, bucket_name, source_name="adzuna_br")
            all_silver_records.extend(transform_adzuna_jobs(adzuna_raw))
        except httpx.HTTPError:
            logger.warning("Falha ao processar Adzuna BR; seguindo.")

    load_silver_to_bigquery(all_silver_records, table_id)
    logger.info("Pipeline finalizado com sucesso (%d registros).", len(all_silver_records))


if __name__ == "__main__":
    run_pipeline()
