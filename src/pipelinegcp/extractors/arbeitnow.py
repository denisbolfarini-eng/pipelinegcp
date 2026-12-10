import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

ARBEITNOW_API_URL = "https://www.arbeitnow.com/api/job-board-api"


def fetch_arbeitnow_jobs(
    client: httpx.Client | None = None,
    timeout: float = 10.0,
) -> list[dict[str, Any]]:
    """Busca vagas públicas de tecnologia na API do Arbeitnow.

    Args:
        client: Cliente httpx opcional (injeção de dependência para testes).
        timeout: Tempo limite da requisição em segundos.

    Returns:
        Lista de dicionários contendo os dados brutos das vagas.

    Raises:
        httpx.HTTPError: Se houver falha de rede ou status HTTP >= 400.
    """
    if client is None:
        with httpx.Client(timeout=timeout) as new_client:
            return fetch_arbeitnow_jobs(client=new_client, timeout=timeout)

    try:
        response = client.get(ARBEITNOW_API_URL, timeout=timeout)
        response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Erro ao buscar vagas na API do Arbeitnow")
        raise

    jobs: list[dict[str, Any]] = response.json().get("data", [])
    logger.info("Coletadas %d vagas do Arbeitnow", len(jobs))
    return jobs
