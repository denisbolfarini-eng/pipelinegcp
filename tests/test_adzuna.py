import httpx
import pytest

from pipelinegcp.extractors.adzuna import fetch_adzuna_jobs


def test_fetch_adzuna_jobs_success() -> None:
    """Deve retornar a lista de vagas quando a Adzuna responder 200 OK."""
    fake_payload = {"results": [{"id": "az-1", "title": "Engenheiro de Dados"}]}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["app_id"] == "id123"
        assert request.url.params["app_key"] == "key123"
        return httpx.Response(200, json=fake_payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    jobs = fetch_adzuna_jobs("id123", "key123", client=client)

    assert len(jobs) == 1
    assert jobs[0]["title"] == "Engenheiro de Dados"


def test_fetch_adzuna_jobs_empty_credentials() -> None:
    """Deve lançar ValueError se app_id ou app_key estiverem vazios."""
    with pytest.raises(ValueError, match="obrigatórios"):
        fetch_adzuna_jobs("", "key123")
