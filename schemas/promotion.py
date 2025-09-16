from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

from .base import BaseSchema

class PromotionType(str, Enum):
    """Types de promotions disponibles"""
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    BUY_ONE_GET_ONE = "buy_one_get_one"
    COMBO = "combo"
    FLASH_SALE = "flash_sale"
    SEASONAL = "seasonal"

class PromotionStatus(str, Enum):
    """Statuts des promotions"""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

# Schémas de base
class PromotionBase(BaseSchema):
    """Schéma de base pour les promotions"""
    title: str = Field(..., min_length=1, max_length=255, description="Titre de la promotion")
    description: Optional[str] = Field(None, description="Description détaillée de la promotion")
    short_description: Optional[str] = Field(None, max_length=500, description="Description courte")
    promotion_type: PromotionType = Field(..., description="Type de promotion")
    status: PromotionStatus = Field(PromotionStatus.DRAFT, description="Statut de la promotion")
    
    # Plats et restaurant
    dish_id: Optional[int] = Field(None, description="ID du plat concerné")
    restaurant_id: int = Field(..., description="ID du restaurant")
    
    # Prix et réductions
    original_price: float = Field(..., gt=0, description="Prix original du plat")
    discounted_price: Optional[float] = Field(None, ge=0, description="Prix après réduction")
    discount_percentage: Optional[float] = Field(None, ge=0, le=100, description="Pourcentage de réduction")
    discount_amount: Optional[float] = Field(None, ge=0, description="Montant de réduction fixe")
    
    # Prix du service de promotion
    service_price: Optional[float] = Field(0.0, ge=0, description="Prix du service de promotion")
    is_paid_service: bool = Field(False, description="Indique si c'est un service payant")
    
    # Prix basé sur le temps
    hourly_rate: Optional[float] = Field(0.0, ge=0, description="Prix par heure (ex: 12.0 pour 12$/h)")
    is_time_based_pricing: bool = Field(False, description="Indique si le prix est basé sur le temps")
    pricing_unit: Optional[str] = Field("hour", description="Unité de temps: 'hour', 'day', 'week'")
    
    # Images
    image_url: Optional[str] = Field(None, description="URL de l'image principale")
    banner_image_url: Optional[str] = Field(None, description="URL de l'image bannière")
    
    # Couleurs
    background_color: Optional[str] = Field("#10B981", pattern=r'^#[0-9A-Fa-f]{6}$', description="Couleur de fond (hex)")
    text_color: Optional[str] = Field("#FFFFFF", pattern=r'^#[0-9A-Fa-f]{6}$', description="Couleur du texte (hex)")
    accent_color: Optional[str] = Field("#FEF3C7", pattern=r'^#[0-9A-Fa-f]{6}$', description="Couleur d'accent (hex)")
    
    # Dates
    start_date: Optional[datetime] = Field(None, description="Date de début")
    end_date: Optional[datetime] = Field(None, description="Date de fin")
    
    # Limites
    max_uses: Optional[int] = Field(None, ge=1, description="Nombre maximum d'utilisations")
    min_order_amount: Optional[float] = Field(None, ge=0, description="Montant minimum de commande")
    
    # Priorité
    priority: int = Field(0, description="Priorité d'affichage")
    is_featured: bool = Field(False, description="Mise en avant")
    
    @validator('discounted_price')
    def validate_discounted_price(cls, v, values):
        """Valide que le prix réduit est inférieur au prix original"""
        if v is not None and 'original_price' in values:
            if v >= values['original_price']:
                raise ValueError('Le prix réduit doit être inférieur au prix original')
        return v
    
    @validator('end_date')
    def validate_end_date(cls, v, values):
        """Valide que la date de fin est après la date de début"""
        if v is not None and 'start_date' in values and values['start_date']:
            if v <= values['start_date']:
                raise ValueError('La date de fin doit être après la date de début')
        return v
    
    @validator('discount_percentage', 'discount_amount')
    def validate_discount_fields(cls, v, values, field):
        """Valide les champs de réduction selon le type de promotion"""
        if v is not None and 'promotion_type' in values:
            if values['promotion_type'] == PromotionType.PERCENTAGE and field.name == 'discount_amount':
                if v > 0:
                    raise ValueError('discount_amount ne doit pas être défini pour une promotion en pourcentage')
            elif values['promotion_type'] == PromotionType.FIXED_AMOUNT and field.name == 'discount_percentage':
                if v > 0:
                    raise ValueError('discount_percentage ne doit pas être défini pour une promotion en montant fixe')
        return v

