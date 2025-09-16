"""
Schémas Pydantic simplifiés pour la configuration des paramètres restaurateur
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime, time
from decimal import Decimal
from enum import Enum

# =====================================================
# ENUMS
# =====================================================

class PayoutFrequency(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"

class PayoutStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"

# =====================================================
# 1. CONFIGURATION DES PAIEMENTS (ESSENTIEL)
# =====================================================

class RestaurantPaymentConfigBase(BaseModel):
    # Méthodes de paiement acceptées
    accept_cash: bool = True
    accept_card: bool = True
    
    # Configuration Stripe
    stripe_connect_enabled: bool = False
    stripe_account_id: Optional[str] = None
    
    # Configuration des frais
    platform_commission_rate: Decimal = Field(default=Decimal("0.1500"), decimal_places=4, max_digits=5)
    
    # Seuils de paiement
    minimum_payout_amount: Decimal = Field(default=Decimal("50.00"), decimal_places=2, max_digits=10)
    
    # Fréquence des payouts
    payout_frequency: PayoutFrequency = PayoutFrequency.WEEKLY

class RestaurantPaymentConfigCreate(RestaurantPaymentConfigBase):
    restaurant_id: int

class RestaurantPaymentConfigUpdate(BaseModel):
    accept_cash: Optional[bool] = None
    accept_card: Optional[bool] = None
    stripe_connect_enabled: Optional[bool] = None
    stripe_account_id: Optional[str] = None
    platform_commission_rate: Optional[Decimal] = Field(None, decimal_places=4, max_digits=5)
    minimum_payout_amount: Optional[Decimal] = Field(None, decimal_places=2, max_digits=10)
    payout_frequency: Optional[PayoutFrequency] = None

class RestaurantPaymentConfigRead(RestaurantPaymentConfigBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# COMPTE BANCAIRE
# =====================================================

class RestaurantBankAccountBase(BaseModel):
    account_holder_name: str = Field(..., min_length=1, max_length=255)
    iban: str = Field(..., min_length=1, max_length=34)
    bank_name: str = Field(..., min_length=1, max_length=255)
    is_verified: bool = False
    is_active: bool = True

class RestaurantBankAccountCreate(RestaurantBankAccountBase):
    restaurant_id: int

class RestaurantBankAccountUpdate(BaseModel):
    account_holder_name: Optional[str] = Field(None, min_length=1, max_length=255)
    iban: Optional[str] = Field(None, min_length=1, max_length=34)
    bank_name: Optional[str] = Field(None, min_length=1, max_length=255)
    is_verified: Optional[bool] = None
    is_active: Optional[bool] = None

class RestaurantBankAccountRead(RestaurantBankAccountBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# PAYOUTS
# =====================================================

class RestaurantPayoutBase(BaseModel):
    amount: Decimal = Field(..., decimal_places=2, max_digits=10)
    currency: str = Field(default="EUR", max_length=3)
    notes: Optional[str] = None

class RestaurantPayoutCreate(RestaurantPayoutBase):
    restaurant_id: int
    bank_account_id: int

class RestaurantPayoutRead(RestaurantPayoutBase):
    id: int
    restaurant_id: int
    bank_account_id: Optional[int]
    payout_reference: str
    status: PayoutStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# 2. CONFIGURATION DE LIVRAISON (ESSENTIEL)
# =====================================================

class RestaurantDeliveryConfigBase(BaseModel):
    # Types de service
    delivery_enabled: bool = True
    pickup_enabled: bool = True
    
    # Délais
    delivery_preparation_time_minutes: int = Field(default=30, ge=5, le=180)
    delivery_time_minutes: int = Field(default=45, ge=15, le=180)
    
    # Commandes minimum
    minimum_delivery_order: Decimal = Field(default=Decimal("15.00"), decimal_places=2, max_digits=8)
    minimum_pickup_order: Decimal = Field(default=Decimal("10.00"), decimal_places=2, max_digits=8)
    
    # Frais de service
    delivery_fee_base: Decimal = Field(default=Decimal("2.50"), decimal_places=2, max_digits=8)
    delivery_radius_km: Decimal = Field(default=Decimal("5.00"), decimal_places=2, max_digits=5)
    free_delivery_threshold: Decimal = Field(default=Decimal("25.00"), decimal_places=2, max_digits=8)
    
    # Horaires de livraison
    delivery_hours_start: time = time(11, 0)
    delivery_hours_end: time = time(22, 0)

class RestaurantDeliveryConfigCreate(RestaurantDeliveryConfigBase):
    restaurant_id: int

class RestaurantDeliveryConfigUpdate(BaseModel):
    delivery_enabled: Optional[bool] = None
    pickup_enabled: Optional[bool] = None
    delivery_preparation_time_minutes: Optional[int] = Field(None, ge=5, le=180)
    delivery_time_minutes: Optional[int] = Field(None, ge=15, le=180)
    minimum_delivery_order: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    minimum_pickup_order: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    delivery_fee_base: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    delivery_radius_km: Optional[Decimal] = Field(None, decimal_places=2, max_digits=5)
    free_delivery_threshold: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    delivery_hours_start: Optional[time] = None
    delivery_hours_end: Optional[time] = None

class RestaurantDeliveryConfigRead(RestaurantDeliveryConfigBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# ZONES DE LIVRAISON
# =====================================================

class DeliveryZoneBase(BaseModel):
    zone_name: str = Field(..., min_length=1, max_length=100)
    postal_codes: List[str] = Field(..., min_items=1)
    delivery_fee: Decimal = Field(..., decimal_places=2, max_digits=8)
    minimum_order: Decimal = Field(default=Decimal("0.00"), decimal_places=2, max_digits=8)
    estimated_delivery_time_minutes: int = Field(default=45, ge=15, le=180)
    is_active: bool = True

class DeliveryZoneCreate(DeliveryZoneBase):
    restaurant_id: int

class DeliveryZoneUpdate(BaseModel):
    zone_name: Optional[str] = Field(None, min_length=1, max_length=100)
    postal_codes: Optional[List[str]] = Field(None, min_items=1)
    delivery_fee: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    minimum_order: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    estimated_delivery_time_minutes: Optional[int] = Field(None, ge=15, le=180)
    is_active: Optional[bool] = None

class DeliveryZoneRead(DeliveryZoneBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# 3. CONFIGURATION GÉNÉRALE (ESSENTIEL)
# =====================================================

class RestaurantSettingsBase(BaseModel):
    # Informations de contact
    contact_email: Optional[str] = Field(None, pattern=r'^[^@]+@[^@]+\.[^@]+$')
    contact_phone: Optional[str] = Field(None, max_length=20)
    
    # Configuration de l'interface
    timezone: str = Field(default="Europe/Paris", max_length=50)
    currency: str = Field(default="EUR", max_length=3)
    language: str = Field(default="fr", max_length=5)
    
    # Configuration des commandes
    auto_accept_orders: bool = False
    order_confirmation_required: bool = True
    
    # Configuration des notifications
    email_notifications: bool = True
    notification_email: Optional[str] = Field(None, pattern=r'^[^@]+@[^@]+\.[^@]+$')

class RestaurantSettingsCreate(RestaurantSettingsBase):
    restaurant_id: int

class RestaurantSettingsUpdate(BaseModel):
    contact_email: Optional[str] = Field(None, pattern=r'^[^@]+@[^@]+\.[^@]+$')
    contact_phone: Optional[str] = Field(None, max_length=20)
    timezone: Optional[str] = Field(None, max_length=50)
    currency: Optional[str] = Field(None, max_length=3)
    language: Optional[str] = Field(None, max_length=5)
    auto_accept_orders: Optional[bool] = None
    order_confirmation_required: Optional[bool] = None
    email_notifications: Optional[bool] = None
    notification_email: Optional[str] = Field(None, pattern=r'^[^@]+@[^@]+\.[^@]+$')

class RestaurantSettingsRead(RestaurantSettingsBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# VUES COMPLÈTES
# =====================================================

class RestaurantCompleteSettings(BaseModel):
    """Vue complète des paramètres du restaurant"""
    restaurant_id: int
    restaurant_name: str
    restaurant_active: bool
    
    # Configuration des paiements
    payment_config: Optional[RestaurantPaymentConfigRead] = None
    bank_account: Optional[RestaurantBankAccountRead] = None
    
    # Configuration de livraison
    delivery_config: Optional[RestaurantDeliveryConfigRead] = None
    delivery_zones: List[DeliveryZoneRead] = []
    
    # Paramètres généraux
    settings: Optional[RestaurantSettingsRead] = None

class RestaurantPayoutStats(BaseModel):
    """Statistiques des payouts"""
    restaurant_id: int
    restaurant_name: str
    total_payouts: int
    total_paid: Decimal
    last_payout_date: Optional[datetime]
    pending_payouts: int
    failed_payouts: int
