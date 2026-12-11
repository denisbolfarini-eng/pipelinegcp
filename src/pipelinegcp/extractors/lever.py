import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

LEVER_API_URL = "https://api.lever.co/v0/postings/{company_slug}"


def fetch_lever_jobs(
    company_slug: str,
    client: httpx.Client | None = None,
    timeout: float = 10.0,
) -> list[dict[str, Any]]:
    """Busca vagas públicas de uma empresa na API do Lever.

    Args:
        company_slug: Identificador da empresa na URL do Lever.
        client: Cliente httpx opcional (injeção de dependência para testes).
        timeout: Tempo limite da requisição em segundos.

    Returns:
        Lista de dicionários contendo os dados brutos das vagas.
    """
    if not company_slug.strip():
        raise ValueError("company_slug não pode ser vazio.")

    if client is None:
        with httpx.Client(timeout=timeout) as new_client:
            return fetch_lever_jobs(company_slug, client=new_client, timeout=timeout)

    url = LEVER_API_URL.format(company_slug=company_slug)
    try:
        response = client.get(url, params={"mode": "json"}, timeout=timeout)
        response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Erro ao buscar vagas no Lever para '%s'", company_slug)
        raise

    jobs: list[dict[str, Any]] = response.json()
    logger.info("Coletadas %d vagas do Lever para '%s'", len(jobs), company_slug)
    return jobs