class PromotionCreate(PromotionBase):
    """Schéma pour créer une promotion"""
    pass

class PromotionUpdate(BaseSchema):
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
    pricing_unit: Optional[str] = None
    image_url: Optional[str] = None
    banner_image_url: Optional[str] = None
    background_color: Optional[str] = Field(None, regex=r'^#[0-9A-Fa-f]{6}$')
    text_color: Optional[str] = Field(None, regex=r'^#[0-9A-Fa-f]{6}$')
    accent_color: Optional[str] = Field(None, regex=r'^#[0-9A-Fa-f]{6}$')
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    max_uses: Optional[int] = Field(None, ge=1)
    min_order_amount: Optional[float] = Field(None, ge=0)
    priority: Optional[int] = None
    is_featured: Optional[bool] = None

class PromotionInDB(PromotionBase):
    """Schéma pour les promotions en base de données"""
    id: int
    current_uses: int = 0
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class Promotion(PromotionInDB):
    """Schéma complet pour les promotions"""
    # Relations
    dish: Optional[dict] = None  # Informations du plat
    restaurant: Optional[dict] = None  # Informations du restaurant
    
    # Champs calculés
    is_valid: bool = Field(False, description="Indique si la promotion est valide")
    discount_display: str = Field("", description="Affichage de la réduction")
    remaining_uses: int = Field(-1, description="Nombre d'utilisations restantes")
    total_price: float = Field(0.0, description="Prix total (prix réduit + frais de service + prix temps)")
    service_fee_display: str = Field("Gratuit", description="Affichage des frais de service")
    time_based_price_display: str = Field("", description="Affichage du prix basé sur le temps")
    pricing_rate_display: str = Field("", description="Affichage du taux de facturation")
    final_price_display: str = Field("", description="Affichage du prix final")
    
    @validator('is_valid', pre=True, always=True)
    def calculate_is_valid(cls, v, values):
        """Calcule si la promotion est valide"""
        now = datetime.utcnow()
        
        # Vérifier le statut
        if values.get('status') != PromotionStatus.ACTIVE:
            return False
            
        # Vérifier les dates
        start_date = values.get('start_date')
        if start_date and start_date > now:
            return False
            
        end_date = values.get('end_date')
        if end_date and end_date < now:
            return False
            
        # Vérifier les limites d'utilisation
        max_uses = values.get('max_uses')
        current_uses = values.get('current_uses', 0)
        if max_uses and current_uses >= max_uses:
            return False
            
        return True
    
    @validator('discount_display', pre=True, always=True)
    def calculate_discount_display(cls, v, values):
        """Calcule l'affichage de la réduction"""
        promotion_type = values.get('promotion_type')
        discount_percentage = values.get('discount_percentage')
        discount_amount = values.get('discount_amount')
        original_price = values.get('original_price')
        discounted_price = values.get('discounted_price')
        
        if promotion_type == PromotionType.PERCENTAGE and discount_percentage:
            return f"-{int(discount_percentage)}%"
        elif promotion_type == PromotionType.FIXED_AMOUNT and discount_amount:
            return f"-{discount_amount:.2f}€"
        elif discounted_price and original_price:
            percentage = ((original_price - discounted_price) / original_price) * 100
            return f"-{int(percentage)}%"
        return ""
    
    @validator('remaining_uses', pre=True, always=True)
    def calculate_remaining_uses(cls, v, values):
        """Calcule le nombre d'utilisations restantes"""
        max_uses = values.get('max_uses')
        if not max_uses:
            return -1  # Illimité
        current_uses = values.get('current_uses', 0)
        return max(0, max_uses - current_uses)
    
    @validator('total_price', pre=True, always=True)
    def calculate_total_price(cls, v, values):
        """Calcule le prix total"""
        original_price = values.get('original_price', 0)
        discount_percentage = values.get('discount_percentage')
        discount_amount = values.get('discount_amount')
        discounted_price = values.get('discounted_price')
        service_price = values.get('service_price', 0) or 0
        
        # Calculer le prix réduit
        if discounted_price:
            final_price = discounted_price
        elif discount_percentage:
            final_price = original_price * (1 - discount_percentage / 100)
        elif discount_amount:
            final_price = max(0, original_price - discount_amount)
        else:
            final_price = original_price
        
        # Calculer le prix basé sur le temps
        time_based_price = cls.calculate_time_based_price(values)
        
        return final_price + service_price + time_based_price
    
    @classmethod
    def calculate_time_based_price(cls, values):
        """Calcule le prix basé sur le temps"""
        is_time_based = values.get('is_time_based_pricing', False)
        hourly_rate = values.get('hourly_rate', 0) or 0
        pricing_unit = values.get('pricing_unit', 'hour')
        start_date = values.get('start_date')
        
        if not is_time_based or not hourly_rate or not start_date:
            return 0.0
        
        now = datetime.utcnow()
        start_time = start_date if isinstance(start_date, datetime) else datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        duration = now - start_time
        
        # Convertir en unité de facturation
        if pricing_unit == 'hour':
            hours_elapsed = duration.total_seconds() / 3600
            return hourly_rate * hours_elapsed
        elif pricing_unit == 'day':
            days_elapsed = duration.total_seconds() / (24 * 3600)
            return hourly_rate * days_elapsed
        elif pricing_unit == 'week':
            weeks_elapsed = duration.total_seconds() / (7 * 24 * 3600)
            return hourly_rate * weeks_elapsed
        
        return 0.0
    
    @validator('service_fee_display', pre=True, always=True)
    def calculate_service_fee_display(cls, v, values):
        """Calcule l'affichage des frais de service"""
        is_paid_service = values.get('is_paid_service', False)
        service_price = values.get('service_price', 0) or 0
        
        if not is_paid_service or not service_price:
            return "Gratuit"
        return f"+{service_price:.2f}€ de frais"
    
    @validator('time_based_price_display', pre=True, always=True)
    def calculate_time_based_price_display(cls, v, values):
        """Calcule l'affichage du prix basé sur le temps"""
        is_time_based = values.get('is_time_based_pricing', False)
        hourly_rate = values.get('hourly_rate', 0) or 0
        pricing_unit = values.get('pricing_unit', 'hour')
        
        if not is_time_based or not hourly_rate:
            return ""
        
        time_price = cls.calculate_time_based_price(values)
        unit_display = {
            'hour': 'h',
            'day': 'j',
            'week': 'sem'
        }.get(pricing_unit, 'h')
        
        return f"+{time_price:.2f}€ ({hourly_rate:.2f}€/{unit_display})"
    
    @validator('pricing_rate_display', pre=True, always=True)
    def calculate_pricing_rate_display(cls, v, values):
        """Calcule l'affichage du taux de facturation"""
        is_time_based = values.get('is_time_based_pricing', False)
        hourly_rate = values.get('hourly_rate', 0) or 0
        pricing_unit = values.get('pricing_unit', 'hour')
        
        if not is_time_based or not hourly_rate:
            return ""
        
        unit_display = {
            'hour': 'heure',
            'day': 'jour',
            'week': 'semaine'
        }.get(pricing_unit, 'heure')
        
        return f"{hourly_rate:.2f}€/{unit_display}"
    
    @validator('final_price_display', pre=True, always=True)
    def calculate_final_price_display(cls, v, values):
        """Calcule l'affichage du prix final"""
        total_price = values.get('total_price', 0)
        is_paid_service = values.get('is_paid_service', False)
        service_price = values.get('service_price', 0) or 0
        is_time_based = values.get('is_time_based_pricing', False)
        time_price = cls.calculate_time_based_price(values)
        
        parts = [f"{total_price:.2f}€"]
        
        if is_paid_service and service_price:
            parts.append(f"dont {service_price:.2f}€ de frais")
        
        if is_time_based and time_price > 0:
            parts.append(f"et {time_price:.2f}€ de temps")
        
        if len(parts) > 1:
            return f"{parts[0]} ({', '.join(parts[1:])})"
        
        return parts[0]

