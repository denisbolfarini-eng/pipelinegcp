import httpx
import pytest

from pipelinegcp.extractors.github_issues import fetch_github_issues_jobs


def test_fetch_github_issues_jobs_success() -> None:
    """Deve retornar apenas issues (ignorando pull requests) quando responder 200 OK."""
    fake_payload = [
        {"id": 1, "title": "[Remoto] Data Engineer", "body": "Python e SQL"},
        {"id": 2, "title": "PR ignorado", "pull_request": {}},
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=fake_payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    issues = fetch_github_issues_jobs("backend-br/vagas", client=client)

    assert len(issues) == 1
    assert issues[0]["title"] == "[Remoto] Data Engineer"


def test_fetch_github_issues_jobs_empty_repo() -> None:
    """Deve lançar ValueError se repo estiver vazio."""
    with pytest.raises(ValueError, match="repo"):
        fetch_github_issues_jobs("  ")
