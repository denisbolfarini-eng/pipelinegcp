import httpx
import pytest

from pipelinegcp.extractors.greenhouse import fetch_greenhouse_jobs


def test_fetch_greenhouse_jobs_success() -> None:
    """Deve retornar a lista de vagas quando a API responder 200 OK."""
    fake_payload = {"jobs": [{"id": 1, "title": "Data Engineer"}]}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["content"] == "true"
        return httpx.Response(200, json=fake_payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    jobs = fetch_greenhouse_jobs("nubank", client=client)

    assert len(jobs) == 1
    assert jobs[0]["title"] == "Data Engineer"


def test_fetch_greenhouse_jobs_http_error() -> None:
    """Deve propagar httpx.HTTPStatusError quando a API retornar erro (ex: 404)."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "Not Found"})

    client = httpx.Client(transport=httpx.MockTransport(handler))

    with pytest.raises(httpx.HTTPStatusError):
        fetch_greenhouse_jobs("empresa-inexistente", client=client)


def test_fetch_greenhouse_jobs_empty_slug() -> None:
    """Deve lançar ValueError se company_slug estiver vazio."""
    with pytest.raises(ValueError, match="company_slug"):
        fetch_greenhouse_jobs("   ")