# Schémas pour les réponses API
class PromotionResponse(BaseModel):
    """Réponse API pour une promotion"""
    id: int
    title: str
    description: Optional[str]
    short_description: Optional[str]
    promotion_type: PromotionType
    status: PromotionStatus
    dish_id: Optional[int]
    restaurant_id: int
    original_price: float
    discounted_price: Optional[float]
    discount_percentage: Optional[float]
    discount_amount: Optional[float]
    image_url: Optional[str]
    banner_image_url: Optional[str]
    background_color: str
    text_color: str
    accent_color: str
    start_date: datetime
    end_date: Optional[datetime]
    max_uses: Optional[int]
    current_uses: int
    min_order_amount: Optional[float]
    priority: int
    is_featured: bool
    is_active: bool
    is_valid: bool
    discount_display: str
    remaining_uses: int
    created_at: datetime
    updated_at: datetime
    
    # Informations du plat
    dish: Optional[dict] = None
    restaurant: Optional[dict] = None

class PromotionListResponse(BaseModel):
    """Réponse API pour une liste de promotions"""
    promotions: List[PromotionResponse]
    total: int
    page: int
    size: int
    pages: int

# Schémas pour les filtres
class PromotionFilter(BaseModel):
    """Filtres pour les promotions"""
    restaurant_id: Optional[int] = None
    dish_id: Optional[int] = None
    promotion_type: Optional[PromotionType] = None
    status: Optional[PromotionStatus] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None
    is_valid: Optional[bool] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    search: Optional[str] = None

