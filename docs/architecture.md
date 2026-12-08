# System Architecture

## Overview

The AI-Powered Crop Disease Detection & Agricultural Advisory System separates the user interface, REST backend, TensorFlow production AI pipeline, experimental PyTorch pipeline, datasets, saved models, and agricultural advisory data into independent directories.

```mermaid
flowchart LR
    U[Farmer Browser / Mobile React App] -->|POST /api/predict| API[FastAPI Backend]
    U -->|GET /api/advisory| API
    U -->|GET /api/history| API
    API -->|Validate & Preprocess| VAL[Image Validator]
    VAL -->|RGB 224x224| TF[TensorFlow Production Predictor]
    TF -->|Loads| M[(models/tensorflow/)]
    API -->|Loads JSON| ADV[(advisory_data/)]
    API -->|Stores & Reads| DB[(SQLite backend/data/crop_disease.db)]
```

## Framework Separation

- **Production Pipeline (`frameworks/tensorflow_model/`)**: Exclusively used by `backend/app/services/prediction_service.py` to serve `POST /api/predict`.
- **Experimental Pipeline (`frameworks/pytorch_model/`)**: Completely standalone ResNet18 training, evaluation, and CLI inference scripts saving checkpoints to `models/pytorch/`. Never imported by FastAPI.
- **No Fake Predictions**: If `models/tensorflow/crop_disease_model.keras` has not been trained yet, `/api/health` reports `model_ready: false` and `/api/predict` returns HTTP `503 MODEL_NOT_READY`.
