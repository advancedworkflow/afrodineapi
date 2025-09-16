"""
Schémas Pydantic pour la configuration des paramètres restaurateur
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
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

class AccountType(str, Enum):
    PERSONAL = "personal"
    BUSINESS = "business"

class VerificationStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    FAILED = "failed"

class PayoutStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class NotificationChannel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    WEBHOOK = "webhook"

class NotificationStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"

# =====================================================
# 1. CONFIGURATION DES PAIEMENTS ET PAYOUTS
# =====================================================

class RestaurantPaymentConfigBase(BaseModel):
    # Méthodes de paiement acceptées
    accept_cash: bool = True
    accept_card: bool = True
    accept_mobile_payment: bool = False
    accept_crypto: bool = False
    
    # Configuration Stripe
    stripe_connect_enabled: bool = False
    stripe_account_id: Optional[str] = None
    stripe_charges_enabled: bool = False
    stripe_payouts_enabled: bool = False
    
    # Configuration des frais
    platform_commission_rate: Decimal = Field(default=Decimal("0.1500"), decimal_places=4, max_digits=5)
    payment_processing_fee: Decimal = Field(default=Decimal("0.0290"), decimal_places=4, max_digits=5)
    fixed_fee_per_transaction: Decimal = Field(default=Decimal("0.30"), decimal_places=2, max_digits=8)
    
    # Seuils de paiement
    minimum_payout_amount: Decimal = Field(default=Decimal("50.00"), decimal_places=2, max_digits=10)
    maximum_payout_amount: Decimal = Field(default=Decimal("10000.00"), decimal_places=2, max_digits=10)
    
    # Fréquence des payouts
    payout_frequency: PayoutFrequency = PayoutFrequency.WEEKLY
    payout_day_of_week: int = Field(default=1, ge=1, le=7)  # 1=Monday, 7=Sunday
    payout_day_of_month: int = Field(default=1, ge=1, le=31)
    
    # Configuration des retenues
    hold_period_days: int = Field(default=7, ge=0, le=30)
    reserve_percentage: Decimal = Field(default=Decimal("0.0500"), decimal_places=4, max_digits=5)

class RestaurantPaymentConfigCreate(RestaurantPaymentConfigBase):
    restaurant_id: int

class RestaurantPaymentConfigUpdate(BaseModel):
    accept_cash: Optional[bool] = None
    accept_card: Optional[bool] = None
    accept_mobile_payment: Optional[bool] = None
    accept_crypto: Optional[bool] = None
    stripe_connect_enabled: Optional[bool] = None
    platform_commission_rate: Optional[Decimal] = None
    minimum_payout_amount: Optional[Decimal] = None
    maximum_payout_amount: Optional[Decimal] = None
    payout_frequency: Optional[PayoutFrequency] = None
    payout_day_of_week: Optional[int] = Field(None, ge=1, le=7)
    payout_day_of_month: Optional[int] = Field(None, ge=1, le=31)

class RestaurantPaymentConfigRead(RestaurantPaymentConfigBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# COMPTES BANCAIRES
# =====================================================

class RestaurantBankAccountBase(BaseModel):
    account_holder_name: str = Field(..., min_length=1, max_length=255)
    account_number: str = Field(..., min_length=1, max_length=50)
    bank_name: str = Field(..., min_length=1, max_length=255)
    bank_code: Optional[str] = Field(None, max_length=20)
    branch_code: Optional[str] = Field(None, max_length=20)
    
    # Codes internationaux
    iban: Optional[str] = Field(None, max_length=34)
    swift_bic: Optional[str] = Field(None, max_length=11)
    routing_number: Optional[str] = Field(None, max_length=20)
    
    # Informations du titulaire
    account_type: AccountType = AccountType.BUSINESS
    country_code: str = Field(default="FRA", max_length=3)
    currency: str = Field(default="EUR", max_length=3)
    
    # Métadonnées
    notes: Optional[str] = None
    is_active: bool = True

class RestaurantBankAccountCreate(RestaurantBankAccountBase):
    restaurant_id: int

class RestaurantBankAccountUpdate(BaseModel):
    account_holder_name: Optional[str] = Field(None, min_length=1, max_length=255)
    bank_name: Optional[str] = Field(None, min_length=1, max_length=255)
    iban: Optional[str] = Field(None, max_length=34)
    swift_bic: Optional[str] = Field(None, max_length=11)
    is_primary: Optional[bool] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None

class RestaurantBankAccountRead(RestaurantBankAccountBase):
    id: int
    restaurant_id: int
    is_verified: bool
    is_primary: bool
    verification_status: VerificationStatus
    verification_date: Optional[datetime]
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
    processing_date: Optional[datetime]
    completed_date: Optional[datetime]
    stripe_payout_id: Optional[str]
    stripe_transfer_id: Optional[str]
    platform_fee: Decimal
    processing_fee: Decimal
    net_amount: Decimal
    failure_reason: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# 2. SYSTÈME DE NOTIFICATIONS
# =====================================================

class RestaurantNotificationConfigBase(BaseModel):
    # Types de notifications
    email_notifications: bool = True
    sms_notifications: bool = False
    push_notifications: bool = True
    webhook_notifications: bool = False
    
    # Adresses de notification
    notification_email: Optional[str] = Field(None, regex=r'^[^@]+@[^@]+\.[^@]+$')
    notification_phone: Optional[str] = Field(None, max_length=20)
    webhook_url: Optional[str] = Field(None, max_length=500)
    
    # Préférences par type d'événement
    new_order_notifications: bool = True
    order_status_notifications: bool = True
    payment_notifications: bool = True
    payout_notifications: bool = True
    review_notifications: bool = True
    system_notifications: bool = True
    
    # Horaires de réception
    quiet_hours_start: time = time(22, 0)
    quiet_hours_end: time = time(8, 0)
    quiet_hours_enabled: bool = True
    weekend_notifications: bool = True
    
    # Langues
    notification_language: str = Field(default="fr", max_length=5)

class RestaurantNotificationConfigCreate(RestaurantNotificationConfigBase):
    restaurant_id: int

class RestaurantNotificationConfigUpdate(BaseModel):
    email_notifications: Optional[bool] = None
    sms_notifications: Optional[bool] = None
    push_notifications: Optional[bool] = None
    webhook_notifications: Optional[bool] = None
    notification_email: Optional[str] = Field(None, regex=r'^[^@]+@[^@]+\.[^@]+$')
    notification_phone: Optional[str] = Field(None, max_length=20)
    webhook_url: Optional[str] = Field(None, max_length=500)
    new_order_notifications: Optional[bool] = None
    order_status_notifications: Optional[bool] = None
    payment_notifications: Optional[bool] = None
    payout_notifications: Optional[bool] = None
    review_notifications: Optional[bool] = None
    system_notifications: Optional[bool] = None
    quiet_hours_start: Optional[time] = None
    quiet_hours_end: Optional[time] = None
    quiet_hours_enabled: Optional[bool] = None
    weekend_notifications: Optional[bool] = None
    notification_language: Optional[str] = Field(None, max_length=5)

class RestaurantNotificationConfigRead(RestaurantNotificationConfigBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# TEMPLATES DE NOTIFICATIONS
# =====================================================

class NotificationTemplateBase(BaseModel):
    template_type: str = Field(..., min_length=1, max_length=50)
    notification_channel: NotificationChannel
    subject: Optional[str] = Field(None, max_length=255)
    content: str = Field(..., min_length=1)
    variables: Optional[Dict[str, Any]] = None
    is_active: bool = True
    is_default: bool = False

class NotificationTemplateCreate(NotificationTemplateBase):
    restaurant_id: Optional[int] = None

class NotificationTemplateUpdate(BaseModel):
    template_type: Optional[str] = Field(None, min_length=1, max_length=50)
    notification_channel: Optional[NotificationChannel] = None
    subject: Optional[str] = Field(None, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    variables: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None

class NotificationTemplateRead(NotificationTemplateBase):
    id: int
    restaurant_id: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# LOGS DE NOTIFICATIONS
# =====================================================

class NotificationLogRead(BaseModel):
    id: int
    restaurant_id: int
    template_id: Optional[int]
    recipient_email: Optional[str]
    recipient_phone: Optional[str]
    subject: Optional[str]
    content: Optional[str]
    status: NotificationStatus
    sent_at: Optional[datetime]
    delivered_at: Optional[datetime]
    failure_reason: Optional[str]
    channel: NotificationChannel
    external_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# 3. CONFIGURATION DE SÉCURITÉ
# =====================================================

class RestaurantSecurityConfigBase(BaseModel):
    # Authentification
    two_factor_enabled: bool = False
    password_min_length: int = Field(default=8, ge=6, le=32)
    password_require_special_chars: bool = True
    password_expiry_days: int = Field(default=90, ge=30, le=365)
    max_login_attempts: int = Field(default=5, ge=3, le=10)
    lockout_duration_minutes: int = Field(default=30, ge=5, le=1440)
    
    # Sessions
    session_timeout_minutes: int = Field(default=480, ge=30, le=1440)  # 8 heures
    concurrent_sessions_limit: int = Field(default=3, ge=1, le=10)
    
    # Restrictions IP
    ip_whitelist_enabled: bool = False
    allowed_ip_ranges: Optional[List[str]] = None
    
    # Logs et monitoring
    log_all_activities: bool = True
    log_retention_days: int = Field(default=365, ge=30, le=2555)  # 7 ans max
    alert_on_suspicious_activity: bool = True
    
    # Permissions
    require_manager_approval_for_payouts: bool = False
    require_manager_approval_for_menu_changes: bool = False

class RestaurantSecurityConfigCreate(RestaurantSecurityConfigBase):
    restaurant_id: int

class RestaurantSecurityConfigUpdate(BaseModel):
    two_factor_enabled: Optional[bool] = None
    password_min_length: Optional[int] = Field(None, ge=6, le=32)
    password_require_special_chars: Optional[bool] = None
    password_expiry_days: Optional[int] = Field(None, ge=30, le=365)
    max_login_attempts: Optional[int] = Field(None, ge=3, le=10)
    lockout_duration_minutes: Optional[int] = Field(None, ge=5, le=1440)
    session_timeout_minutes: Optional[int] = Field(None, ge=30, le=1440)
    concurrent_sessions_limit: Optional[int] = Field(None, ge=1, le=10)
    ip_whitelist_enabled: Optional[bool] = None
    allowed_ip_ranges: Optional[List[str]] = None
    log_all_activities: Optional[bool] = None
    log_retention_days: Optional[int] = Field(None, ge=30, le=2555)
    alert_on_suspicious_activity: Optional[bool] = None
    require_manager_approval_for_payouts: Optional[bool] = None
    require_manager_approval_for_menu_changes: Optional[bool] = None

class RestaurantSecurityConfigRead(RestaurantSecurityConfigBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# LOGS D'ACTIVITÉ
# =====================================================

class EmployeeActivityLogRead(BaseModel):
    id: int
    restaurant_id: int
    employee_id: Optional[int]
    user_id: Optional[int]
    action_type: str
    action_description: Optional[str]
    resource_type: Optional[str]
    resource_id: Optional[int]
    ip_address: Optional[str]
    user_agent: Optional[str]
    session_id: Optional[str]
    success: bool
    error_message: Optional[str]
    metadata: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# 4. CONFIGURATION DE LIVRAISON
# =====================================================

class RestaurantDeliveryConfigBase(BaseModel):
    # Types de service
    delivery_enabled: bool = True
    pickup_enabled: bool = True
    dine_in_enabled: bool = False
    
    # Délais
    delivery_preparation_time_minutes: int = Field(default=30, ge=5, le=180)
    pickup_preparation_time_minutes: int = Field(default=15, ge=5, le=120)
    delivery_time_minutes: int = Field(default=45, ge=15, le=180)
    
    # Commandes minimum
    minimum_delivery_order: Decimal = Field(default=Decimal("15.00"), decimal_places=2, max_digits=8)
    minimum_pickup_order: Decimal = Field(default=Decimal("10.00"), decimal_places=2, max_digits=8)
    
    # Frais de service
    delivery_fee_base: Decimal = Field(default=Decimal("2.50"), decimal_places=2, max_digits=8)
    delivery_fee_per_km: Decimal = Field(default=Decimal("0.50"), decimal_places=2, max_digits=8)
    service_fee_percentage: Decimal = Field(default=Decimal("0.0000"), decimal_places=4, max_digits=5)
    
    # Configuration des zones
    delivery_radius_km: Decimal = Field(default=Decimal("5.00"), decimal_places=2, max_digits=5)
    free_delivery_threshold: Decimal = Field(default=Decimal("25.00"), decimal_places=2, max_digits=8)
    
    # Horaires de livraison
    delivery_hours_start: time = time(11, 0)
    delivery_hours_end: time = time(22, 0)
    delivery_available_weekends: bool = True
    
    # Configuration des paiements
    cash_on_delivery_enabled: bool = True
    card_on_delivery_enabled: bool = True

class RestaurantDeliveryConfigCreate(RestaurantDeliveryConfigBase):
    restaurant_id: int

class RestaurantDeliveryConfigUpdate(BaseModel):
    delivery_enabled: Optional[bool] = None
    pickup_enabled: Optional[bool] = None
    dine_in_enabled: Optional[bool] = None
    delivery_preparation_time_minutes: Optional[int] = Field(None, ge=5, le=180)
    pickup_preparation_time_minutes: Optional[int] = Field(None, ge=5, le=120)
    delivery_time_minutes: Optional[int] = Field(None, ge=15, le=180)
    minimum_delivery_order: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    minimum_pickup_order: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    delivery_fee_base: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    delivery_fee_per_km: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    service_fee_percentage: Optional[Decimal] = Field(None, decimal_places=4, max_digits=5)
    delivery_radius_km: Optional[Decimal] = Field(None, decimal_places=2, max_digits=5)
    free_delivery_threshold: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    delivery_hours_start: Optional[time] = None
    delivery_hours_end: Optional[time] = None
    delivery_available_weekends: Optional[bool] = None
    cash_on_delivery_enabled: Optional[bool] = None
    card_on_delivery_enabled: Optional[bool] = None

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
    zone_description: Optional[str] = None
    center_latitude: Optional[Decimal] = Field(None, decimal_places=8, max_digits=10)
    center_longitude: Optional[Decimal] = Field(None, decimal_places=8, max_digits=11)
    radius_km: Optional[Decimal] = Field(None, decimal_places=2, max_digits=5)
    delivery_fee: Decimal = Field(..., decimal_places=2, max_digits=8)
    minimum_order: Decimal = Field(default=Decimal("0.00"), decimal_places=2, max_digits=8)
    free_delivery_threshold: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    estimated_delivery_time_minutes: int = Field(default=45, ge=15, le=180)
    preparation_time_minutes: int = Field(default=30, ge=5, le=120)
    is_active: bool = True
    priority: int = Field(default=0, ge=0)

class DeliveryZoneCreate(DeliveryZoneBase):
    restaurant_id: int

class DeliveryZoneUpdate(BaseModel):
    zone_name: Optional[str] = Field(None, min_length=1, max_length=100)
    zone_description: Optional[str] = None
    center_latitude: Optional[Decimal] = Field(None, decimal_places=8, max_digits=10)
    center_longitude: Optional[Decimal] = Field(None, decimal_places=8, max_digits=11)
    radius_km: Optional[Decimal] = Field(None, decimal_places=2, max_digits=5)
    delivery_fee: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    minimum_order: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    free_delivery_threshold: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    estimated_delivery_time_minutes: Optional[int] = Field(None, ge=15, le=180)
    preparation_time_minutes: Optional[int] = Field(None, ge=5, le=120)
    is_active: Optional[bool] = None
    priority: Optional[int] = Field(None, ge=0)

class DeliveryZoneRead(DeliveryZoneBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# CODES POSTAUX
# =====================================================

class DeliveryPostalCodeBase(BaseModel):
    postal_code: str = Field(..., min_length=1, max_length=10)
    city: Optional[str] = Field(None, max_length=100)
    department: Optional[str] = Field(None, max_length=10)
    region: Optional[str] = Field(None, max_length=100)
    delivery_fee_override: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    minimum_order_override: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    is_active: bool = True

class DeliveryPostalCodeCreate(DeliveryPostalCodeBase):
    zone_id: int

class DeliveryPostalCodeUpdate(BaseModel):
    city: Optional[str] = Field(None, max_length=100)
    department: Optional[str] = Field(None, max_length=10)
    region: Optional[str] = Field(None, max_length=100)
    delivery_fee_override: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    minimum_order_override: Optional[Decimal] = Field(None, decimal_places=2, max_digits=8)
    is_active: Optional[bool] = None

class DeliveryPostalCodeRead(DeliveryPostalCodeBase):
    id: int
    zone_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# HORAIRES DE LIVRAISON
# =====================================================

class DeliveryScheduleBase(BaseModel):
    day_of_week: int = Field(..., ge=1, le=7)  # 1=Monday, 7=Sunday
    is_open: bool = True
    open_time: Optional[time] = None
    close_time: Optional[time] = None
    break_start_time: Optional[time] = None
    break_end_time: Optional[time] = None
    delivery_available: bool = True
    pickup_available: bool = True
    delivery_cutoff_time: Optional[time] = None
    pickup_cutoff_time: Optional[time] = None

class DeliveryScheduleCreate(DeliveryScheduleBase):
    restaurant_id: int

class DeliveryScheduleUpdate(BaseModel):
    is_open: Optional[bool] = None
    open_time: Optional[time] = None
    close_time: Optional[time] = None
    break_start_time: Optional[time] = None
    break_end_time: Optional[time] = None
    delivery_available: Optional[bool] = None
    pickup_available: Optional[bool] = None
    delivery_cutoff_time: Optional[time] = None
    pickup_cutoff_time: Optional[time] = None

class DeliveryScheduleRead(DeliveryScheduleBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# =====================================================
# 5. CONFIGURATION GÉNÉRALE
# =====================================================

class RestaurantSettingsBase(BaseModel):
    # Informations de contact
    contact_email: Optional[str] = Field(None, regex=r'^[^@]+@[^@]+\.[^@]+$')
    contact_phone: Optional[str] = Field(None, max_length=20)
    emergency_contact: Optional[str] = Field(None, max_length=20)
    
    # Configuration de l'interface
    timezone: str = Field(default="Europe/Paris", max_length=50)
    currency: str = Field(default="EUR", max_length=3)
    language: str = Field(default="fr", max_length=5)
    
    # Configuration des commandes
    auto_accept_orders: bool = False
    order_confirmation_required: bool = True
    allow_modifications_after_order: bool = False
    
    # Configuration des avis
    auto_publish_reviews: bool = True
    require_purchase_for_review: bool = True
    
    # Configuration des promotions
    allow_promotions: bool = True
    max_concurrent_promotions: int = Field(default=3, ge=1, le=10)
    
    # Configuration des employés
    allow_employee_orders: bool = False
    employee_discount_percentage: Decimal = Field(default=Decimal("0.0000"), decimal_places=4, max_digits=5)

class RestaurantSettingsCreate(RestaurantSettingsBase):
    restaurant_id: int

class RestaurantSettingsUpdate(BaseModel):
    contact_email: Optional[str] = Field(None, regex=r'^[^@]+@[^@]+\.[^@]+$')
    contact_phone: Optional[str] = Field(None, max_length=20)
    emergency_contact: Optional[str] = Field(None, max_length=20)
    timezone: Optional[str] = Field(None, max_length=50)
    currency: Optional[str] = Field(None, max_length=3)
    language: Optional[str] = Field(None, max_length=5)
    auto_accept_orders: Optional[bool] = None
    order_confirmation_required: Optional[bool] = None
    allow_modifications_after_order: Optional[bool] = None
    auto_publish_reviews: Optional[bool] = None
    require_purchase_for_review: Optional[bool] = None
    allow_promotions: Optional[bool] = None
    max_concurrent_promotions: Optional[int] = Field(None, ge=1, le=10)
    allow_employee_orders: Optional[bool] = None
    employee_discount_percentage: Optional[Decimal] = Field(None, decimal_places=4, max_digits=5)

class RestaurantSettingsRead(RestaurantSettingsBase):
    id: int
    restaurant_id: int
    settings_version: int
    last_updated_by: Optional[int]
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
    bank_accounts: List[RestaurantBankAccountRead] = []
    
    # Configuration des notifications
    notification_config: Optional[RestaurantNotificationConfigRead] = None
    
    # Configuration de sécurité
    security_config: Optional[RestaurantSecurityConfigRead] = None
    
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
    total_fees: Decimal
    total_net: Decimal
    last_payout_date: Optional[datetime]
    pending_payouts: int
    failed_payouts: int