# Schémas pour les statistiques
class PromotionStats(BaseModel):
    """Statistiques des promotions"""
    total_promotions: int
    active_promotions: int
    expired_promotions: int
    total_uses: int
    most_popular_promotion: Optional[dict] = None
    average_discount: Optional[float] = None



from datetime import datetime
from enum import Enum

from .base import BaseSchema

class PromotionType(str, Enum):
    """Types de promotions disponibles"""
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    BUY_ONE_GET_ONE = "buy_one_get_one"
    COMBO = "combo"
    FLASH_SALE = "flash_sale"
    SEASONAL = "seasonal"

class PromotionStatus(str, Enum):
    """Statuts des promotions"""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

# Schémas de base
class PromotionBase(BaseSchema):
    """Schéma de base pour les promotions"""
    title: str = Field(..., min_length=1, max_length=255, description="Titre de la promotion")
    description: Optional[str] = Field(None, description="Description détaillée de la promotion")
    short_description: Optional[str] = Field(None, max_length=500, description="Description courte")
    promotion_type: PromotionType = Field(..., description="Type de promotion")
    status: PromotionStatus = Field(PromotionStatus.DRAFT, description="Statut de la promotion")
    
    # Plats et restaurant
    dish_id: Optional[int] = Field(None, description="ID du plat concerné")
    restaurant_id: int = Field(..., description="ID du restaurant")
    
    # Prix et réductions
    original_price: float = Field(..., gt=0, description="Prix original du plat")
    discounted_price: Optional[float] = Field(None, ge=0, description="Prix après réduction")
    discount_percentage: Optional[float] = Field(None, ge=0, le=100, description="Pourcentage de réduction")
    discount_amount: Optional[float] = Field(None, ge=0, description="Montant de réduction fixe")
    
    # Prix du service de promotion
    service_price: Optional[float] = Field(0.0, ge=0, description="Prix du service de promotion")
    is_paid_service: bool = Field(False, description="Indique si c'est un service payant")
    
    # Prix basé sur le temps
    hourly_rate: Optional[float] = Field(0.0, ge=0, description="Prix par heure (ex: 12.0 pour 12$/h)")
    is_time_based_pricing: bool = Field(False, description="Indique si le prix est basé sur le temps")
    pricing_unit: Optional[str] = Field("hour", description="Unité de temps: 'hour', 'day', 'week'")
    
    # Images
    image_url: Optional[str] = Field(None, description="URL de l'image principale")
    banner_image_url: Optional[str] = Field(None, description="URL de l'image bannière")
    
    # Couleurs
    background_color: Optional[str] = Field("#10B981", pattern=r'^#[0-9A-Fa-f]{6}$', description="Couleur de fond (hex)")
    text_color: Optional[str] = Field("#FFFFFF", pattern=r'^#[0-9A-Fa-f]{6}$', description="Couleur du texte (hex)")
    accent_color: Optional[str] = Field("#FEF3C7", pattern=r'^#[0-9A-Fa-f]{6}$', description="Couleur d'accent (hex)")
    
    # Dates
    start_date: Optional[datetime] = Field(None, description="Date de début")
    end_date: Optional[datetime] = Field(None, description="Date de fin")
    
    # Limites
    max_uses: Optional[int] = Field(None, ge=1, description="Nombre maximum d'utilisations")
    min_order_amount: Optional[float] = Field(None, ge=0, description="Montant minimum de commande")
    
    # Priorité
    priority: int = Field(0, description="Priorité d'affichage")
    is_featured: bool = Field(False, description="Mise en avant")
    
    @validator('discounted_price')
    def validate_discounted_price(cls, v, values):
        """Valide que le prix réduit est inférieur au prix original"""
        if v is not None and 'original_price' in values:
            if v >= values['original_price']:
                raise ValueError('Le prix réduit doit être inférieur au prix original')
        return v
    
    @validator('end_date')
    def validate_end_date(cls, v, values):
        """Valide que la date de fin est après la date de début"""
        if v is not None and 'start_date' in values and values['start_date']:
            if v <= values['start_date']:
                raise ValueError('La date de fin doit être après la date de début')
        return v
    
    @validator('discount_percentage', 'discount_amount')
    def validate_discount_fields(cls, v, values, field):
        """Valide les champs de réduction selon le type de promotion"""
        if v is not None and 'promotion_type' in values:
            if values['promotion_type'] == PromotionType.PERCENTAGE and field.name == 'discount_amount':
                if v > 0:
                    raise ValueError('discount_amount ne doit pas être défini pour une promotion en pourcentage')
            elif values['promotion_type'] == PromotionType.FIXED_AMOUNT and field.name == 'discount_percentage':
                if v > 0:
                    raise ValueError('discount_percentage ne doit pas être défini pour une promotion en montant fixe')
        return v

