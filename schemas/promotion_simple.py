"""
Schémas simplifiés pour les promotions (compatible Pydantic v2)
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class PromotionType(str, Enum):
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    BUY_ONE_GET_ONE = "buy_one_get_one"
    COMBO = "combo"
    FLASH_SALE = "flash_sale"
    SEASONAL = "seasonal"

class PromotionStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

class PromotionBase(BaseModel):
    """Schéma de base pour les promotions"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    short_description: Optional[str] = Field(None, max_length=500)
    promotion_type: PromotionType = PromotionType.PERCENTAGE
    status: PromotionStatus = PromotionStatus.DRAFT
    
    # Plats et restaurant
    dish_id: Optional[int] = None
    restaurant_id: int
    
    # Prix et réductions
    original_price: float = Field(..., gt=0)
    discounted_price: Optional[float] = Field(None, ge=0)
    discount_percentage: Optional[float] = Field(None, ge=0, le=100)
    discount_amount: Optional[float] = Field(None, ge=0)
    
    # Prix du service de promotion
    service_price: Optional[float] = Field(0.0, ge=0)
    is_paid_service: bool = False
    
    # Prix basé sur le temps
    hourly_rate: Optional[float] = Field(0.0, ge=0)
    is_time_based_pricing: bool = False
    pricing_unit: Optional[str] = Field("hour", max_length=10)
    
    # Images
    image_url: Optional[str] = Field(None, max_length=500)
    banner_image_url: Optional[str] = Field(None, max_length=500)
    
    # Couleurs
    background_color: Optional[str] = Field("#10B981", max_length=7)
    text_color: Optional[str] = Field("#FFFFFF", max_length=7)
    accent_color: Optional[str] = Field("#FEF3C7", max_length=7)
    
    # Dates
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    # Limites
    max_uses: Optional[int] = Field(None, gt=0)
    current_uses: int = 0
    min_order_amount: Optional[float] = Field(None, ge=0)
    
    # Priorité
    priority: int = 0
    is_featured: bool = False
    is_active: bool = True

class PromotionCreate(PromotionBase):
    """Schéma pour créer une promotion"""
    pass

class PromotionUpdate(BaseModel):
    """Schéma pour mettre à jour une promotion"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    short_description: Optional[str] = Field(None, max_length=500)
    promotion_type: Optional[PromotionType] = None
    status: Optional[PromotionStatus] = None
    dish_id: Optional[int] = None
    original_price: Optional[float] = Field(None, gt=0)
    discounted_price: Optional[float] = Field(None, ge=0)
    discount_percentage: Optional[float] = Field(None, ge=0, le=100)
    discount_amount: Optional[float] = Field(None, ge=0)
    service_price: Optional[float] = Field(None, ge=0)
    is_paid_service: Optional[bool] = None
    hourly_rate: Optional[float] = Field(None, ge=0)
    is_time_based_pricing: Optional[bool] = None
    pricing_unit: Optional[str] = Field(None, max_length=10)
    image_url: Optional[str] = Field(None, max_length=500)
    banner_image_url: Optional[str] = Field(None, max_length=500)
    background_color: Optional[str] = Field(None, max_length=7)
    text_color: Optional[str] = Field(None, max_length=7)
    accent_color: Optional[str] = Field(None, max_length=7)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    max_uses: Optional[int] = Field(None, gt=0)
    min_order_amount: Optional[float] = Field(None, ge=0)
    priority: Optional[int] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None

class PromotionInDB(PromotionBase):
    """Schéma pour une promotion en base de données"""
    id: int
    created_at: datetime
    updated_at: datetime

class PromotionResponse(PromotionInDB):
    """Schéma de réponse pour les promotions"""
    is_valid: bool = True
    discount_display: str = ""
    remaining_uses: Optional[int] = None
    total_price: float = 0.0
    service_fee_display: str = "Gratuit"
    time_based_price_display: str = ""
    pricing_rate_display: str = ""
    final_price_display: str = ""

class PromotionListResponse(BaseModel):
    """Schéma de réponse pour la liste des promotions"""
    promotions: List[PromotionResponse]
    total: int
    page: int
    size: int
    pages: int

class PromotionFilter(BaseModel):
    """Filtres pour les promotions"""
    restaurant_id: Optional[int] = None
    dish_id: Optional[int] = None
    promotion_type: Optional[PromotionType] = None
    status: Optional[PromotionStatus] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None
    is_valid: Optional[bool] = None
    search: Optional[str] = None

class PromotionStats(BaseModel):
    """Statistiques des promotions"""
    total_promotions: int
    active_promotions: int
    featured_promotions: int
    total_uses: int
    total_revenue: float
    average_discount: float


