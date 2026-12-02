# FraudGuard AI: Financial Fraud Detection Using Machine Learning

**FraudGuard AI** is an end-to-end machine learning benchmarking, business cost optimization, and real-time transaction scoring platform for imbalanced financial fraud detection.

It trains and compares five classifiers on imbalanced transaction datasets under strict **zero data-leakage** guarantees, quantifies why accuracy fails on rare-event fraud, translates model probabilities into expected business dollar losses, and explains individual predictions with SHAP.

---

## Key Features

- **Flexible Dataset Ingestion & Synthetic Benchmark**:
  - Built-in seeded synthetic generator (`50,000` rows, `~1.5%` fraud, zero PII) modeling high-amount night transactions, new accounts, international flags, distance from home, and 24-hour velocity bursts with realistic noise.
  - Upload any binary-labeled CSV (including the public **ULB / Kaggle Credit Card Fraud Detection** `Time, V1..V28, Amount, Class` schema) with automatic target candidate detection and UI target selector.
- **Automated Data Audit & EDA**:
  - Row/column counts, missingness audit, duplicate detection, domain inconsistency checks, IQR (`1.5 × IQR`) outlier scan, class imbalance ratio, Pearson correlation heatmap, categorical fraud rates, and overlaid Fraud vs Legit distributions.
- **Leak-Free ML Pipeline (`imblearn.pipeline.Pipeline`)**:
  - Exact duplicate removal and stratified train/test split (`80/20` default) **before** any preprocessing or resampling.
  - Median/mode imputation, `OneHotEncoder`, and `StandardScaler` (`ColumnTransformer`) fitted strictly on training folds.
  - Training-only imbalance strategies: **None**, **Class Weights** (`scale_pos_weight` for XGBoost), **SMOTE**, **Random Oversampling**, and **Random Undersampling**.
  - Five benchmarked classifiers: **Logistic Regression**, **Decision Tree**, **Random Forest**, **SVM (Calibrated LinearSVC / SVC)**, and **XGBoost**, with optional Stratified CV `RandomizedSearchCV` tuning.
- **Threshold & Business Cost Lab**:
  - Interactive decision-threshold slider (`0.01–0.99`) and FN/FP cost inputs (`$500` missed fraud vs `$15` false alarm default).
  - Live-updating expected cost curves, optimal threshold, Bayes optimal threshold, breakeven FP/TP ratio, net savings vs do-nothing baseline, and alerts per `10,000` transactions.
- **Explainability & Live Scoring**:
  - Global SHAP importance, model-derived feature importance, permutation importance (`average_precision`), Logistic Regression coefficients & odds ratios, and Decision Tree rules.
  - Single-transaction live scorer (with animated risk gauge, plain-English SHAP reasons, and "Fill Random Legit / Fraud" helpers) plus Batch CSV scoring & download.
- **Persistence & Exports**:
  - SQLite run history + `joblib` model persistence (`best_model.joblib` reloadable across server restarts).
  - Export benchmark metrics to CSV or one-click printable HTML/PDF report, plus FastAPI Swagger docs at `/docs`.

---

## Architecture

```mermaid
flowchart LR
    UI["Frontend SPA (ES2022 + Chart.js)"] -->|REST JSON / Multipart CSV| API["FastAPI Backend (/api/*)"]
    API --> Audit["Data Audit & EDA (IQR, Corr, Histograms)"]
    API --> Trainer["Background Trainer"]
    Trainer --> Split["Stratified Split (Untouched Test Set)"]
    Split --> Pipe["imblearn Pipeline: ColumnTransformer -> Resampler -> 5 Models"]
    Pipe --> Eval["Metrics, ROC/PR, Cost Curves & SHAP"]
    Eval --> Store[("SQLite DB + joblib Artifacts")]
    API --> Scorer["Single & Batch Predict + Local SHAP"]
    Store --> Scorer
```

---

## Quick Start (One Command)

### Option 1: Local Python (Windows / macOS / Linux)
Requires **Python 3.11+**.

```bash
pip install -r requirements.txt
python run.py
```

Or use the platform convenience scripts:
- **Windows PowerShell**: `.\start.ps1`
- **macOS / Linux**: `./start.sh` or `make dev`

Then open:
- **Web App**: `http://127.0.0.1:8000`
- **Interactive API Docs (Swagger)**: `http://127.0.0.1:8000/docs`

### Option 2: Docker Compose
```bash
docker compose up --build
```

---

## Observed Benchmark Results (50k Demo Data + SMOTE)

Evaluated on the untouched 20% stratified test split (`10,000` rows, `156` fraud cases, `1.56%` prevalence) at default threshold `0.50` using `SMOTE (Training Only)` (`seed=42`):

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC | Train Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| *All-Legitimate Baseline (Dummy)* | *98.44%* | *0.00%* | *0.00%* | *0.00%* | *0.5000* | *0.0156* | *0.00s* |
| **Logistic Regression** | 93.07% | 13.86% | 66.03% | 22.91% | 0.8320 | **0.4564** | 3.542s |
| **SVM (Calibrated)** | 92.24% | 12.47% | 66.03% | 20.98% | **0.8333** | 0.4513 | 1.419s |
| **XGBoost** | **98.72%** | **64.29%** | 40.38% | 49.61% | 0.8121 | 0.4100 | 4.029s |
| **Random Forest** | 98.34% | 47.28% | 55.77% | **51.18%** | 0.8153 | 0.3936 | 7.711s |
| **Decision Tree** | 97.04% | 25.00% | 44.87% | 32.11% | 0.7747 | 0.2653 | 1.502s |

> **Why Accuracy Is Misleading:** Predicting all transactions as legitimate achieves `98.44%` accuracy while catching `0` of `156` fraud cases (`0.00%` recall). Optimizing the decision threshold in the **Cost Lab** (`FN=$500`, `FP=$15`) lowers expected loss from `$78,000` (do-nothing) down to `$32,760` (`SVM (Calibrated)` at threshold `0.71`, `61.5%` recall, `280` alerts per 10k transactions).

---

## Screenshots

### Train & Configure (Live Progress & Benchmark History)
![Train and Configure](docs/screenshots/train_verified.png)

### Methodology & Light Mode
![Methodology Light Mode](docs/screenshots/light_theme_methodology.png)

---

## Running Tests

```bash
python -m pytest backend/tests -v
```

Tests verify:
- Synthetic generator reproducibility and zero-PII schema.
- **Zero data-leakage**: `StandardScaler` statistics are unaffected by test-set outliers, and SMOTE never alters the untouched test split.
- Exact classification metrics, accuracy-paradox dummy baseline, and business cost formulas.
- End-to-end training & SHAP explainability across all five models.
- FastAPI upload (including ULB format), single-class validation errors, background training, cost analysis, and single/batch prediction.

---

## Project Structure

```text
fraudguard-ai/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routers (dataset, train, predict, cost)
│   │   ├── ml/             # synthetic, audit, pipeline, metrics, explain
│   │   ├── schemas/        # Pydantic v2 validation models
│   │   └── services/       # SQLite/joblib storage & background trainer
│   └── tests/              # pytest unit & integration tests
├── frontend/
│   ├── index.html
│   ├── vendor/             # Vendored Chart.js UMD
│   └── src/
│       ├── api/            # Fetch client
│       ├── components/     # Layout, Chart.js + SVG charts, UI helpers
│       ├── pages/          # 8 SPA views
│       └── styles/         # Dark/light fintech CSS & print report rules
├── docs/screenshots/
├── requirements.txt
├── package.json
├── run.py / start.ps1 / start.sh / Makefile
└── Dockerfile / docker-compose.yml
```