class PromotionCreate(PromotionBase):
    """Schéma pour créer une promotion"""
    pass

class PromotionUpdate(BaseSchema):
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
    pricing_unit: Optional[str] = None
    image_url: Optional[str] = None
    banner_image_url: Optional[str] = None
    background_color: Optional[str] = Field(None, regex=r'^#[0-9A-Fa-f]{6}$')
    text_color: Optional[str] = Field(None, regex=r'^#[0-9A-Fa-f]{6}$')
    accent_color: Optional[str] = Field(None, regex=r'^#[0-9A-Fa-f]{6}$')
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    max_uses: Optional[int] = Field(None, ge=1)
    min_order_amount: Optional[float] = Field(None, ge=0)
    priority: Optional[int] = None
    is_featured: Optional[bool] = None

class PromotionInDB(PromotionBase):
    """Schéma pour les promotions en base de données"""
    id: int
    current_uses: int = 0
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class Promotion(PromotionInDB):
    """Schéma complet pour les promotions"""
    # Relations
    dish: Optional[dict] = None  # Informations du plat
    restaurant: Optional[dict] = None  # Informations du restaurant
    
    # Champs calculés
    is_valid: bool = Field(False, description="Indique si la promotion est valide")
    discount_display: str = Field("", description="Affichage de la réduction")
    remaining_uses: int = Field(-1, description="Nombre d'utilisations restantes")
    total_price: float = Field(0.0, description="Prix total (prix réduit + frais de service + prix temps)")
    service_fee_display: str = Field("Gratuit", description="Affichage des frais de service")
    time_based_price_display: str = Field("", description="Affichage du prix basé sur le temps")
    pricing_rate_display: str = Field("", description="Affichage du taux de facturation")
    final_price_display: str = Field("", description="Affichage du prix final")
    
    @validator('is_valid', pre=True, always=True)
    def calculate_is_valid(cls, v, values):
        """Calcule si la promotion est valide"""
        now = datetime.utcnow()
        
        # Vérifier le statut
        if values.get('status') != PromotionStatus.ACTIVE:
            return False
            
        # Vérifier les dates
        start_date = values.get('start_date')
        if start_date and start_date > now:
            return False
            
        end_date = values.get('end_date')
        if end_date and end_date < now:
            return False
            
        # Vérifier les limites d'utilisation
        max_uses = values.get('max_uses')
        current_uses = values.get('current_uses', 0)
        if max_uses and current_uses >= max_uses:
            return False
            
        return True
    
    @validator('discount_display', pre=True, always=True)
    def calculate_discount_display(cls, v, values):
        """Calcule l'affichage de la réduction"""
        promotion_type = values.get('promotion_type')
        discount_percentage = values.get('discount_percentage')
        discount_amount = values.get('discount_amount')
        original_price = values.get('original_price')
        discounted_price = values.get('discounted_price')
        
        if promotion_type == PromotionType.PERCENTAGE and discount_percentage:
            return f"-{int(discount_percentage)}%"
        elif promotion_type == PromotionType.FIXED_AMOUNT and discount_amount:
            return f"-{discount_amount:.2f}€"
        elif discounted_price and original_price:
            percentage = ((original_price - discounted_price) / original_price) * 100
            return f"-{int(percentage)}%"
        return ""
    
    @validator('remaining_uses', pre=True, always=True)
    def calculate_remaining_uses(cls, v, values):
        """Calcule le nombre d'utilisations restantes"""
        max_uses = values.get('max_uses')
        if not max_uses:
            return -1  # Illimité
        current_uses = values.get('current_uses', 0)
        return max(0, max_uses - current_uses)
    
    @validator('total_price', pre=True, always=True)
    def calculate_total_price(cls, v, values):
        """Calcule le prix total"""
        original_price = values.get('original_price', 0)
        discount_percentage = values.get('discount_percentage')
        discount_amount = values.get('discount_amount')
        discounted_price = values.get('discounted_price')
        service_price = values.get('service_price', 0) or 0
        
        # Calculer le prix réduit
        if discounted_price:
            final_price = discounted_price
        elif discount_percentage:
            final_price = original_price * (1 - discount_percentage / 100)
        elif discount_amount:
            final_price = max(0, original_price - discount_amount)
        else:
            final_price = original_price
        
        # Calculer le prix basé sur le temps
        time_based_price = cls.calculate_time_based_price(values)
        
        return final_price + service_price + time_based_price
    
    @classmethod
    def calculate_time_based_price(cls, values):
        """Calcule le prix basé sur le temps"""
        is_time_based = values.get('is_time_based_pricing', False)
        hourly_rate = values.get('hourly_rate', 0) or 0
        pricing_unit = values.get('pricing_unit', 'hour')
        start_date = values.get('start_date')
        
        if not is_time_based or not hourly_rate or not start_date:
            return 0.0
        
        now = datetime.utcnow()
        start_time = start_date if isinstance(start_date, datetime) else datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        duration = now - start_time
        
        # Convertir en unité de facturation
        if pricing_unit == 'hour':
            hours_elapsed = duration.total_seconds() / 3600
            return hourly_rate * hours_elapsed
        elif pricing_unit == 'day':
            days_elapsed = duration.total_seconds() / (24 * 3600)
            return hourly_rate * days_elapsed
        elif pricing_unit == 'week':
            weeks_elapsed = duration.total_seconds() / (7 * 24 * 3600)
            return hourly_rate * weeks_elapsed
        
        return 0.0
    
    @validator('service_fee_display', pre=True, always=True)
    def calculate_service_fee_display(cls, v, values):
        """Calcule l'affichage des frais de service"""
        is_paid_service = values.get('is_paid_service', False)
        service_price = values.get('service_price', 0) or 0
        
        if not is_paid_service or not service_price:
            return "Gratuit"
        return f"+{service_price:.2f}€ de frais"
    
    @validator('time_based_price_display', pre=True, always=True)
    def calculate_time_based_price_display(cls, v, values):
        """Calcule l'affichage du prix basé sur le temps"""
        is_time_based = values.get('is_time_based_pricing', False)
        hourly_rate = values.get('hourly_rate', 0) or 0
        pricing_unit = values.get('pricing_unit', 'hour')
        
        if not is_time_based or not hourly_rate:
            return ""
        
        time_price = cls.calculate_time_based_price(values)
        unit_display = {
            'hour': 'h',
            'day': 'j',
            'week': 'sem'
        }.get(pricing_unit, 'h')
        
        return f"+{time_price:.2f}€ ({hourly_rate:.2f}€/{unit_display})"
    
    @validator('pricing_rate_display', pre=True, always=True)
    def calculate_pricing_rate_display(cls, v, values):
        """Calcule l'affichage du taux de facturation"""
        is_time_based = values.get('is_time_based_pricing', False)
        hourly_rate = values.get('hourly_rate', 0) or 0
        pricing_unit = values.get('pricing_unit', 'hour')
        
        if not is_time_based or not hourly_rate:
            return ""
        
        unit_display = {
            'hour': 'heure',
            'day': 'jour',
            'week': 'semaine'
        }.get(pricing_unit, 'heure')
        
        return f"{hourly_rate:.2f}€/{unit_display}"
    
    @validator('final_price_display', pre=True, always=True)
    def calculate_final_price_display(cls, v, values):
        """Calcule l'affichage du prix final"""
        total_price = values.get('total_price', 0)
        is_paid_service = values.get('is_paid_service', False)
        service_price = values.get('service_price', 0) or 0
        is_time_based = values.get('is_time_based_pricing', False)
        time_price = cls.calculate_time_based_price(values)
        
        parts = [f"{total_price:.2f}€"]
        
        if is_paid_service and service_price:
            parts.append(f"dont {service_price:.2f}€ de frais")
        
        if is_time_based and time_price > 0:
            parts.append(f"et {time_price:.2f}€ de temps")
        
        if len(parts) > 1:
            return f"{parts[0]} ({', '.join(parts[1:])})"
        
        return parts[0]

