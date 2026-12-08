"""Health check endpoint for backend, SQLite DB, and TensorFlow model readiness."""

from __future__ import annotations

from fastapi import APIRouter, Request

from ..database import init_db
from ..schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check(request: Request) -> HealthResponse:
    """Return backend, SQLite database, and TensorFlow AI model readiness status."""
    settings = request.app.state.settings
    prediction_service = request.app.state.prediction_service

    db_ready = True
    try:
        init_db(settings.db_path)
    except Exception:
        db_ready = False

    model_ready = prediction_service.is_model_ready()
    if model_ready:
        msg = "Backend and TensorFlow crop disease model are ready."
        msg_te = "బ్యాకెండ్ మరియు TensorFlow పంట వ్యాధి గుర్తింపు మోడల్ సిద్ధంగా ఉన్నాయి."
    else:
        msg = (
            "Backend is running, but the TensorFlow model is not trained yet. "
            "Train the model with `python frameworks/tensorflow_model/train.py`."
        )
        msg_te = (
            "బ్యాకెండ్ పనిచేస్తోంది, కానీ TensorFlow మోడల్ ఇంకా శిక్షణ పొందలేదు. "
            "దయచేసి ముందుగా మోడల్‌ను శిక్షణ ఇవ్వండి."
        )

    return HealthResponse(
        status="ok" if db_ready else "degraded",
        app_name=settings.app_name,
        database_ready=db_ready,
        model_ready=model_ready,
        framework="tensorflow",
        message=msg,
        message_te=msg_te,
    )
