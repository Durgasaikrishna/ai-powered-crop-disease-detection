"""Detection history, statistics, deletion, and PDF export endpoints backed by SQLite."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import Response

from ..database import (
    clear_history,
    delete_detection,
    get_detection_by_id,
    get_detection_stats,
    get_history,
)
from ..dependencies import get_current_user
from ..schemas import (
    AdvisoryDetail,
    DeleteHistoryResponse,
    HistoryDetailResponse,
    HistoryRecord,
    HistoryResponse,
    StatsResponse,
)
from ..services.advisory_service import AdvisoryNotFoundError
from ..services.pdf_service import build_detection_pdf, build_history_pdf

router = APIRouter(tags=["History"])


@router.get("/stats", response_model=StatsResponse)
def get_dashboard_stats(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> StatsResponse:
    """Return live dashboard statistics from SQLite, advisory data, and model state."""
    settings = request.app.state.settings
    advisory_service = request.app.state.advisory_service
    prediction_service = request.app.state.prediction_service

    db_stats = get_detection_stats(settings.db_path, user_id=current_user["id"])
    general = advisory_service.get_general_advisory()

    return StatsResponse(
        total_scans=int(db_stats["total_scans"]),
        healthy_count=int(db_stats["healthy_count"]),
        infected_count=int(db_stats["infected_count"]),
        avg_confidence_percent=float(db_stats["avg_confidence_percent"]),
        supported_crops=len(general.get("crops", {})),
        supported_classes=len(general.get("supported_diseases", [])),
        model_ready=prediction_service.is_model_ready(),
    )


@router.get("/history", response_model=HistoryResponse)
def list_detection_history(
    request: Request,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    search: str | None = Query(default=None),
    disease: str | None = Query(default=None),
    status: str | None = Query(default=None),
    current_user: dict = Depends(get_current_user),
) -> HistoryResponse:
    """Return previously saved crop disease detections with optional search & filters."""
    settings = request.app.state.settings
    rows = get_history(
        settings.db_path,
        limit=limit,
        offset=offset,
        user_id=current_user["id"],
        search=search,
        disease=disease,
        status=status,
    )
    records = [HistoryRecord(**row) for row in rows]
    return HistoryResponse(total=len(records), records=records)


@router.get("/history/export/pdf")
def export_history_pdf(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> Response:
    """Export all saved detection records for the current user as a downloadable PDF."""
    settings = request.app.state.settings
    rows = get_history(settings.db_path, limit=200, offset=0, user_id=current_user["id"])
    pdf_bytes = build_history_pdf(rows, farmer_name=current_user.get("full_name"))
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="kisanleaf_detection_history.pdf"'
        },
    )


@router.get("/history/{detection_id}", response_model=HistoryDetailResponse)
def get_history_detail(
    detection_id: int,
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> HistoryDetailResponse:
    """Return a single detection record along with its agricultural advisory details."""
    settings = request.app.state.settings
    advisory_service = request.app.state.advisory_service

    row = get_detection_by_id(settings.db_path, detection_id, user_id=current_user["id"])
    if row is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "RECORD_NOT_FOUND", "message": "Detection record not found."},
        )

    advisory_detail = None
    try:
        advisory_detail = AdvisoryDetail(
            **advisory_service.get_disease_advisory(str(row["disease_key"]))
        )
    except AdvisoryNotFoundError:
        advisory_detail = None

    return HistoryDetailResponse(record=HistoryRecord(**row), advisory=advisory_detail)


@router.get("/history/{detection_id}/pdf")
def export_single_detection_pdf(
    detection_id: int,
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> Response:
    """Export a single crop disease detection and its advisory as a PDF report."""
    settings = request.app.state.settings
    advisory_service = request.app.state.advisory_service

    row = get_detection_by_id(settings.db_path, detection_id, user_id=current_user["id"])
    if row is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "RECORD_NOT_FOUND", "message": "Detection record not found."},
        )

    advisory_raw = None
    try:
        advisory_raw = advisory_service.get_disease_advisory(str(row["disease_key"]))
    except AdvisoryNotFoundError:
        advisory_raw = None

    pdf_bytes = build_detection_pdf(
        row, advisory=advisory_raw, farmer_name=current_user.get("full_name")
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="kisanleaf_report_{detection_id}.pdf"'
        },
    )


@router.delete("/history/{detection_id}", response_model=DeleteHistoryResponse)
def remove_detection_record(
    detection_id: int,
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> DeleteHistoryResponse:
    """Delete a single detection record from SQLite."""
    settings = request.app.state.settings
    deleted = delete_detection(settings.db_path, detection_id, user_id=current_user["id"])
    if deleted is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "RECORD_NOT_FOUND", "message": "Detection record not found."},
        )
    return DeleteHistoryResponse(
        deleted=True,
        deleted_count=1,
        message=f"Deleted detection record #{detection_id}.",
    )


@router.delete("/history", response_model=DeleteHistoryResponse)
def clear_all_detection_history(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> DeleteHistoryResponse:
    """Clear all saved detection history records for the current user."""
    settings = request.app.state.settings
    count = clear_history(settings.db_path, user_id=current_user["id"])
    return DeleteHistoryResponse(
        deleted=True,
        deleted_count=count,
        message=f"Cleared {count} detection record(s) from history.",
    )
