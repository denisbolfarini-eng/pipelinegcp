import httpx
import pytest

from pipelinegcp.extractors.lever import fetch_lever_jobs


def test_fetch_lever_jobs_success() -> None:
    """Deve retornar a lista de vagas quando a API do Lever responder 200 OK."""
    fake_payload = [{"id": "abc-1", "text": "Data Engineer"}]

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["mode"] == "json"
        return httpx.Response(200, json=fake_payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    jobs = fetch_lever_jobs("buser", client=client)

    assert len(jobs) == 1
    assert jobs[0]["text"] == "Data Engineer"


def test_fetch_lever_jobs_empty_slug() -> None:
    """Deve lançar ValueError se company_slug estiver vazio."""
    with pytest.raises(ValueError, match="company_slug"):
        fetch_lever_jobs("  ")
