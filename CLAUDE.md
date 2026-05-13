# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Minimal Python/Flask web application containerized with Docker Compose. The app serves on port 8000.

## Commands

### Run with Docker Compose

```bash
docker compose up -d        # build and start (detached)
docker compose down         # stop and remove containers
docker compose logs web     # view logs
```

The app will be available at `http://localhost:8000`.

### Run locally (without Docker)

```bash
cd app
uv run app.py
```

To run with Flask's debug mode (auto-reload + debugger):

```bash
cd app
./run_debug.sh
```

## Architecture

Single-file Flask app ([app/app.py](app/app.py)) with no database or external services.

- `compose.yaml` — defines the `web` service, builds from `app/` using the `builder` stage, maps port 8000
- `app/Dockerfile` — multi-stage: `builder` (production) installs deps and runs the app; `dev-envs` extends builder with git and a vscode user for Dev Containers
- `app/requirements.txt` — only `flask`
