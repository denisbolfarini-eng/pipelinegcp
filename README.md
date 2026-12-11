# Radar de Vagas — Pipeline Serverless na GCP (Always Free Tier)

Pipeline de Engenharia de Dados ponta a ponta na Google Cloud Platform (GCP) que coleta diariamente vagas de tecnologia e dados (Greenhouse e Arbeitnow), armazena os dados brutos em NDJSON particionado no Cloud Storage (camada Bronze), normaliza, deduplica e extrai stacks no BigQuery (camada Silver) e alimenta um dashboard no Looker Studio.

## Arquitetura

- **Orquestração:** Cloud Workflows (YAML com retry exponencial) + Cloud Scheduler (agendamento diário)
- **Processamento:** Cloud Run Jobs (container Python 3.12 gerenciado com `uv`)
- **Data Lake (Bronze):** Cloud Storage (`us-central1`, NDJSON particionado por `dt=YYYY-MM-DD`)
- **Data Warehouse (Silver):** BigQuery (tabela particionada por `ingestion_date` e clusterizada por `source`)
- **BI:** Looker Studio conectado ao BigQuery
- **Qualidade & Testes:** `pytest` (mocks com `httpx.MockTransport` e `unittest.mock`) + `ruff`

## Como rodar localmente

```bash
# Instalar dependências
uv sync

# Rodar lint e testes unitários
uv run ruff check src/
uv run pytest -v
```

## Deploy na GCP (us-central1)

```bash
gcloud run jobs deploy pipeline-jobs-ingest --source . --region us-central1
gcloud workflows deploy pipeline-jobs-workflow --source=workflows/pipeline.yaml --location=us-central1
```