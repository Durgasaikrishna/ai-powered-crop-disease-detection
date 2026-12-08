# Trained Models Directory

Trained model artifacts are saved here and ignored in Git so large binary files are not committed.

## Subdirectories

- `models/tensorflow/` — **Production model** used by the FastAPI backend:
  - `crop_disease_model.keras`
  - `class_names.json`
  - `training_metrics.json`
  - `evaluation_report.json`
- `models/pytorch/` — **Experimental PyTorch model** (kept strictly separate from the TensorFlow backend pipeline):
  - `crop_disease_resnet18.pth`
  - `class_names.json`
  - `evaluation_report.json`

## Behavior When Model Is Not Trained Yet

If `models/tensorflow/crop_disease_model.keras` and `models/tensorflow/class_names.json` do not exist yet:
- `GET /api/health` reports `"model_ready": false`.
- `POST /api/predict` returns HTTP `503` with `MODEL_NOT_READY` rather than returning fake predictions.
