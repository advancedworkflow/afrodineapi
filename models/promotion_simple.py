"""
Modèle simplifié pour les promotions (compatible avec la base existante)
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum
from sqlalchemy.sql import func
from db.database import Base
from enum import Enum as PyEnum

class PromotionType(PyEnum):
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    BUY_ONE_GET_ONE = "buy_one_get_one"
    COMBO = "combo"
    FLASH_SALE = "flash_sale"
    SEASONAL = "seasonal"

class PromotionStatus(PyEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

class Promotion(Base):
    """Modèle pour les promotions"""
    __tablename__ = "promotions"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    
    # Informations de base
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    short_description = Column(String(500), nullable=True)
    promotion_type = Column(Enum(PromotionType), nullable=False, default=PromotionType.PERCENTAGE)
    status = Column(Enum(PromotionStatus), nullable=False, default=PromotionStatus.DRAFT)
    
    # Plats et restaurant
    dish_id = Column(Integer, nullable=True)
    restaurant_id = Column(Integer, nullable=False)
    
    # Prix et réductions
    original_price = Column(Float, nullable=False)
    discounted_price = Column(Float, nullable=True)
    discount_percentage = Column(Float, nullable=True)
    discount_amount = Column(Float, nullable=True)
    
    # Prix du service de promotion
    service_price = Column(Float, nullable=True, default=0.0)
    is_paid_service = Column(Boolean, default=False)
    
    # Prix basé sur le temps
    hourly_rate = Column(Float, nullable=True, default=0.0)
    is_time_based_pricing = Column(Boolean, default=False)
    pricing_unit = Column(String(10), nullable=True, default='hour')
    
    # Images
    image_url = Column(String(500), nullable=True)
    banner_image_url = Column(String(500), nullable=True)
    
    # Couleurs
    background_color = Column(String(7), nullable=True, default="#10B981")
    text_color = Column(String(7), nullable=True, default="#FFFFFF")
    accent_color = Column(String(7), nullable=True, default="#FEF3C7")
    
    # Dates
    start_date = Column(DateTime, nullable=False, default=func.now())
    end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Limites
    max_uses = Column(Integer, nullable=True)
    current_uses = Column(Integer, default=0)
    min_order_amount = Column(Float, nullable=True)
    
    # Priorité
    priority = Column(Integer, default=0)
    is_featured = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
