# FastAPI REST API Reference

Base URL (local development): `http://localhost:8000`

Interactive Swagger docs are available at `http://localhost:8000/docs`.

## 1. Health Check

`GET /api/health`

Returns backend status, SQLite readiness, and whether the trained TensorFlow model is available.

Example response when model is not trained yet:

```json
{
  "status": "ok",
  "app_name": "AI Crop Disease Detection API",
  "database_ready": true,
  "model_ready": false,
  "framework": "tensorflow",
  "message": "Backend is running, but the TensorFlow model is not trained yet. Train the model with `python frameworks/tensorflow_model/train.py`.",
  "message_te": "బ్యాకెండ్ పనిచేస్తోంది, కానీ TensorFlow మోడల్ ఇంకా శిక్షణ పొందలేదు. దయచేసి ముందుగా మోడల్‌ను శిక్షణ ఇవ్వండి."
}
```

## 2. Predict Crop Disease

`POST /api/predict`

- **Content-Type**: `multipart/form-data`
- **Form field**: `file` (`.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`, max 10 MB by default)
- **Possible responses**:
  - `200 OK`: Returns detected crop, disease name (EN/TE), status (`healthy`, `infected`, or `uncertain`), confidence percentage, and bilingual advisory guidance.
  - `400 Bad Request`: Invalid format, empty file, oversized image, tiny image, or corrupted file.
  - `503 Service Unavailable`: `MODEL_NOT_READY` when the TensorFlow model has not been trained yet.

## 3. Disease Advisory

`GET /api/advisory/{disease_name}`

Accepts canonical keys (e.g. `Tomato___Early_blight`) or readable names (e.g. `Rice Brown Spot`). Returns English and Telugu summary, symptoms, prevention methods, treatment guidance, and safety disclaimer.

## 4. General Agricultural Advisory

`GET /api/advisory`

Returns crop care, water management, fertilizer guidance, general prevention tips, and the list of supported crop conditions.

## 5. Detection History, Stats & PDF Export

- `GET /api/stats` — Live farm scan statistics, supported crops/classes count, and model readiness (`Bearer` token required).
- `GET /api/history?limit=50&offset=0&search=&disease=&status=` — Filtered detection records from SQLite ordered newest first.
- `GET /api/history/{detection_id}` — Single detection record with full agricultural advisory details.
- `DELETE /api/history/{detection_id}` — Delete a single detection record.
- `DELETE /api/history` — Clear all saved detection history for the current user.
- `GET /api/history/{detection_id}/pdf` — Download a PDF report for one detection.
- `GET /api/history/export/pdf` — Download a summary PDF report of all saved detections.

## 6. Authentication Endpoints

- `POST /api/auth/register` — Create an account (email and/or mobile number + password) and issue a session token.
- `POST /api/auth/login/email` — Authenticate via Gmail/email and password (`remember_me` supported).
- `POST /api/auth/login/mobile` — Verify mobile number + password and issue a 6-digit OTP challenge.
- `POST /api/auth/otp/request` — Request/resend a 6-digit mobile OTP.
- `POST /api/auth/otp/verify` — Verify 6-digit OTP and issue a session token.
- `POST /api/auth/forgot-password` — Generate a 6-digit password reset code.
- `POST /api/auth/reset-password` — Verify reset code and update password (revokes older sessions).
- `GET /api/auth/me` — Return authenticated user profile (`Bearer` token required).
- `POST /api/auth/logout` — Revoke active session in SQLite.

## 7. Verified Products & Smart Recommendations

- `GET /api/products?category=&crop=&disease=&search=&sort=&section=` — List verified Indian agricultural products with INR (`₹`) prices, pack sizes, and sorting (`price_asc`, `price_desc`).
- `GET /api/products/search?q=&category=&crop=&disease=&sort=` — Search products by keyword, crop, disease, category, and INR price sort.
- `GET /api/products/{product_id}` — Fetch full verified INR price, label application instructions, ingredients, manufacturer, and safety information.
- `POST /api/products`, `PUT /api/products/{product_id}`, `DELETE /api/products/{product_id}` — Admin manage products in SQLite.
- `POST /api/products/{product_id}/image` — Upload a genuine packaging photograph for a product.
- `GET /api/recommendations/{disease}?crop=&confidence=&severity=&region=` — Get crop- and disease-compatible product recommendations.
- `POST /api/recommendations` — Get compatible product recommendations from JSON payload (`crop_name`, `disease`, `confidence`, `severity`, `region`).
