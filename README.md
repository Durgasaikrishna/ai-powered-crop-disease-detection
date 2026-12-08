# KisanLeaf AI — Smart Plant Care, Healthy Harvests

**KisanLeaf AI** is an AI-Powered Crop Disease Detection, Agricultural Advisory & Smart Product Recommendation Platform designed to help farmers identify crop leaf diseases from photos, read clear symptoms and prevention steps, and explore compatible verified agricultural products.

> **Important Advisory Notice:** AI predictions are for guidance only. Always verify uncertain results and consult a local agricultural officer or Krishi Vigyan Kendra (KVK) before applying any pesticides or fertilizers.

---

## Features

- **Secure Farmer Authentication**: Dedicated landing Login page supporting **Mobile Number (Country Code + Password + 6-digit OTP verification)** and **Gmail/Email + Password**, plus **Create Account**, **Forgot/Reset Password**, **Remember Me**, and **Logout** backed by PBKDF2-SHA256 password hashing and SQLite sessions.
- **8-Language Selector (with Globe Icon)**: Instant translation across **English, Hindi, Telugu, Spanish, French, German, Arabic (RTL), and Chinese**, persisted in `localStorage` across login and protected pages.
- **Light & Dark Mode Switcher**: Top-right Sun/Moon icon buttons with smooth CSS transitions and `localStorage` persistence.
- **Farmer-Friendly React Web App**: Green-and-white agricultural theme (with dark forest theme), responsive hamburger navbar, and large accessible controls.
- **Image Upload & Live Camera Capture**: Upload leaf images from gallery or capture directly via device camera.
- **Real TensorFlow AI Classification**: Uses MobileNetV2 transfer learning (or optional custom CNN) trained on labeled leaf datasets—never uses fake or random predictions.
- **Honest Readiness & Uncertainty Handling**:
  - Clearly informs users if the TensorFlow model has not been trained yet (`503 MODEL_NOT_READY`).
  - Flags unclear photos or unsupported crops as **Uncertain** with guidance to retake a clearer photo.
- **Bilingual Agricultural Advisory**: Separate JSON knowledge files covering disease info, crop care, symptoms, prevention, water management, fertilizer guidance, and safe treatment steps.
- **SQLite Detection History & PDF Reports**: Stores previous scans (`id`, `crop_name`, `disease_name`, `confidence`, `image_filename`, `detected_at`) with search, filters, deletion, and downloadable PDF reports.
- **Smart Agricultural Product Recommendations (`/products`)**: Disease- and crop-compatible product recommendations backed by an admin-managed SQLite verified product catalogue (distinct from optional sample development entries), complete with active ingredients, label info, and safety precautions.
- **Separate Experimental PyTorch Pipeline**: Independent ResNet18 implementation in `frameworks/pytorch_model/` kept completely separate from the TensorFlow FastAPI backend.

---

## Supported Crops (Initial Set)

1. **Tomato** (టమోటా)
2. **Potato** (బంగాళాదుంప)
3. **Corn / Maize** (మొక్కజొన్న)
4. **Rice / Paddy** (వరి)
5. **Apple** (ఆపిల్)
6. **Grape** (ద్రాక్ష)

---

## Technology Stack

- **Frontend**: React.js (Vite), HTML5, CSS3, JavaScript, React Router, Lucide Icons
- **Backend**: Python, FastAPI, Uvicorn, Pydantic, Pillow
- **Primary Production AI**: TensorFlow / Keras (MobileNetV2 Transfer Learning)
- **Experimental AI**: PyTorch / TorchVision (ResNet18)
- **Database**: SQLite
- **Testing**: Pytest + FastAPI TestClient

---

## Folder Structure

```text
ai-powered-crop-disease-detection/
├── frontend/                   # React.js web application
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── components/         # Navbar, Footer, LoadingSpinner, Illustration
│       ├── context/            # LanguageContext (English / Telugu)
│       ├── i18n/               # translations.js
│       ├── pages/              # Home, Detect, Results, Advisory, History
│       ├── services/           # FastAPI REST client
│       └── styles/             # Green & white responsive CSS
├── backend/                    # FastAPI REST API + SQLite
│   ├── requirements.txt
│   └── app/
│       ├── config.py           # Environment variable configuration
│       ├── database.py         # SQLite helper functions
│       ├── main.py             # FastAPI app & CORS setup
│       ├── schemas.py          # Pydantic schemas
│       ├── routes/             # health, predict, advisory, history
│       └── services/           # image_validator, advisory_service, prediction_service
├── frameworks/                 # Separated AI/ML frameworks
│   ├── tensorflow_model/       # Production TF pipeline (dataset, model, train, evaluate, test_model, predict)
│   └── pytorch_model/          # Experimental PyTorch pipeline (dataset, model, train, evaluate, predict)
├── datasets/                   # Dataset instructions & preparation script
│   ├── README.md
│   └── prepare_dataset.py
├── models/                     # Trained model weights & class_names.json
│   ├── tensorflow/
│   └── pytorch/
├── advisory_data/              # Separate JSON advisory files (EN + TE)
│   ├── diseases.json
│   ├── crops.json
│   ├── symptoms.json
│   ├── prevention.json
│   └── treatments.json
├── docs/                       # Architecture, API reference, Farmer guide
├── tests/                      # Automated pytest suite
├── .env.example
└── README.md
```

