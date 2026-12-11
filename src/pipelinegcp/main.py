import logging
import os

from typing import Any
from pipelinegcp.extractors.arbeitnow import fetch_arbeitnow_jobs
from pipelinegcp.extractors.greenhouse import fetch_greenhouse_jobs
from pipelinegcp.loaders.bq_silver import load_silver_to_bigquery
from pipelinegcp.storage.gcs_bronze import read_companies_config, upload_json_to_bronze
from pipelinegcp.transformers.jobs_silver import (
    transform_arbeitnow_jobs,
    transform_greenhouse_jobs,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def run_pipeline() -> None:
    """Executa o pipeline completo para todas as fontes configuradas."""
    bucket_name = os.environ["BUCKET_NAME"]
    table_id = os.environ["BQ_TABLE_ID"]

    slugs = read_companies_config(bucket_name) or [
        s.strip()
        for s in os.getenv("COMPANY_SLUGS", "quintoandar,stripe,gitlab").split(",")
        if s.strip()
    ]
    all_silver_records: list[dict[str, Any]] = []

    for slug in slugs:
        logger.info("Iniciando Greenhouse para '%s'", slug)
        raw_jobs = fetch_greenhouse_jobs(slug)
        upload_json_to_bronze(raw_jobs, bucket_name, source_name=f"greenhouse_{slug}")
        all_silver_records.extend(
            transform_greenhouse_jobs(raw_jobs, company_slug=slug)
        )

    logger.info("Iniciando Arbeitnow")
    arbeitnow_raw = fetch_arbeitnow_jobs()
    upload_json_to_bronze(arbeitnow_raw, bucket_name, source_name="arbeitnow")
    all_silver_records.extend(transform_arbeitnow_jobs(arbeitnow_raw))

    load_silver_to_bigquery(all_silver_records, table_id)
    logger.info("Pipeline finalizado com sucesso.")


if __name__ == "__main__":
    run_pipeline()