# Schémas pour les réponses API
class PromotionResponse(BaseModel):
    """Réponse API pour une promotion"""
    id: int
    title: str
    description: Optional[str]
    short_description: Optional[str]
    promotion_type: PromotionType
    status: PromotionStatus
    dish_id: Optional[int]
    restaurant_id: int
    original_price: float
    discounted_price: Optional[float]
    discount_percentage: Optional[float]
    discount_amount: Optional[float]
    image_url: Optional[str]
    banner_image_url: Optional[str]
    background_color: str
    text_color: str
    accent_color: str
    start_date: datetime
    end_date: Optional[datetime]
    max_uses: Optional[int]
    current_uses: int
    min_order_amount: Optional[float]
    priority: int
    is_featured: bool
    is_active: bool
    is_valid: bool
    discount_display: str
    remaining_uses: int
    created_at: datetime
    updated_at: datetime
    
    # Informations du plat
    dish: Optional[dict] = None
    restaurant: Optional[dict] = None

class PromotionListResponse(BaseModel):
    """Réponse API pour une liste de promotions"""
    promotions: List[PromotionResponse]
    total: int
    page: int
    size: int
    pages: int

# Schémas pour les filtres
class PromotionFilter(BaseModel):
    """Filtres pour les promotions"""
    restaurant_id: Optional[int] = None
    dish_id: Optional[int] = None
    promotion_type: Optional[PromotionType] = None
    status: Optional[PromotionStatus] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None
    is_valid: Optional[bool] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    search: Optional[str] = None

# Schémas pour les statistiques
class PromotionStats(BaseModel):
    """Statistiques des promotions"""
    total_promotions: int
    active_promotions: int
    expired_promotions: int
    total_uses: int
    most_popular_promotion: Optional[dict] = None
    average_discount: Optional[float] = None


