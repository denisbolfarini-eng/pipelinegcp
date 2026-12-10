import httpx
import pytest

from pipelinegcp.extractors.arbeitnow import fetch_arbeitnow_jobs


def test_fetch_arbeitnow_jobs_success() -> None:
    """Deve retornar a lista de vagas quando a API do Arbeitnow responder 200 OK."""
    fake_payload = {"data": [{"slug": "data-eng-1", "title": "Data Engineer"}]}

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=fake_payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    jobs = fetch_arbeitnow_jobs(client=client)

    assert len(jobs) == 1
    assert jobs[0]["title"] == "Data Engineer"


def test_fetch_arbeitnow_jobs_http_error() -> None:
    """Deve propagar httpx.HTTPStatusError quando a API retornar erro."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"error": "Internal Server Error"})

    client = httpx.Client(transport=httpx.MockTransport(handler))

    with pytest.raises(httpx.HTTPStatusError):
        fetch_arbeitnow_jobs(client=client)
