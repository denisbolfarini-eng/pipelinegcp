import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

GITHUB_ISSUES_URL = "https://api.github.com/repos/{repo}/issues"


def fetch_github_issues_jobs(
    repo: str = "backend-br/vagas",
    client: httpx.Client | None = None,
    timeout: float = 10.0,
) -> list[dict[str, Any]]:
    """Busca vagas abertas em repositórios de vagas do GitHub (Issues).

    Args:
        repo: Repositório no formato 'owner/repo' (ex: 'backend-br/vagas').
        client: Cliente httpx opcional (injeção de dependência para testes).
        timeout: Tempo limite da requisição em segundos.

    Returns:
        Lista de dicionários com as issues abertas.
    """
    if not repo.strip():
        raise ValueError("repo não pode ser vazio.")

    if client is None:
        with httpx.Client(timeout=timeout) as new_client:
            return fetch_github_issues_jobs(repo, client=new_client, timeout=timeout)

    url = GITHUB_ISSUES_URL.format(repo=repo)
    try:
        response = client.get(
            url,
            params={"state": "open", "per_page": 100},
            timeout=timeout,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Erro ao buscar vagas no GitHub Issues para '%s'", repo)
        raise

    issues: list[dict[str, Any]] = [
        item for item in response.json() if "pull_request" not in item
    ]
    logger.info("Coletadas %d vagas do GitHub (%s)", len(issues), repo)
    return issues
