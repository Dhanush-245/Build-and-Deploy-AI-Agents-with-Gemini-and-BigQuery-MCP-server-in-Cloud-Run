<h1 align="center">Gemini BigQuery MCP Data Agent</h1>

<p align="center">A read-only analytics agent that connects Gemini to public BigQuery data through Google's managed MCP server.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Gemini-Agent-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini">
  <img src="https://img.shields.io/badge/BigQuery-MCP-669DF6?style=for-the-badge&logo=googlebigquery&logoColor=white" alt="BigQuery MCP">
  <img src="https://img.shields.io/badge/Cloud%20Run-deployment-4285F4?style=for-the-badge&logo=googlecloud&logoColor=white" alt="Cloud Run">
</p>

## Overview

An Agent Development Kit (ADK) agent that uses Gemini and Google's managed
BigQuery MCP server to answer questions about the public NYC Citi Bike dataset.
It follows Google's
[Build and Deploy AI Agents with Gemini and BigQuery MCP server in Cloud Run](https://codelabs.developers.google.com/codelabs/cloud-run/cloud-run-adk-gemini-bq-mcp)
codelab.

## Architecture

The ADK agent authenticates with Application Default Credentials (ADC), sends
authenticated MCP requests to `https://bigquery.googleapis.com/mcp`, and uses
read-only tools to inspect and query
`bigquery-public-data.new_york_citibike`.

## Prerequisites

- A Google Cloud project with billing enabled
- `gcloud` authenticated with Application Default Credentials
- [`uv`](https://docs.astral.sh/uv/)
- Permission to use Vertex AI, BigQuery, Cloud Build, Artifact Registry, and
  Cloud Run

Enable the required APIs:

```bash
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  bigquery.googleapis.com \
  aiplatform.googleapis.com
```

## Configure

Copy `.env.example` to `env.sh`, replace the project ID, and load it:

```bash
cp .env.example env.sh
source env.sh
gcloud config set project "$GOOGLE_CLOUD_PROJECT"
gcloud auth application-default login
```

`env.sh`, local ADK sessions, bytecode, databases, and generated Cloud Run
service exports are intentionally ignored by Git.

## Run locally

From the repository root:

```bash
uv tool run --with "mcp==1.29.*" --from "google-adk[mcp]==2.4.*" \
  adk web --allow_origins="*" --port 8080 .
```

Open <http://localhost:8080>, select `data_agent`, and try:

> What data do you have?

## Deploy to Cloud Run

```bash
uv tool run --from "google-adk==2.4.0" adk deploy cloud_run \
  --with_ui \
  --project "$GOOGLE_CLOUD_PROJECT" \
  --region "$GOOGLE_CLOUD_REGION" \
  --service_name bq-data-agent \
  --app_name data_agent \
  data_agent \
  -- \
  --allow-unauthenticated \
  --max-instances 1 \
  --labels dev-tutorial=codelab-cloud-run-adk-gemini-bq-mcp \
  --set-env-vars "GOOGLE_GENAI_USE_ENTERPRISE=True,GOOGLE_CLOUD_PROJECT=${GOOGLE_CLOUD_PROJECT},GOOGLE_CLOUD_LOCATION=${GOOGLE_CLOUD_LOCATION}"
```

Get the deployed URL:

```bash
gcloud run services describe bq-data-agent \
  --project "$GOOGLE_CLOUD_PROJECT" \
  --region "$GOOGLE_CLOUD_REGION" \
  --format 'value(status.url)'
```

The codelab makes the demonstration UI public. For a real application, remove
`--allow-unauthenticated` and place authentication and authorization in front
of the service.

## Validate

Run the repository checks without requiring cloud credentials:

```bash
./scripts/check.sh
```

Cloud-connected validation requires valid ADC and may incur BigQuery/Cloud Run
charges. After opening the deployed UI, try:

> We have budget for 3 coffee trucks. We want to find the best city bike
> stations to place our coffee trucks.

## Push to GitHub

Create an empty GitHub repository, then initialize and push this directory:

```bash
git init -b main
git add .
git commit -m "Add Gemini BigQuery MCP data agent"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

## Cleanup

```bash
gcloud run services delete bq-data-agent \
  --project "$GOOGLE_CLOUD_PROJECT" \
  --region "$GOOGLE_CLOUD_REGION"
```

## License

Apache-2.0. See [LICENSE](LICENSE).

## Author

**Lingareddy Dhanush** · [GitHub](https://github.com/Dhanush-245)
