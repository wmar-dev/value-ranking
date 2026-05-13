# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Flask web app for ranking personal values via head-to-head comparisons, using Elo and Bradley-Terry scoring. Containerized with Docker Compose, serves on port 8000.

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
bash run_debug.sh   # runs with FLASK_DEBUG=1
```

## Architecture

- `compose.yaml` — defines the `web` service, builds from `app/` using the `builder` stage, maps port 8000
- `app/Dockerfile` — multi-stage: `builder` (production) installs deps and runs the app; `dev-envs` extends builder with git and a vscode user for Dev Containers
- `app/app.py` — Flask routes: `/` (matchup), `/vote` (POST, records result), `/leaderboard`
- `app/db.py` — `init_db()` creates SQLite schema and seeds `items` from `data/values.txt`; `query_db()` loads items and matches into pandas DataFrames
- `app/ranking/ranking.py` — `elo_rankings()` and `bradley_terry_rankings()` functions
- `app/ranking/eloranker.py` — Elo rating implementation
- `app/ranking/bradleyterryranker.py` — Bradley-Terry model (iterative MLE)
- `app/templates/` — Jinja2 templates: `base.html`, `index.html` (matchup), `leaderboard.html`, `macros.jinja`
- `app/static/ranking.css` — stylesheet
- `app/data/rankings.db` — SQLite database (gitignored, created at runtime)
- `app/data/values.txt` — source list of values, one per line

## Key behaviours

- Matchup selection: filters to Elo-close items, then uses Thompson sampling (Beta distribution) to prioritise items with fewer matches
- Leaderboard sorts by Bradley-Terry score; unranked items (no matches) receive the minimum ranked score
- Matchup result is cached with `flask_caching`; cache is invalidated on each vote
