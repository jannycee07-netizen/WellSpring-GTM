# Setup Guide

**Status:** Stages 3 and 4 are complete. Ollama 0.40.18 and `qwen3:0.6b` are installed locally; the client passed offline tests and a live chat check. Stage 9's Sheets adapter is implemented; follow `docs/integrations.md` to authorize a Google account and run its real health check.

## Planned local setup

The setup guide covers supported Python/MySQL/Ollama/n8n versions, Git checkout, virtual environment, dependency installation, configuration, schema setup, startup, and troubleshooting. Exact service setup is added in its approved stage.

## Stage 3 database scope

The local setup is limited to `wellspring_gtm`, a project-specific MySQL user with grants only on `wellspring_gtm.*`, and tables in that schema. The app connected successfully and verified the schema's table inventory. No other schemas or tables are targeted. The generated application credential is stored only in the ignored local `.env` file. Do not share that file or its password.

To confirm the expected tables in Workbench, run `SHOW TABLES FROM wellspring_gtm;`. The initial migration defines `schema_migrations`, `companies`, `contacts`, `research_records`, `workflow_executions`, and `execution_events`.

## Start the current foundation

Open PowerShell in the `wellspring-gtm-agent` folder and run:

```powershell
python -m app.main
```

Expected result: an informational log line saying the foundation started in the selected environment. Python 3.10 or newer is needed for the current type syntax; Stage 2 was developed with Python 3.12.

The app reads `APP_ENV` (`development`, `test`, or `production`) and `APP_LOG_LEVEL` (`DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`) from Windows environment variables. Defaults are `development` and `INFO`. Invalid values produce a clear configuration error. No secrets are read or displayed by this stage.

## Current Stage 1 review

Review `README.md`, `PROJECT_PLAN.md`, and the `business/` templates. Fill in business facts directly in the relevant documents or provide answers to Jane's assistant. Do not put real credentials in `.env.example` or in business documents.

## Database connection status

Stage 3 adds MySQL connection and repository code. The app's scoped account connected successfully and all six initial tables were verified. The `.env.example` file contains placeholders only. The current Stage 2 entry point still does not connect to MySQL.

## Ollama status

Stage 4 uses Ollama's local HTTP API. The server is reachable on this laptop, and `qwen3:0.6b` is installed and selected in the project's local `.env`. Configure `OLLAMA_BASE_URL` as a localhost address and set `OLLAMA_MODEL` to the exact name of an installed local model. `OLLAMA_TIMEOUT_SECONDS` defaults to 60. The client refuses non-local addresses and does not download models. Offline mock tests and a live chat check passed.

After Ollama is installed, running, and a model is available, open PowerShell in the project folder and run `python -m app.integrations.ollama_status` to check the server and configured model.
