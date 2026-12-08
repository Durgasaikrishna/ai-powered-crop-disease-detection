"""Disease prediction endpoint accepting a crop leaf image."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile

from ..dependencies import get_current_user
from ..database import save_detection
from ..schemas import AdvisoryDetail, BilingualText, PredictionResponse, TopPredictionItem
from ..services.advisory_service import AdvisoryNotFoundError
from ..services.image_validator import ImageValidationError, validate_and_load_image
from ..services.prediction_service import ModelNotReadyError

router = APIRouter(tags=["Prediction"])


@router.post("/predict", response_model=PredictionResponse)
async def predict_crop_disease(
    request: Request,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
) -> PredictionResponse:
    """Validate an uploaded crop leaf image and run TensorFlow disease prediction."""
    settings = request.app.state.settings
    prediction_service = request.app.state.prediction_service
    advisory_service = request.app.state.advisory_service
    disclaimer = BilingualText(**advisory_service.get_disclaimer())

    try:
        rgb_image, raw_bytes, safe_ext = await validate_and_load_image(
            file, max_bytes=settings.max_image_bytes
        )
    except ImageValidationError as exc:
        raise HTTPException(
            status_code=400,
            detail={
                "code": exc.code,
                "message": exc.message,
                "message_te": exc.message_te,
            },
        ) from exc

    try:
        prediction = prediction_service.predict(rgb_image)
    except ModelNotReadyError as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "MODEL_NOT_READY",
                "message": (
                    "The AI crop disease model is not trained yet. "
                    "Please train the TensorFlow model first before running predictions."
                ),
                "message_te": (
                    "AI పంట వ్యాధి గుర్తింపు మోడల్ ఇంకా శిక్షణ పొందలేదు. "
                    "దయచేసి ముందుగా TensorFlow మోడల్‌ను శిక్షణ ఇవ్వండి."
                ),
                "technical_detail": str(exc),
            },
        ) from exc

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    timestamp_slug = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    saved_filename = f"{timestamp_slug}_{uuid.uuid4().hex[:10]}{safe_ext}"
    saved_path = settings.upload_dir / saved_filename
    saved_path.write_bytes(raw_bytes)

    top_items = [TopPredictionItem(**item) for item in prediction["top_predictions"]]
    disease_key = prediction["disease_key"]

    advisory_detail = None
    try:
        advisory_raw = advisory_service.get_disease_advisory(disease_key)
        advisory_detail = AdvisoryDetail(**advisory_raw)
    except AdvisoryNotFoundError:
        advisory_detail = None

    if prediction["is_uncertain"]:
        return PredictionResponse(
            detection_id=None,
            disease_key=disease_key,
            crop_name=prediction["crop_name"],
            crop_name_te=advisory_detail.crop_name_te if advisory_detail else prediction["crop_name"],
            disease_name=prediction["disease_name"],
            disease_name_te=(
                advisory_detail.disease_name_te if advisory_detail else prediction["disease_name"]
            ),
            is_healthy=prediction["is_healthy"],
            status="uncertain",
            confidence=prediction["confidence"],
            confidence_percent=prediction["confidence_percent"],
            is_uncertain=True,
            image_filename=saved_filename,
            detected_at=datetime.now(timezone.utc).isoformat(),
            message=(
                "The image is unclear or may not belong to a supported crop "
                "(Tomato, Potato, Corn, Rice, Apple, Grape). Please upload a clear, "
                "well-lit close-up photo of a single leaf or consult your local agricultural officer."
            ),
            message_te=(
                "ఫోటో స్పష్టంగా లేదు లేదా ఇది మద్దతు ఉన్న పంటలలో (టమోటా, బంగాళాదుంప, మొక్కజొన్న, వరి, ఆపిల్, ద్రాక్ష) "
                "ఒకటి కాకపోవచ్చు. దయచేసి మంచి వెలుతురులో ఒక ఆకు దగ్గరి ఫోటోను అప్‌లోడ్ చేయండి లేదా స్థానిక వ్యవసాయ అధికారిని సంప్రదించండి."
            ),
            top_predictions=top_items,
            advisory=None,
            disclaimer=disclaimer,
        )

    stored = save_detection(
        settings.db_path,
        crop_name=prediction["crop_name"],
        disease_name=prediction["disease_name"],
        disease_key=disease_key,
        status=prediction["status"],
        confidence=prediction["confidence"],
        image_filename=saved_filename,
        user_id=current_user["id"],
    )

    return PredictionResponse(
        detection_id=stored["id"],
        disease_key=disease_key,
        crop_name=prediction["crop_name"],
        crop_name_te=advisory_detail.crop_name_te if advisory_detail else prediction["crop_name"],
        disease_name=prediction["disease_name"],
        disease_name_te=(
            advisory_detail.disease_name_te if advisory_detail else prediction["disease_name"]
        ),
        is_healthy=prediction["is_healthy"],
        status=prediction["status"],
        confidence=prediction["confidence"],
        confidence_percent=prediction["confidence_percent"],
        is_uncertain=False,
        image_filename=saved_filename,
        detected_at=str(stored["detected_at"]),
        message=None,
        message_te=None,
        top_predictions=top_items,
        advisory=advisory_detail,
        disclaimer=disclaimer,
    )
