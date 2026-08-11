# Data Engineering / ETL Pipeline

Production-like ETL platform with an HTML dashboard, backend API, independent
frontend/backend Python packages, shared quality tools, and exactly **20**
FE/BE Python version-combination branches.

## Current branch baseline

- Branch: `Python_FE3.11_BE3.13`
- Frontend Python: **3.11**
- Backend Python: **3.13**

## Architecture

See [ARCHITECTURE.txt](ARCHITECTURE.txt).

Flow: Dashboard → Frontend Python → Backend API → Pipeline Manager →
Orchestrator → Extraction → Raw → Transformation → Data Quality → Staging →
Loading → Monitoring → Dashboard.

## Quick start (current branch)

```bash
# Validate versions, build both packages, run tests + ETL checks
py -3.10 build_all.py

# Start backend (BE) + frontend (FE) with fail-fast version checks
py -3.10 run_etl_pipeline.py
```

Dashboard: `http://127.0.0.1:8766`  
Backend API: `http://127.0.0.1:8765`  
Health: `http://127.0.0.1:8765/health`

## FE/BE branch matrix

| # | Branch | Frontend | Backend |
|---|--------|----------|---------|
| 1 | Python_FE3.9_BE3.10 | 3.9 | 3.10 |
| 2 | Python_FE3.9_BE3.11 | 3.9 | 3.11 |
| 3 | Python_FE3.9_BE3.12 | 3.9 | 3.12 |
| 4 | Python_FE3.9_BE3.13 | 3.9 | 3.13 |
| 5 | Python_FE3.10_BE3.9 | 3.10 | 3.9 |
| 6 | Python_FE3.10_BE3.11 | 3.10 | 3.11 |
| 7 | Python_FE3.10_BE3.12 | 3.10 | 3.12 |
| 8 | Python_FE3.10_BE3.13 | 3.10 | 3.13 |
| 9 | Python_FE3.11_BE3.9 | 3.11 | 3.9 |
| 10 | Python_FE3.11_BE3.10 | 3.11 | 3.10 |
| 11 | Python_FE3.11_BE3.12 | 3.11 | 3.12 |
| 12 | Python_FE3.11_BE3.13 | 3.11 | 3.13 |
| 13 | Python_FE3.12_BE3.9 | 3.12 | 3.9 |
| 14 | Python_FE3.12_BE3.10 | 3.12 | 3.10 |
| 15 | Python_FE3.12_BE3.11 | 3.12 | 3.11 |
| 16 | Python_FE3.12_BE3.13 | 3.12 | 3.13 |
| 17 | Python_FE3.13_BE3.9 | 3.13 | 3.9 |
| 18 | Python_FE3.13_BE3.10 | 3.13 | 3.10 |
| 19 | Python_FE3.13_BE3.11 | 3.13 | 3.11 |
| 20 | Python_FE3.13_BE3.12 | 3.13 | 3.12 |

Same-version branches are forbidden.

## Quality layer

Shared only:

- `quality/tool-01` … `quality/tool-14`

Mapped to: beniget, cognitive-ast, cosmic-ray, coverage-py, coverage-py-beniget,
crosshair, jscpd, pip-audit, pydriller, pylint, pymcdc, radon-lizard,
semgrep-bandit, testmon.

No duplicate quality tools under frontend or backend packages.

## API

- `GET /` root info with live versions
- `GET /health`
- `GET /pipelines`, `GET /pipelines/{id}`, `POST /pipelines/{id}/run`
- `GET /jobs`, `GET /jobs/{id}`
- `GET /sources`, `/extractions`, `/transformations`, `/data-quality`, `/loads`
- `GET /monitoring`, `/metrics`

## Builds

Frontend and backend are independently buildable:

```bash
cd frontend_python && py -3.11 -m build
cd backend_python && py -3.13 -m build
```

Artifacts land in `frontend_python/dist/` and `backend_python/dist/`.

## Data preservation

Fixtures, schemas, pipeline definitions, configs, scripts, and quality tools
are retained across branches. Changes are additive.
