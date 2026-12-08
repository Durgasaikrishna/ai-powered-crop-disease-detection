"""Verified agricultural product catalogue, search, photo upload, & recommendation endpoints."""

from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile

from ..dependencies import get_current_user
from ..schemas import (
    ProductCreate,
    ProductItem,
    ProductListResponse,
    ProductUpdate,
    RecommendationRequest,
    RecommendationResponse,
)
from ..services.image_validator import ImageValidationError, validate_and_load_image
from ..services.product_service import (
    PRODUCT_CATEGORIES,
    create_product,
    delete_product,
    get_product_by_id,
    list_products,
    recommend_products,
    update_product,
)

router = APIRouter(tags=["Products & Recommendations"])


@router.get("/products", response_model=ProductListResponse)
def get_products_catalogue(
    request: Request,
    category: str | None = Query(default=None),
    crop: str | None = Query(default=None),
    disease: str | None = Query(default=None),
    search: str | None = Query(default=None),
    sort: str | None = Query(default=None),
    section: str | None = Query(default=None),
    _current_user: dict = Depends(get_current_user),
) -> ProductListResponse:
    """List verified agricultural products with filtering, section tabs, and price sorting."""
    settings = request.app.state.settings
    items = list_products(
        settings.db_path,
        category=category,
        crop=crop,
        disease=disease,
        search=search,
        sort=sort,
        section=section,
    )
    return ProductListResponse(
        total=len(items),
        categories=list(PRODUCT_CATEGORIES),
        products=[ProductItem(**p) for p in items],
    )


@router.get("/products/search", response_model=ProductListResponse)
def search_products_catalogue(
    request: Request,
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    crop: str | None = Query(default=None),
    disease: str | None = Query(default=None),
    sort: str | None = Query(default=None),
    _current_user: dict = Depends(get_current_user),
) -> ProductListResponse:
    """Search verified products by keyword, crop, disease, category, and INR price sort."""
    settings = request.app.state.settings
    items = list_products(
        settings.db_path,
        category=category,
        crop=crop,
        disease=disease,
        search=q,
        sort=sort,
    )
    return ProductListResponse(
        total=len(items),
        categories=list(PRODUCT_CATEGORIES),
        products=[ProductItem(**p) for p in items],
    )


@router.get("/products/{product_id}", response_model=ProductItem)
def get_single_product(
    product_id: int,
    request: Request,
    _current_user: dict = Depends(get_current_user),
) -> ProductItem:
    """Return full price, label, and safety details for a single product."""
    settings = request.app.state.settings
    item = get_product_by_id(settings.db_path, product_id)
    if item is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "PRODUCT_NOT_FOUND", "message": "Product not found."},
        )
    return ProductItem(**item)


@router.post("/products", response_model=ProductItem, status_code=201)
def add_verified_product(
    payload: ProductCreate,
    request: Request,
    _current_user: dict = Depends(get_current_user),
) -> ProductItem:
    """Add a verified product to the SQLite agricultural catalogue."""
    settings = request.app.state.settings
    created = create_product(settings.db_path, payload.model_dump())
    return ProductItem(**created)


@router.put("/products/{product_id}", response_model=ProductItem)
def edit_product(
    product_id: int,
    payload: ProductUpdate,
    request: Request,
    _current_user: dict = Depends(get_current_user),
) -> ProductItem:
    """Update an existing product in the agricultural catalogue."""
    settings = request.app.state.settings
    updated = update_product(
        settings.db_path, product_id, payload.model_dump(exclude_unset=True)
    )
    if updated is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "PRODUCT_NOT_FOUND", "message": "Product not found."},
        )
    return ProductItem(**updated)


@router.post("/products/{product_id}/image", response_model=ProductItem)
async def upload_product_photo(
    product_id: int,
    request: Request,
    file: UploadFile = File(...),
    _current_user: dict = Depends(get_current_user),
) -> ProductItem:
    """Upload a genuine packaging photograph for a verified product."""
    settings = request.app.state.settings
    existing = get_product_by_id(settings.db_path, product_id)
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "PRODUCT_NOT_FOUND", "message": "Product not found."},
        )

    try:
        _, raw_bytes, safe_ext = await validate_and_load_image(
            file, max_bytes=settings.max_image_bytes
        )
    except ImageValidationError as exc:
        raise HTTPException(
            status_code=400,
            detail={"code": exc.code, "message": exc.message},
        ) from exc

    products_upload_dir = settings.upload_dir / "products"
    products_upload_dir.mkdir(parents=True, exist_ok=True)
    filename = f"prod_{product_id}_{uuid.uuid4().hex[:8]}{safe_ext}"
    (products_upload_dir / filename).write_bytes(raw_bytes)

    updated = update_product(
        settings.db_path, product_id, {"image_url": f"/uploads/products/{filename}"}
    )
    assert updated is not None
    return ProductItem(**updated)


@router.delete("/products/{product_id}")
def remove_product(
    product_id: int,
    request: Request,
    _current_user: dict = Depends(get_current_user),
) -> dict:
    """Remove a product from the agricultural catalogue."""
    settings = request.app.state.settings
    if not delete_product(settings.db_path, product_id):
        raise HTTPException(
            status_code=404,
            detail={"code": "PRODUCT_NOT_FOUND", "message": "Product not found."},
        )
    return {"deleted": True, "id": product_id}


@router.get("/recommendations/{disease}", response_model=RecommendationResponse)
def get_disease_recommendations(
    disease: str,
    request: Request,
    crop: str | None = Query(default=None),
    confidence: float | None = Query(default=None),
    severity: str | None = Query(default=None),
    region: str | None = Query(default=None),
    _current_user: dict = Depends(get_current_user),
) -> RecommendationResponse:
    """Recommend compatible products for a detected disease via GET."""
    settings = request.app.state.settings
    result = recommend_products(
        settings.db_path,
        disease=disease,
        crop_name=crop,
        confidence=confidence,
        severity=severity,
        region=region,
    )
    return RecommendationResponse(**result)


@router.post("/recommendations", response_model=RecommendationResponse)
def post_disease_recommendations(
    payload: RecommendationRequest,
    request: Request,
    _current_user: dict = Depends(get_current_user),
) -> RecommendationResponse:
    """Recommend compatible products based on crop, disease, confidence, severity, and region."""
    settings = request.app.state.settings
    result = recommend_products(
        settings.db_path,
        disease=payload.disease,
        crop_name=payload.crop_name,
        confidence=payload.confidence,
        severity=payload.severity,
        region=payload.region,
    )
    return RecommendationResponse(**result)
