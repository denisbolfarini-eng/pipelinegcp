import logging
from typing import Any

from google.cloud import bigquery

logger = logging.getLogger(__name__)

SILVER_SCHEMA: list[bigquery.SchemaField] = [
    bigquery.SchemaField("job_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("source", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("title", "STRING", mode="NULLABLE"),
    bigquery.SchemaField("location", "STRING", mode="NULLABLE"),
    bigquery.SchemaField("url", "STRING", mode="NULLABLE"),
    bigquery.SchemaField("stacks", "STRING", mode="REPEATED"),
    bigquery.SchemaField("ingestion_date", "DATE", mode="REQUIRED"),
]


def load_silver_to_bigquery(
    records: list[dict[str, Any]],
    table_id: str,
    client: bigquery.Client | None = None,
) -> int:
    """Carrega registros Silver no BigQuery via batch load particionado e clusterizado.

    Args:
        records: Lista de registros normalizados da camada Silver.
        table_id: ID completo da tabela (ex: 'automacoes-507000.jobs_dw.silver_jobs').
        client: Cliente BigQuery opcional (injeção de dependência para testes).

    Returns:
        Quantidade de registros carregados.
    """
    if not table_id.strip():
        raise ValueError("table_id é obrigatório.")
    if not records:
        logger.info("Nenhum registro para carregar em %s.", table_id)
        return 0

    partition_suffix = str(records[0]["ingestion_date"]).replace("-", "")
    partition_table_id = f"{table_id}${partition_suffix}"

    bq_client = client or bigquery.Client()
    job_config = bigquery.LoadJobConfig(
        schema=SILVER_SCHEMA,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="ingestion_date",
        ),
        clustering_fields=["source"],
    )

    load_job = bq_client.load_table_from_json(
        records, partition_table_id, job_config=job_config
    )
    load_job.result()

    logger.info("Carregados %d registros em %s.", len(records), partition_table_id)
    return len(records)
