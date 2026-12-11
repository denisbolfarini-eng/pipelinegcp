import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

GREENHOUSE_API_URL = "https://boards-api.greenhouse.io/v1/boards/{company_slug}/jobs"


def fetch_greenhouse_jobs(
    company_slug: str,
    client: httpx.Client | None = None,
    timeout: float = 10.0,
) -> list[dict[str, Any]]:
    """Busca vagas públicas de uma empresa na API do Greenhouse.

    Args:
        company_slug: Identificador da empresa na URL do Greenhouse (ex: 'nubank').
        client: Cliente httpx opcional (injeção de dependência para testes).
        timeout: Tempo limite da requisição em segundos.

    Returns:
        Lista de dicionários contendo os dados brutos das vagas.

    Raises:
        ValueError: Se company_slug estiver vazio.
        httpx.HTTPError: Se houver falha de rede ou status HTTP >= 400.
    """
    if not company_slug.strip():
        raise ValueError("company_slug não pode ser vazio.")

    if client is None:
        with httpx.Client(timeout=timeout) as new_client:
            return fetch_greenhouse_jobs(
                company_slug, client=new_client, timeout=timeout
            )

    url = GREENHOUSE_API_URL.format(company_slug=company_slug)
    try:
        response = client.get(url, params={"content": "true"}, timeout=timeout)
        response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Erro ao buscar vagas no Greenhouse para '%s'", company_slug)
        raise

    jobs: list[dict[str, Any]] = response.json().get("jobs", [])
    logger.info("Coletadas %d vagas do Greenhouse para '%s'", len(jobs), company_slug)
    return jobs
