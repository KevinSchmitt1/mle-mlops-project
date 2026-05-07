# CLAUDE.md — Green Taxi MLOps Project

## Project Overview

Bootcamp MLOps miniproject. The goal is to operationalize a Linear Regression model that predicts NYC Green Taxi trip duration — moving from an exploratory notebook to a reproducible, automated, and monitored ML system.

## Student Learning Context

- Kevin is a bootcamp student working through this as a final miniproject to test understanding
- **Do not solve phases for him** — provide hints, function signatures, and directional guidance only
- When he shares code, review it and give feedback rather than rewriting it
- If he is stuck, ask a question first before giving the answer

## Reference Material

The training logic lives in a sibling repository:
- Notebook: `../mle-monitoring-in-ml/01-train-ml-model.ipynb`
- That notebook is the "experimentation" phase — this project operationalizes it
- Do not suggest opening `solution/` — it exists as a reference for the instructor, not the student

## Project Decisions (agreed in session)

| Decision | Choice |
|---|---|
| DVC remote | None — `train.py` downloads data via public HTTP if absent |
| MLflow backend | Local mlflow directory on local |
| MLflow experiment name | `green-taxi-monitoring` |
| CI secrets | None needed |
| Monitoring stack | docker-compose (Prometheus + Grafana) |

## Dataset and Model

- **Dataset:** NYC Green Taxi, January 2024 (`green_tripdata_2024-01.parquet`)
- **Download URL:** `https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-01.parquet`
- **Model:** `LinearRegression` (scikit-learn)
- **Features:** `PULocationID`, `DOLocationID`, `trip_distance`, `passenger_count`, `fare_amount`, `total_amount`
- **Target:** `duration` — derived from `lpep_pickup_datetime` / `lpep_dropoff_datetime`, in minutes
- **Filters:** duration 1–60 min, passenger_count 1–7

## Tech Stack

- Python 3.11
- FastAPI + uvicorn
- DVC 3.x
- MLflow 3.x
- scikit-learn
- evidently 0.7.x
- prometheus-client
- docker-compose (Prometheus + Grafana)

## Target File Structure

```
.
├── .github/workflows/
│   └── train.yaml
├── data/raw/                  # gitignored, DVC-tracked
├── src/
│   ├── __init__.py
│   ├── preprocess.py
│   ├── train.py
│   ├── api.py
│   └── generate_report.py
├── monitoring/
│   ├── prometheus.yaml
│   └── grafana/
├── models/                    # gitignored, DVC output
├── reports/                   # gitignored
├── .dvc/
├── dvc.yaml
├── dvc.lock
├── docker-compose.yaml
├── requirements.txt
├── .env
├── plan.md
└── CLAUDE.md
```

## Plan

See [plan.md](plan.md) for the phase-by-phase checklist.

## How to Work With Claude on This Project

- Share code you've written phase by phase for review
- Ask for hints when stuck, not full implementations
- Use `/everything-claude-code:code-review` after completing each phase
- Claude should flag issues but not rewrite your code unprompted
