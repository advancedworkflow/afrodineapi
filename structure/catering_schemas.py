"""
Schémas Pydantic pour les services traiteur
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, date, time
from decimal import Decimal
from pydantic import BaseModel, Field, validator

# =============================================================================
# SCHÉMAS DE BASE
# =============================================================================

class CateringServiceBase(BaseModel):
    """Schéma de base pour un service traiteur"""
    service_name: str = Field(..., min_length=1, max_length=255, description="Nom du service")
    service_description: Optional[str] = Field(None, description="Description du service")
    service_type: str = Field(..., description="Type de service (buffet, plateau, cocktail, mariage, entreprise, evenement)")
    min_guests: int = Field(1, ge=1, description="Nombre minimum d'invités")
    max_guests: Optional[int] = Field(None, ge=1, description="Nombre maximum d'invités")
    base_price: Decimal = Field(..., ge=0, description="Prix de base")
    price_per_person: Optional[Decimal] = Field(None, ge=0, description="Prix par personne")
    currency: str = Field("EUR", max_length=3, description="Devise")
    preparation_time_hours: Optional[int] = Field(None, ge=0, description="Temps de préparation en heures")
    delivery_available: bool = Field(False, description="Service de livraison disponible")
    delivery_radius_km: Optional[Decimal] = Field(None, ge=0, description="Rayon de livraison en km")
    delivery_fee: Decimal = Field(0.00, ge=0, description="Frais de livraison")
    setup_available: bool = Field(False, description="Service de mise en place disponible")
    setup_fee: Decimal = Field(0.00, ge=0, description="Frais de mise en place")
    equipment_rental: bool = Field(False, description="Location d'équipements disponible")
    equipment_fee: Decimal = Field(0.00, ge=0, description="Frais de location d'équipements")
    staff_available: bool = Field(False, description="Personnel de service disponible")
    staff_fee_per_hour: Decimal = Field(0.00, ge=0, description="Frais par heure de personnel")
    min_notice_hours: int = Field(24, ge=0, description="Délai minimum de réservation en heures")
    cancellation_policy: Optional[str] = Field(None, description="Politique d'annulation")
    dietary_options: Optional[Dict[str, Any]] = Field(None, description="Options alimentaires")
    allergens_info: Optional[Dict[str, Any]] = Field(None, description="Informations sur les allergènes")
    service_area: Optional[List[str]] = Field(None, description="Zones de service")
    available_days: Optional[List[int]] = Field(None, description="Jours disponibles (1=Lundi, 7=Dimanche)")
    available_hours: Optional[Dict[str, Any]] = Field(None, description="Horaires disponibles par jour")
    is_active: bool = Field(True, description="Service actif")
    featured: bool = Field(False, description="Service mis en avant")

    @validator('max_guests')
    def validate_max_guests(cls, v, values):
        if v is not None and 'min_guests' in values and v < values['min_guests']:
            raise ValueError('max_guests doit être supérieur ou égal à min_guests')
        return v

class CateringPackageBase(BaseModel):
    """Schéma de base pour un package traiteur"""
    package_name: str = Field(..., min_length=1, max_length=255, description="Nom du package")
    package_description: Optional[str] = Field(None, description="Description du package")
    package_type: str = Field(..., description="Type de package (standard, premium, luxury, custom)")
    base_price: Decimal = Field(..., ge=0, description="Prix de base")
    price_per_person: Optional[Decimal] = Field(None, ge=0, description="Prix par personne")
    currency: str = Field("EUR", max_length=3, description="Devise")
    min_guests: int = Field(1, ge=1, description="Nombre minimum d'invités")
    max_guests: Optional[int] = Field(None, ge=1, description="Nombre maximum d'invités")
    includes_drinks: bool = Field(False, description="Inclut les boissons")
    includes_dessert: bool = Field(False, description="Inclut le dessert")
    includes_service: bool = Field(False, description="Inclut le service")
    includes_setup: bool = Field(False, description="Inclut la mise en place")
    includes_equipment: bool = Field(False, description="Inclut l'équipement")
    is_active: bool = Field(True, description="Package actif")
    featured: bool = Field(False, description="Package mis en avant")

class CateringPackageServiceBase(BaseModel):
    """Schéma de base pour la liaison package-service"""
    service_id: int = Field(..., description="ID du service")
    quantity: int = Field(1, ge=1, description="Quantité du service")
    included: bool = Field(True, description="Service inclus dans le package")
    additional_cost: Decimal = Field(0.00, ge=0, description="Coût supplémentaire")

class CateringBookingBase(BaseModel):
    """Schéma de base pour une réservation traiteur"""
    restaurant_id: int = Field(..., description="ID du restaurant")
    service_id: Optional[int] = Field(None, description="ID du service")
    package_id: Optional[int] = Field(None, description="ID du package")
    event_date: date = Field(..., description="Date de l'événement")
    event_time: time = Field(..., description="Heure de l'événement")
    guest_count: int = Field(..., gt=0, description="Nombre d'invités")
    total_amount: Decimal = Field(..., ge=0, description="Montant total")
    currency: str = Field("EUR", max_length=3, description="Devise")
    special_requests: Optional[str] = Field(None, description="Demandes spéciales")
    dietary_requirements: Optional[Dict[str, Any]] = Field(None, description="Exigences alimentaires")
    delivery_address: Optional[str] = Field(None, description="Adresse de livraison")
    delivery_instructions: Optional[str] = Field(None, description="Instructions de livraison")
    contact_phone: Optional[str] = Field(None, max_length=20, description="Téléphone de contact")
    contact_email: Optional[str] = Field(None, max_length=255, description="Email de contact")
    deposit_amount: Decimal = Field(0.00, ge=0, description="Montant de l'acompte")

    @validator('event_date')
    def validate_event_date(cls, v):
        if v < date.today():
            raise ValueError('La date de l\'événement ne peut pas être dans le passé')
        return v

class CateringReviewBase(BaseModel):
    """Schéma de base pour un avis traiteur"""
    service_id: Optional[int] = Field(None, description="ID du service")
    package_id: Optional[int] = Field(None, description="ID du package")
    rating: int = Field(..., ge=1, le=5, description="Note globale (1-5)")
    review_text: Optional[str] = Field(None, description="Texte de l'avis")
    food_quality_rating: Optional[int] = Field(None, ge=1, le=5, description="Note qualité alimentaire (1-5)")
    service_quality_rating: Optional[int] = Field(None, ge=1, le=5, description="Note qualité service (1-5)")
    value_for_money_rating: Optional[int] = Field(None, ge=1, le=5, description="Note rapport qualité-prix (1-5)")
    overall_experience_rating: Optional[int] = Field(None, ge=1, le=5, description="Note expérience globale (1-5)")

# =============================================================================
# SCHÉMAS DE CRÉATION
# =============================================================================

class CateringServiceCreate(CateringServiceBase):
    """Schéma pour créer un service traiteur"""
    restaurant_id: int = Field(..., description="ID du restaurant")

class CateringPackageCreate(CateringPackageBase):
    """Schéma pour créer un package traiteur"""
    restaurant_id: int = Field(..., description="ID du restaurant")

class CateringPackageServiceCreate(CateringPackageServiceBase):
    """Schéma pour créer une liaison package-service"""
    package_id: int = Field(..., description="ID du package")

class CateringBookingCreate(CateringBookingBase):
    """Schéma pour créer une réservation traiteur"""
    customer_id: int = Field(..., description="ID du client")

class CateringReviewCreate(CateringReviewBase):
    """Schéma pour créer un avis traiteur"""
    booking_id: int = Field(..., description="ID de la réservation")
    customer_id: int = Field(..., description="ID du client")
    restaurant_id: int = Field(..., description="ID du restaurant")

# =============================================================================
# SCHÉMAS DE MISE À JOUR
# =============================================================================

class CateringServiceUpdate(BaseModel):
    """Schéma pour mettre à jour un service traiteur"""
    service_name: Optional[str] = Field(None, min_length=1, max_length=255)
    service_description: Optional[str] = None
    service_type: Optional[str] = None
    min_guests: Optional[int] = Field(None, ge=1)
    max_guests: Optional[int] = Field(None, ge=1)
    base_price: Optional[Decimal] = Field(None, ge=0)
    price_per_person: Optional[Decimal] = Field(None, ge=0)
    currency: Optional[str] = Field(None, max_length=3)
    preparation_time_hours: Optional[int] = Field(None, ge=0)
    delivery_available: Optional[bool] = None
    delivery_radius_km: Optional[Decimal] = Field(None, ge=0)
    delivery_fee: Optional[Decimal] = Field(None, ge=0)
    setup_available: Optional[bool] = None
    setup_fee: Optional[Decimal] = Field(None, ge=0)
    equipment_rental: Optional[bool] = None
    equipment_fee: Optional[Decimal] = Field(None, ge=0)
    staff_available: Optional[bool] = None
    staff_fee_per_hour: Optional[Decimal] = Field(None, ge=0)
    min_notice_hours: Optional[int] = Field(None, ge=0)
    cancellation_policy: Optional[str] = None
    dietary_options: Optional[Dict[str, Any]] = None
    allergens_info: Optional[Dict[str, Any]] = None
    service_area: Optional[List[str]] = None
    available_days: Optional[List[int]] = None
    available_hours: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    featured: Optional[bool] = None

class CateringPackageUpdate(BaseModel):
    """Schéma pour mettre à jour un package traiteur"""
    package_name: Optional[str] = Field(None, min_length=1, max_length=255)
    package_description: Optional[str] = None
    package_type: Optional[str] = None
    base_price: Optional[Decimal] = Field(None, ge=0)
    price_per_person: Optional[Decimal] = Field(None, ge=0)
    currency: Optional[str] = Field(None, max_length=3)
    min_guests: Optional[int] = Field(None, ge=1)
    max_guests: Optional[int] = Field(None, ge=1)
    includes_drinks: Optional[bool] = None
    includes_dessert: Optional[bool] = None
    includes_service: Optional[bool] = None
    includes_setup: Optional[bool] = None
    includes_equipment: Optional[bool] = None
    is_active: Optional[bool] = None
    featured: Optional[bool] = None

class CateringBookingUpdate(BaseModel):
    """Schéma pour mettre à jour une réservation traiteur"""
    event_date: Optional[date] = None
    event_time: Optional[time] = None
    guest_count: Optional[int] = Field(None, gt=0)
    total_amount: Optional[Decimal] = Field(None, ge=0)
    currency: Optional[str] = Field(None, max_length=3)
    status: Optional[str] = None
    special_requests: Optional[str] = None
    dietary_requirements: Optional[Dict[str, Any]] = None
    delivery_address: Optional[str] = None
    delivery_instructions: Optional[str] = None
    contact_phone: Optional[str] = Field(None, max_length=20)
    contact_email: Optional[str] = Field(None, max_length=255)
    payment_status: Optional[str] = None
    deposit_amount: Optional[Decimal] = Field(None, ge=0)
    deposit_paid: Optional[bool] = None

# =============================================================================
# SCHÉMAS DE LECTURE
# =============================================================================

class CateringServiceRead(CateringServiceBase):
    """Schéma pour lire un service traiteur"""
    id: int
    restaurant_id: int
    rating: Decimal
    review_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class CateringPackageRead(CateringPackageBase):
    """Schéma pour lire un package traiteur"""
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class CateringPackageServiceRead(CateringPackageServiceBase):
    """Schéma pour lire une liaison package-service"""
    id: int
    package_id: int
    
    class Config:
        from_attributes = True

class CateringBookingRead(CateringBookingBase):
    """Schéma pour lire une réservation traiteur"""
    id: int
    customer_id: int
    status: str
    payment_status: str
    deposit_paid: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class CateringReviewRead(CateringReviewBase):
    """Schéma pour lire un avis traiteur"""
    id: int
    booking_id: int
    customer_id: int
    restaurant_id: int
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# =============================================================================
# SCHÉMAS COMPLETS AVEC RELATIONS
# =============================================================================

class CateringServiceWithDetails(CateringServiceRead):
    """Service traiteur avec détails complets"""
    restaurant: Optional[Dict[str, Any]] = None
    package_services: List[CateringPackageServiceRead] = []
    reviews: List[CateringReviewRead] = []

class CateringPackageWithDetails(CateringPackageRead):
    """Package traiteur avec détails complets"""
    restaurant: Optional[Dict[str, Any]] = None
    package_services: List[CateringPackageServiceRead] = []

class CateringBookingWithDetails(CateringBookingRead):
    """Réservation traiteur avec détails complets"""
    customer: Optional[Dict[str, Any]] = None
    restaurant: Optional[Dict[str, Any]] = None
    service: Optional[CateringServiceRead] = None
    package: Optional[CateringPackageRead] = None
    review: Optional[CateringReviewRead] = None

# =============================================================================
# SCHÉMAS DE RECHERCHE ET FILTRAGE
# =============================================================================

class CateringServiceSearch(BaseModel):
    """Schéma pour la recherche de services traiteur"""
    service_type: Optional[str] = None
    min_guests: Optional[int] = Field(None, ge=1)
    max_guests: Optional[int] = Field(None, ge=1)
    min_price: Optional[Decimal] = Field(None, ge=0)
    max_price: Optional[Decimal] = Field(None, ge=0)
    delivery_available: Optional[bool] = None
    setup_available: Optional[bool] = None
    equipment_rental: Optional[bool] = None
    staff_available: Optional[bool] = None
    dietary_options: Optional[List[str]] = None
    service_area: Optional[str] = None
    available_date: Optional[date] = None
    available_time: Optional[time] = None
    featured_only: bool = False
    min_rating: Optional[Decimal] = Field(None, ge=0, le=5)

class CateringServiceResponse(BaseModel):
    """Réponse de recherche de services traiteur"""
    services: List[CateringServiceWithDetails]
    total: int
    page: int
    size: int
    total_pages: int

# =============================================================================
# SCHÉMAS DE CALCUL DE PRIX
# =============================================================================

class CateringPriceCalculation(BaseModel):
    """Schéma pour le calcul de prix d'un service traiteur"""
    service_id: int
    guest_count: int
    event_date: date
    delivery_required: bool = False
    setup_required: bool = False
    equipment_required: bool = False
    staff_hours: Optional[int] = Field(None, ge=0)
    special_requests: Optional[str] = None

class CateringPriceBreakdown(BaseModel):
    """Détail du calcul de prix"""
    base_price: Decimal
    price_per_person: Decimal
    subtotal: Decimal
    delivery_fee: Decimal
    setup_fee: Decimal
    equipment_fee: Decimal
    staff_fee: Decimal
    total_amount: Decimal
    currency: str
    breakdown_details: Dict[str, Any]
