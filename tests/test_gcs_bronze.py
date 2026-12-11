from datetime import date
from unittest.mock import MagicMock

import pytest

from pipelinegcp.storage.gcs_bronze import upload_json_to_bronze


def test_upload_json_to_bronze_success() -> None:
    """Deve formatar em NDJSON, particionar por data e chamar upload_from_string."""
    mock_client = MagicMock()
    mock_bucket = mock_client.bucket.return_value
    mock_blob = mock_bucket.blob.return_value

    sample_jobs = [
        {"id": 1, "title": "Data Engineer"},
        {"id": 2, "title": "Analytics Engineer"},
    ]
    ref_date = date(2026, 12, 10)

    uri = upload_json_to_bronze(
        data=sample_jobs,
        bucket_name="meu-bucket-bronze",
        source_name="greenhouse_nubank",
        client=mock_client,
        reference_date=ref_date,
    )

    expected_path = "raw/greenhouse_nubank/dt=2026-12-10/jobs.ndjson"
    assert uri == f"gs://meu-bucket-bronze/{expected_path}"
    mock_client.bucket.assert_called_once_with("meu-bucket-bronze")
    mock_bucket.blob.assert_called_once_with(expected_path)

    expected_ndjson = (
        '{"id": 1, "title": "Data Engineer"}\n{"id": 2, "title": "Analytics Engineer"}'
    )
    mock_blob.upload_from_string.assert_called_once_with(
        expected_ndjson,
        content_type="application/x-ndjson",
    )


def test_upload_json_to_bronze_empty_args() -> None:
    """Deve lançar ValueError se bucket_name ou source_name estiverem vazios."""
    with pytest.raises(ValueError, match="obrigatórios"):
        upload_json_to_bronze(data=[], bucket_name="", source_name="greenhouse_nubank")
