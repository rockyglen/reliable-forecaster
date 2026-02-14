# Reliable Forecaster: Rossmann sales Prediction

A production-grade MLOps system for predicting daily retail sales using LightGBM, Hopsworks Feature Store, and Prefect orchestration.

## project Overview

This project implements a complete machine learning lifecycle for forecasting Rossmann store sales. It focuses on **robustness** and **reliability** by incorporating data validation, feature engineering best practices, automated orchestration, and drift monitoring.

## Key Features

-   **Data Validation**: Uses [Pandera](https://pandera.readthedocs.io/) to enforce strict data schemas and prevent training-serving skew.
-   **Feature Store**: Leverages [Hopsworks](https://www.hopsworks.ai/) for offline/online feature management and model registry.
-   **Orchestration**: Managed by [Prefect](https://www.prefect.io/) for pipeline visibility, retries, and workflow management.
-   **Drift Monitoring**: Uses [Evidently AI](https://www.evidentlyai.com/) to generate statistical drift reports and detect model decay.
-   **Reproducible Environment**: Fully containerized with Docker and managed by `uv` for lightning-fast, reproducible dependency management.
-   **Infrastructure as Code**: Cloud resources defined via Terraform.

## Tech Stack

| Component          | Technology          |
| :----------------- | :------------------ |
| **Model**          | LightGBM            |
| **Feature Store**  | Hopsworks           |
| **Orchestration**  | Prefect             |
| **Validation**     | Pandera             |
| **Monitoring**     | Evidently AI        |
| **Package Management** | uv (python)    |
| **Containerization** | Docker              |
| **Infrastructure** | Terraform           |

## Project Structure

```text
reliable-forecaster/
├── src/                    # Core logic
│   ├── features.py         # Feature engineering & Spark safety layers
│   ├── monitor.py          # Drift detection logic
│   ├── schema.py           # Pandera validation schemas
│   └── ...
├── workflows/              # Prefect pipelines
│   ├── feature_pipeline.py  # Ingestion & feature storage
│   ├── training_pipeline.py # Model training & registration
│   └── inference_pipeline.py # Batch prediction
├── terraform/              # Infrastructure-as-Code
├── data/                   # Local data (gitignored)
├── Dockerfile              # Deployment container
└── pyproject.toml          # Project configuration & dependencies
```

## Getting Started

### Prerequisites

-   Python 3.12+
-   `uv` (recommended) or `pip`
-   Hopsworks account and API key

### Installation

1.  **Clone the repository**:
    ```bash
    git clone <repo-url>
    cd reliable-forecaster
    ```

2.  **Install dependencies**:
    ```bash
    uv sync
    ```

3.  **Set up environment**:
    Create a `.env` file in the root directory:
    ```env
    HOPSWORKS_API_KEY=your_api_key_here
    ```

### Running Pipelines

The pipelines are orchestrated by Prefect. You can run them locally:

-   **Feature Pipeline**: Ingest raw data and push to Hopsworks.
    ```bash
    uv run python workflows/feature_pipeline.py
    ```
-   **Training Pipeline**: Fetch features, train model, and register in Hopsworks.
    ```bash
    uv run python workflows/training_pipeline.py
    ```
-   **Inference Pipeline**: Download model and generate batch predictions.
    ```bash
    uv run python workflows/inference_pipeline.py
    ```

## Monitoring

Generate an HTML drift report to compare reference data with current production data:

```bash
uv run python src/monitor.py
```
This will produce a `drift_report.html` in the root directory.

## Containerization

Build and run the monitoring service inside Docker:

```bash
docker build -t reliable-forecaster .
docker run --env-file .env reliable-forecaster
```
