import json
import logging
from datetime import UTC, date, datetime
from typing import Any

from google.cloud import storage

logger = logging.getLogger(__name__)


def upload_json_to_bronze(
    data: list[dict[str, Any]],
    bucket_name: str,
    source_name: str,
    client: storage.Client | None = None,
    reference_date: date | None = None,
) -> str:
    """Salva uma lista de registros em formato NDJSON particionado por data no GCS.

    Args:
        data: Lista de dicionários (registros brutos).
        bucket_name: Nome do bucket Bronze (ex: 'automacoes-507000-jobs-bronze').
        source_name: Nome da fonte (ex: 'greenhouse_nubank').
        client: Cliente GCS opcional (injeção de dependência para testes).
        reference_date: Data de partição opcional (padrão: data atual em UTC).

    Returns:
        URI completo do arquivo salvo no GCS (gs://bucket/caminho).

    Raises:
        ValueError: Se bucket_name ou source_name estiverem vazios.
    """
    if not bucket_name.strip() or not source_name.strip():
        raise ValueError("bucket_name e source_name são obrigatórios.")

    gcs_client = client or storage.Client()
    partition_date = (reference_date or datetime.now(UTC).date()).isoformat()
    blob_path = f"raw/{source_name}/dt={partition_date}/jobs.ndjson"

    ndjson_content = "\n".join(
        json.dumps(record, ensure_ascii=False) for record in data
    )

    bucket = gcs_client.bucket(bucket_name)
    blob = bucket.blob(blob_path)
    blob.upload_from_string(ndjson_content, content_type="application/x-ndjson")

    gcs_uri = f"gs://{bucket_name}/{blob_path}"
    logger.info("Upload concluído: %d registros salvos em %s", len(data), gcs_uri)
    return gcs_uri


def read_companies_config(
    bucket_name: str,
    blob_path: str = "config/greenhouse_companies.json",
    client: storage.Client | None = None,
) -> list[str]:
    """Lê a lista de empresas do Greenhouse a partir de um JSON no GCS."""
    gcs_client = client or storage.Client()
    blob = gcs_client.bucket(bucket_name).blob(blob_path)
    if not blob.exists():
        logger.warning("Config %s não encontrada em %s.", blob_path, bucket_name)
        return []
    companies: list[str] = json.loads(blob.download_as_text())
    return [c.strip() for c in companies if c.strip()]
