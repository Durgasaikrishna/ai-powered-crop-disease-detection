"""Agricultural advisory endpoints serving bilingual disease and crop care data."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from ..dependencies import get_current_user
from ..schemas import AdvisoryDetail, GeneralAdvisoryResponse
from ..services.advisory_service import AdvisoryNotFoundError

router = APIRouter(tags=["Advisory"])


@router.get("/advisory", response_model=GeneralAdvisoryResponse)
def get_general_advisory(
    request: Request,
    _current_user: dict = Depends(get_current_user),
) -> GeneralAdvisoryResponse:
    """Return crop care, disease prevention, water, and fertilizer guidance."""
    advisory_service = request.app.state.advisory_service
    data = advisory_service.get_general_advisory()
    return GeneralAdvisoryResponse(**data)


@router.get("/advisory/{disease_name}", response_model=AdvisoryDetail)
def get_disease_advisory(
    disease_name: str,
    request: Request,
    _current_user: dict = Depends(get_current_user),
) -> AdvisoryDetail:
    """Return bilingual disease info, symptoms, prevention, and treatment guidance."""
    advisory_service = request.app.state.advisory_service
    try:
        data = advisory_service.get_disease_advisory(disease_name)
        return AdvisoryDetail(**data)
    except AdvisoryNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "ADVISORY_NOT_FOUND",
                "message": str(exc),
                "message_te": f"'{disease_name}' కు సంబంధించిన వ్యవసాయ సలహా వివరాలు లభించలేదు.",
            },
        ) from exc