---

## Prerequisites

- **Python**: 3.10 or 3.11+
- **Node.js**: 18+ and **npm**
- **Git**

---

## Step 1: Clone & Configure Environment Variables

```bash
# Copy environment templates
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

*(On Windows PowerShell, use `copy .env.example .env` etc.)*

---

## Step 2: Backend Setup (Python + FastAPI)

Create and activate a virtual environment from the project root:

```bash
# Create virtual environment
python -m venv .venv

# Activate on Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# OR on Windows CMD:
# .\.venv\Scripts\activate.bat
# OR on macOS/Linux:
# source .venv/bin/activate

# Install backend & TensorFlow dependencies
pip install -r backend/requirements.txt
```

Start the FastAPI backend server:

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Verify it is running by opening:
- Health endpoint: `http://localhost:8000/api/health`
- Interactive API docs: `http://localhost:8000/docs`

---

## Step 3: Frontend Setup (React.js)

Open a **second terminal**, navigate to `frontend/`, install dependencies, and start the dev server:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Step 4: Dataset Setup & AI Model Training (TensorFlow Production Model)

Until the model is trained, `/api/health` reports `model_ready: false` and `/api/predict` returns an honest message asking you to train the model first.

1. Download a publicly available labeled dataset such as **PlantVillage** (for Tomato, Potato, Corn, Apple, Grape) and a **Rice Leaf Disease** dataset (subject to their usage terms).
2. Place the raw class folders inside `datasets/raw/` (see [datasets/README.md](datasets/README.md)).
3. Prepare and split the dataset into `train/`, `val/`, and `test/`:

```bash
python datasets/prepare_dataset.py --raw-dir datasets/raw --output-dir datasets/processed
```

4. Train the **TensorFlow** production model:

```bash
python frameworks/tensorflow_model/train.py --dataset-dir datasets/processed --epochs 15 --fine-tune-epochs 5
```

This saves:
- `models/tensorflow/crop_disease_model.keras`
- `models/tensorflow/class_names.json`
- `models/tensorflow/training_metrics.json`

5. Evaluate the trained TensorFlow model on the test split:

```bash
python frameworks/tensorflow_model/evaluate.py --dataset-dir datasets/processed
```

6. Test prediction on a single leaf image via CLI:

```bash
python frameworks/tensorflow_model/test_model.py path/to/leaf_image.jpg
```

Once trained, restart or call the FastAPI backend—`/api/health` will report `"model_ready": true` and the React app will perform real disease detections!

---

## Optional: Experimental PyTorch Model

The PyTorch implementation is strictly separate from FastAPI and saved in `models/pytorch/`:

```bash
pip install -r frameworks/pytorch_model/requirements_pytorch.txt
python frameworks/pytorch_model/train.py --dataset-dir datasets/processed --epochs 12
python frameworks/pytorch_model/evaluate.py --dataset-dir datasets/processed
python frameworks/pytorch_model/predict.py path/to/leaf_image.jpg
```

---

## Running Automated Tests

From the project root (with the Python virtual environment activated):

```bash
pytest -v tests
```

The test suite verifies:
- `/api/health` and CORS configuration
- Image upload validation (invalid format, empty file, corrupted image, tiny image, oversized image)
- Honest `503 MODEL_NOT_READY` behavior when untrained
- Prediction response, uncertain image handling, and SQLite persistence
- Bilingual advisory JSON completeness and `/api/advisory` endpoints
- Dataset preparation & TensorFlow preprocessing utilities

---

## API Endpoints Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Check backend, SQLite, and TensorFlow model readiness |
| `POST` | `/api/predict` | Upload a crop leaf image and run disease detection |
| `GET` | `/api/advisory` | Get general crop care, water, fertilizer, and prevention tips |
| `GET` | `/api/advisory/{disease_name}` | Get bilingual symptoms, prevention, and treatment guidance |
| `GET` | `/api/history` | Get previous detection records stored in SQLite |
