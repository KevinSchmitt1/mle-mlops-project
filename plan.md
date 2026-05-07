# MLOps Project Plan — Green Taxi Trip Duration

## How to use this plan

Work through each phase in order. Tick off each checkbox when done. Share your code with Claude for review after each phase — ask for hints if stuck, not full solutions. The reference for feature logic is `../mle-monitoring-in-ml/01-train-ml-model.ipynb`.

---

## Phase 1 — Refactor Training Code

**Goal:** Runnable training scripts outside any notebook.

### What to build
- `src/__init__.py` (empty)
- `src/preprocess.py` — data loading and feature engineering
- `src/train.py` — CLI entry point

### Checklist
- [ ] `src/preprocess.py` has a function that downloads/loads the parquet file
- [ ] `src/preprocess.py` has a function that filters trips and builds features
- [ ] `src/train.py` runs end-to-end: load → preprocess → train → log → save
- [ ] `.env` file exists with `MLFLOW_TRACKING_URI=sqlite:///mlflow.db`
- [ ] `python src/train.py` completes without errors
- [ ] `models/` contains a saved model artifact
- [ ] `mlflow ui` shows a completed run with RMSE logged

### Hints

Function signatures to aim for in `preprocess.py`:
```python
def load_data(year: int, month: int, color: str) -> pd.DataFrame: ...
def build_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]: ...
```

`train.py` flow:
```
load_dotenv()
→ mlflow.set_tracking_uri()
→ mlflow.set_experiment("green-taxi-monitoring")
→ load_data()
→ build_features()
→ train_test_split()
→ mlflow.start_run()
   → fit(), predict(), log_metric("rmse", ...), log_model(...)
```

### Done when
`python src/train.py` runs clean and a run appears in `mlflow ui`.

---

## Phase 2 — Version Data and Track Experiments with DVC

**Goal:** Reproducible pipeline — `dvc repro` reruns training end-to-end.

### What to build
- DVC initialised in the repo
- `data/raw/green_tripdata_2024-01.parquet` tracked by DVC
- `dvc.yaml` with a `train` stage
- `dvc.lock` committed

### Checklist
- [ ] `dvc init` completed, `.dvc/` committed
- [ ] Data file added: `dvc add data/raw/green_tripdata_2024-01.parquet`
- [ ] `data/raw/*.parquet` and `models/` in `.gitignore`
- [ ] `dvc.yaml` defines a `train` stage with correct deps and outs
- [ ] `dvc repro` runs from a clean checkout and produces a model
- [ ] `dvc.yaml`, `dvc.lock`, `data/raw/.gitignore`, `data/raw/*.dvc` committed to git

### Hints

`dvc.yaml` structure to aim for:
```yaml
stages:
  train:
    cmd: python src/train.py
    deps:
      - src/train.py
      - src/preprocess.py
      - data/raw/
    outs:
      - models/
```

No DVC remote is needed — `train.py` downloads data automatically if `data/raw/` is empty.

### Done when
`dvc repro` completes on a clean state and MLflow shows a new run.

---

## Phase 3 — Automate Training with GitHub Actions

**Goal:** CI runs `dvc repro` automatically on every relevant push.

### What to build
- `.github/workflows/train.yaml`

### Checklist
- [ ] Workflow triggers on push to `main` (filter: `src/**` or `dvc.yaml` changes)
- [ ] Steps: checkout → Python 3.11 → `pip install -r requirements.txt` → `dvc repro`
- [ ] Smoke test step imports `src.api` without error
- [ ] At least one successful green run visible in GitHub Actions

### Hints

No secrets needed — MLflow uses local SQLite and data downloads via public HTTP.

Smoke test idea:
```yaml
- name: Smoke test API module
  run: python -c "from src.api import app; print(app.title)"
```

### Done when
GitHub Actions tab shows a green run with `dvc repro` completing successfully.

---

## Phase 4 — Serve the Model via FastAPI

**Goal:** `POST /predict` returns a trip duration estimate.

### What to build
- `src/api.py`

### Checklist
- [ ] Pydantic request model with all 6 feature fields
- [ ] Model loaded at startup from MLflow (query best run by RMSE)
- [ ] `POST /predict` accepts features, returns `{"duration_minutes": float}`
- [ ] `GET /health` returns `{"status": "ok"}`
- [ ] `uvicorn src.api:app --reload` starts without errors
- [ ] A test `curl` or httpx call returns a valid prediction

### Hints

Request schema:
```python
class TripFeatures(BaseModel):
    PULocationID: int
    DOLocationID: int
    trip_distance: float
    passenger_count: int
    fare_amount: float
    total_amount: float
```

Loading the model at startup — look at `mlflow.sklearn.load_model()` and how to query runs via `MlflowClient`.

### Done when
`curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{...}'` returns a duration.

---

## Phase 5 — Add Monitoring

**Goal:** Observable system and model behaviour via Prometheus, Grafana, and Evidently.

### What to build
- Prometheus metrics in `src/api.py`
- `monitoring/prometheus.yaml`
- `monitoring/grafana/` provisioned dashboard
- `docker-compose.yaml` in project root
- `src/generate_report.py`

### Checklist

**Prometheus:**
- [ ] `GET /metrics` endpoint exposed in the API
- [ ] Counter: total predictions served
- [ ] Histogram: prediction latency in seconds
- [ ] Gauge: model RMSE (set at startup)

**Docker Compose:**
- [ ] `docker compose up` starts Prometheus and Grafana
- [ ] Prometheus successfully scrapes the API `/metrics` endpoint
- [ ] Grafana datasource provisioned (points to Prometheus)
- [ ] At least one dashboard panel shows predictions or latency

**Evidently:**
- [ ] `src/generate_report.py` loads reference data and recent predictions
- [ ] Runs `DataDriftPreset` and saves an HTML report to `reports/`
- [ ] `python src/generate_report.py` produces a readable HTML file

### Hints

Prometheus instrumentation pattern:
```python
from prometheus_client import Counter, Histogram, Gauge, make_asgi_app

PREDICTIONS = Counter("predictions_total", "Total predictions served")
LATENCY = Histogram("prediction_duration_seconds", "Prediction latency")
MODEL_RMSE = Gauge("model_rmse", "RMSE of the loaded model")
```

On Mac, use `host.docker.internal` instead of `localhost` in `prometheus.yaml` to scrape the API running outside Docker.

### Done when
`GET /metrics` returns Prometheus text, Grafana shows at least one live panel, and `generate_report.py` produces an HTML drift report.

---

## Phase Dependencies

```
Phase 1 ──► Phase 2 ──► Phase 3
Phase 1 ──► Phase 4 ──► Phase 5
```

Phases 3 and 4 can run in parallel once Phases 1 and 2 are done.

---

## Risks to Keep in Mind

| Risk | Level | Note |
|---|---|---|
| MLflow model URI hardcoded to a run ID | MEDIUM | Always query by experiment + best RMSE |
| `dvc repro` not detecting changes | LOW | Use `dvc repro --force` to debug |
| Prometheus can't scrape API from inside Docker | MEDIUM | Use `host.docker.internal` on Mac |
| Evidently API surface changed in v0.7.x | LOW | `DataDriftPreset` is stable; check docs if imports fail |
