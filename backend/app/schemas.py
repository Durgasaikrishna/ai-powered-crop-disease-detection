"""Pydantic schemas for FastAPI request/response serialization."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class BilingualText(BaseModel):
    en: str
    te: str


class BilingualList(BaseModel):
    en: List[str]
    te: List[str]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    database_ready: bool
    model_ready: bool
    framework: str
    message: str
    message_te: str


class AdvisoryDetail(BaseModel):
    disease_key: str
    crop_name: str
    crop_name_te: str
    disease_name: str
    disease_name_te: str
    is_healthy: bool
    category: str
    category_te: str
    summary: BilingualText
    causes: Optional[BilingualList] = None
    symptoms: BilingualList
    prevention: BilingualList
    treatments: BilingualList
    organic_treatments: Optional[BilingualList] = None
    chemical_options: Optional[BilingualList] = None
    fertilizer_irrigation: Optional[BilingualList] = None
    disclaimer: BilingualText


class TopPredictionItem(BaseModel):
    disease_key: str
    crop_name: str
    disease_name: str
    is_healthy: bool
    confidence: float
    confidence_percent: float


class PredictionResponse(BaseModel):
    detection_id: Optional[int] = None
    disease_key: str
    crop_name: str
    crop_name_te: str
    disease_name: str
    disease_name_te: str
    is_healthy: bool
    status: str  # "healthy", "infected", or "uncertain"
    confidence: float
    confidence_percent: float
    is_uncertain: bool
    image_filename: str
    detected_at: Optional[str] = None
    message: Optional[str] = None
    message_te: Optional[str] = None
    top_predictions: List[TopPredictionItem]
    advisory: Optional[AdvisoryDetail] = None
    disclaimer: BilingualText


class HistoryRecord(BaseModel):
    id: int
    user_id: Optional[int] = None
    crop_name: str
    disease_name: str
    disease_key: str
    status: str
    confidence: float
    confidence_percent: float
    image_filename: str
    detected_at: str


class HistoryResponse(BaseModel):
    total: int
    records: List[HistoryRecord]


class HistoryDetailResponse(BaseModel):
    record: HistoryRecord
    advisory: Optional[AdvisoryDetail] = None


class DeleteHistoryResponse(BaseModel):
    deleted: bool
    deleted_count: int = 1
    message: str


class StatsResponse(BaseModel):
    total_scans: int
    healthy_count: int
    infected_count: int
    avg_confidence_percent: float
    supported_crops: int
    supported_classes: int
    model_ready: bool


# --- Verified Product & Recommendation Schemas ---


class ProductBase(BaseModel):
    product_name: str = Field(..., min_length=2, max_length=160)
    brand: str = Field(..., min_length=1, max_length=120)
    category: str = Field(..., min_length=2, max_length=80)
    image_url: Optional[str] = ""
    price: Optional[float] = Field(default=None, ge=0)
    original_price: Optional[float] = Field(default=None, ge=0)
    currency: str = "INR"
    pack_size: str = Field(default="", max_length=60)
    description: str = Field(..., min_length=5, max_length=1000)
    supported_crops: List[str] = Field(..., min_length=1)
    target_diseases: List[str] = Field(..., min_length=1)
    ingredients: str = Field(..., min_length=2, max_length=300)
    application_instructions: str = Field(..., min_length=5, max_length=1000)
    safety_information: str = Field(..., min_length=5, max_length=1000)
    manufacturer: str = Field(..., min_length=2, max_length=160)
    purchase_url: Optional[str] = None
    info_source: str = "Admin Verified Catalogue"
    last_price_updated: Optional[str] = None
    verification_status: str = "verified"
    treatment_type: str = "organic"
    severity_levels: List[str] = ["mild", "moderate", "severe"]
    regions: List[str] = ["All India"]
    is_featured: bool = False
    is_popular: bool = False


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    product_name: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    price: Optional[float] = Field(default=None, ge=0)
    original_price: Optional[float] = Field(default=None, ge=0)
    currency: Optional[str] = None
    pack_size: Optional[str] = None
    description: Optional[str] = None
    supported_crops: Optional[List[str]] = None
    target_diseases: Optional[List[str]] = None
    ingredients: Optional[str] = None
    application_instructions: Optional[str] = None
    safety_information: Optional[str] = None
    manufacturer: Optional[str] = None
    purchase_url: Optional[str] = None
    info_source: Optional[str] = None
    last_price_updated: Optional[str] = None
    verification_status: Optional[str] = None
    treatment_type: Optional[str] = None
    severity_levels: Optional[List[str]] = None
    regions: Optional[List[str]] = None
    is_featured: Optional[bool] = None
    is_popular: Optional[bool] = None


class ProductItem(ProductBase):
    product_id: int
    id: int
    price_formatted: str
    original_price_formatted: Optional[str] = None
    discount_percent: Optional[int] = None
    created_at: str
    updated_at: str


class ProductListResponse(BaseModel):
    total: int
    categories: List[str]
    products: List[ProductItem]


class RecommendedProductItem(ProductItem):
    why_recommended: str


class RecommendationRequest(BaseModel):
    crop_name: str
    disease: str
    confidence: Optional[float] = None
    severity: Optional[str] = None
    region: Optional[str] = None


class RecommendationResponse(BaseModel):
    crop_name: str
    disease: str
    confidence: Optional[float] = None
    severity: Optional[str] = None
    region: Optional[str] = None
    recommended_categories: List[str]
    total_matches: int
    products: List[RecommendedProductItem]
    low_confidence_warning: Optional[str] = None
    catalogue_notice: Optional[str] = None
    disclaimer: str


class GeneralAdvisoryResponse(BaseModel):
    crops: Dict[str, Any]
    general_recommendations: Dict[str, Any]
    supported_diseases: List[Dict[str, Any]]
    disclaimer: BilingualText


# --- Authentication Schemas ---


class UserPublic(BaseModel):
    id: int
    full_name: str
    email: Optional[str] = None
    country_code: Optional[str] = None
    mobile_number: Optional[str] = None
    phone_e164: Optional[str] = None
    created_at: str


class AuthSessionResponse(BaseModel):
    token: str
    expires_at: str
    user: UserPublic


class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: Optional[str] = None
    country_code: Optional[str] = "+91"
    mobile_number: Optional[str] = None
    password: str = Field(..., min_length=6, max_length=128)
    remember_me: bool = False


class EmailLoginRequest(BaseModel):
    email: str
    password: str
    remember_me: bool = False


class MobileLoginStartRequest(BaseModel):
    country_code: str = "+91"
    mobile_number: str
    password: str


class MobileOtpRequest(BaseModel):
    country_code: str = "+91"
    mobile_number: str


class MobileOtpChallengeResponse(BaseModel):
    otp_required: bool = True
    phone_e164: str
    challenge_id: str
    expires_in_seconds: int
    dev_otp_code: Optional[str] = None


class MobileOtpVerifyRequest(BaseModel):
    challenge_id: str
    otp_code: str
    remember_me: bool = False


class ForgotPasswordRequest(BaseModel):
    email: Optional[str] = None
    country_code: Optional[str] = "+91"
    mobile_number: Optional[str] = None


class ForgotPasswordResponse(BaseModel):
    message: str
    challenge_id: str
    expires_in_seconds: int
    dev_otp_code: Optional[str] = None


class ResetPasswordRequest(BaseModel):
    challenge_id: str
    otp_code: str
    new_password: str = Field(..., min_length=6, max_length=128)
