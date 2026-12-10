from unittest.mock import MagicMock

import pytest

from pipelinegcp.loaders.bq_silver import load_silver_to_bigquery


def test_load_silver_to_bigquery_success() -> None:
    """Deve chamar load_table_from_json, aguardar result() e retornar total de registros."""
    mock_client = MagicMock()
    mock_job = mock_client.load_table_from_json.return_value

    records = [
        {
            "job_id": "101",
            "source": "greenhouse_nubank",
            "title": "Data Engineer",
            "location": "São Paulo",
            "url": "https://example.com/101",
            "stacks": ["python", "sql"],
            "ingestion_date": "2026-12-10",
        }
    ]

    loaded = load_silver_to_bigquery(
        records=records,
        table_id="automacoes-507000.jobs_dw.silver_jobs",
        client=mock_client,
    )

    assert loaded == 1
    mock_client.load_table_from_json.assert_called_once()
    mock_job.result.assert_called_once()


def test_load_silver_to_bigquery_empty_records() -> None:
    """Deve retornar 0 sem chamar o BigQuery quando não houver registros."""
    mock_client = MagicMock()
    loaded = load_silver_to_bigquery(
        records=[],
        table_id="automacoes-507000.jobs_dw.silver_jobs",
        client=mock_client,
    )

    assert loaded == 0
    mock_client.load_table_from_json.assert_not_called()


def test_load_silver_to_bigquery_empty_table_id() -> None:
    """Deve lançar ValueError se table_id estiver vazio."""
    with pytest.raises(ValueError, match="table_id"):
        load_silver_to_bigquery(records=[{"job_id": "1"}], table_id="  ")
