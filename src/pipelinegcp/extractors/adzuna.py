import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

ADZUNA_API_URL = "https://api.adzuna.com/v1/api/jobs/{country}/search/1"


def fetch_adzuna_jobs(
    app_id: str,
    app_key: str,
    what: str = "dados",
    country: str = "br",
    results_per_page: int = 50,
    client: httpx.Client | None = None,
    timeout: float = 10.0,
) -> list[dict[str, Any]]:
    """Busca vagas na API pública da Adzuna (padrão: Brasil).

    Args:
        app_id: ID da aplicação Adzuna.
        app_key: Chave da API Adzuna.
        what: Termo de busca (ex: 'dados', 'data engineer').
        country: Código do país (ex: 'br').
        results_per_page: Quantidade de resultados por página (máx 50).
        client: Cliente httpx opcional (injeção de dependência para testes).
        timeout: Tempo limite da requisição em segundos.

    Returns:
        Lista de dicionários contendo os dados brutos das vagas.
    """
    if not app_id.strip() or not app_key.strip():
        raise ValueError("app_id e app_key são obrigatórios.")

    if client is None:
        with httpx.Client(timeout=timeout) as new_client:
            return fetch_adzuna_jobs(
                app_id=app_id,
                app_key=app_key,
                what=what,
                country=country,
                results_per_page=results_per_page,
                client=new_client,
                timeout=timeout,
            )

    url = ADZUNA_API_URL.format(country=country)
    params: dict[str, str | int] = {
        "app_id": app_id,
        "app_key": app_key,
        "what": what,
        "results_per_page": results_per_page,
    }
    try:
        response = client.get(
            url,
            params=params,
            headers={"Accept": "application/json"},
            timeout=timeout,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Erro ao buscar vagas na Adzuna (%s) para '%s'", country, what)
        raise

    jobs: list[dict[str, Any]] = response.json().get("results", [])
    logger.info("Coletadas %d vagas da Adzuna (%s)", len(jobs), country)
    return jobs
