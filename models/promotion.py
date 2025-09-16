from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, timedelta
import enum

from db.database import Base

class PromotionType(str, enum.Enum):
    """Types de promotions disponibles"""
    PERCENTAGE = "percentage"  # Réduction en pourcentage
    FIXED_AMOUNT = "fixed_amount"  # Réduction en montant fixe
    BUY_ONE_GET_ONE = "buy_one_get_one"  # Achetez un, obtenez-en un gratuit
    COMBO = "combo"  # Menu combo
    FLASH_SALE = "flash_sale"  # Vente flash
    SEASONAL = "seasonal"  # Promotion saisonnière

class PromotionStatus(str, enum.Enum):
    """Statuts des promotions"""
    DRAFT = "draft"  # Brouillon
    ACTIVE = "active"  # Active
    PAUSED = "paused"  # En pause
    EXPIRED = "expired"  # Expirée
    CANCELLED = "cancelled"  # Annulée

class Promotion(Base):
    """Modèle pour les promotions"""
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True, index=True)
    
    # Informations de base
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    short_description = Column(String(500), nullable=True)  # Description courte pour les cartes
    
    # Type et statut
    promotion_type = Column(Enum(PromotionType), nullable=False, default=PromotionType.PERCENTAGE)
    status = Column(Enum(PromotionStatus), nullable=False, default=PromotionStatus.DRAFT)
    
    # Plats concernés
    dish_id = Column(Integer, ForeignKey("dishes.id"), nullable=True)  # Plat spécifique
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)  # Restaurant propriétaire
    
    # Prix et réductions
    original_price = Column(Float, nullable=False)  # Prix original du plat
    discounted_price = Column(Float, nullable=True)  # Prix après réduction
    discount_percentage = Column(Float, nullable=True)  # Pourcentage de réduction
    discount_amount = Column(Float, nullable=True)  # Montant de réduction fixe
    
    # Prix du service de promotion
    service_price = Column(Float, nullable=True, default=0.0)  # Prix du service de promotion
    is_paid_service = Column(Boolean, default=False)  # Indique si c'est un service payant
    
    # Prix basé sur le temps
    hourly_rate = Column(Float, nullable=True, default=0.0)  # Prix par heure (ex: 12.0 pour 12$/h)
    is_time_based_pricing = Column(Boolean, default=False)  # Indique si le prix est basé sur le temps
    pricing_unit = Column(String(10), nullable=True, default='hour')  # Unité de temps: 'hour', 'day', 'week'
    
    # Images
    image_url = Column(String(500), nullable=True)  # Image principale
    banner_image_url = Column(String(500), nullable=True)  # Image bannière
    
    # Couleurs et design
    background_color = Column(String(7), nullable=True, default="#10B981")  # Couleur de fond (hex)
    text_color = Column(String(7), nullable=True, default="#FFFFFF")  # Couleur du texte (hex)
    accent_color = Column(String(7), nullable=True, default="#FEF3C7")  # Couleur d'accent (hex)
    
    # Dates et durée
    start_date = Column(DateTime, nullable=False, default=func.now())
    end_date = Column(DateTime, nullable=True)  # Si null, promotion permanente
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Limites et conditions
    max_uses = Column(Integer, nullable=True)  # Nombre maximum d'utilisations
    current_uses = Column(Integer, default=0)  # Nombre d'utilisations actuelles
    min_order_amount = Column(Float, nullable=True)  # Montant minimum de commande
    is_active = Column(Boolean, default=True)
    
    # Priorité d'affichage
    priority = Column(Integer, default=0)  # Plus élevé = plus prioritaire
    is_featured = Column(Boolean, default=False)  # Mise en avant
    
    # Relations
    dish = relationship("Dish", back_populates="promotions")
    restaurant = relationship("Restaurant", back_populates="promotions")
    
    # Méthodes utilitaires
    def is_valid(self) -> bool:
        """Vérifie si la promotion est valide"""
        now = datetime.utcnow()
        
        # Vérifier le statut
        if self.status != PromotionStatus.ACTIVE:
            return False
            
        # Vérifier les dates
        if self.start_date > now:
            return False
            
        if self.end_date and self.end_date < now:
            return False
            
        # Vérifier les limites d'utilisation
        if self.max_uses and self.current_uses >= self.max_uses:
            return False
            
        return True
    
    def calculate_discount(self, original_price: float) -> float:
        """Calcule le prix après réduction"""
        if self.promotion_type == PromotionType.PERCENTAGE and self.discount_percentage:
            return original_price * (1 - self.discount_percentage / 100)
        elif self.promotion_type == PromotionType.FIXED_AMOUNT and self.discount_amount:
            return max(0, original_price - self.discount_amount)
        elif self.discounted_price:
            return self.discounted_price
        return original_price
    
    def get_discount_display(self) -> str:
        """Retourne l'affichage de la réduction"""
        if self.promotion_type == PromotionType.PERCENTAGE and self.discount_percentage:
            return f"-{int(self.discount_percentage)}%"
        elif self.promotion_type == PromotionType.FIXED_AMOUNT and self.discount_amount:
            return f"-{self.discount_amount:.2f}€"
        elif self.discounted_price and self.original_price:
            percentage = ((self.original_price - self.discounted_price) / self.original_price) * 100
            return f"-{int(percentage)}%"
        return ""
    
    def get_remaining_uses(self) -> int:
        """Retourne le nombre d'utilisations restantes"""
        if not self.max_uses:
            return -1  # Illimité
        return max(0, self.max_uses - self.current_uses)
    
    def increment_usage(self):
        """Incrémente le compteur d'utilisation"""
        self.current_uses += 1
    
    def get_total_price(self) -> float:
        """Retourne le prix total (prix réduit + prix du service + prix basé sur le temps)"""
        discounted_price = self.calculate_discount(self.original_price)
        service_price = self.service_price or 0.0
        time_based_price = self.calculate_time_based_price()
        return discounted_price + service_price + time_based_price
    
    def get_service_fee_display(self) -> str:
        """Retourne l'affichage des frais de service"""
        if not self.is_paid_service or not self.service_price:
            return "Gratuit"
        return f"+{self.service_price:.2f}€ de frais"
    
    def calculate_time_based_price(self) -> float:
        """Calcule le prix basé sur le temps écoulé"""
        if not self.is_time_based_pricing or not self.hourly_rate:
            return 0.0
        
        now = datetime.utcnow()
        start_time = self.start_date
        
        # Calculer la durée écoulée
        duration = now - start_time
        
        # Convertir en unité de facturation
        if self.pricing_unit == 'hour':
            hours_elapsed = duration.total_seconds() / 3600
            return self.hourly_rate * hours_elapsed
        elif self.pricing_unit == 'day':
            days_elapsed = duration.total_seconds() / (24 * 3600)
            return self.hourly_rate * days_elapsed
        elif self.pricing_unit == 'week':
            weeks_elapsed = duration.total_seconds() / (7 * 24 * 3600)
            return self.hourly_rate * weeks_elapsed
        
        return 0.0
    
    def get_time_based_price_display(self) -> str:
        """Retourne l'affichage du prix basé sur le temps"""
        if not self.is_time_based_pricing or not self.hourly_rate:
            return ""
        
        time_price = self.calculate_time_based_price()
        unit_display = {
            'hour': 'h',
            'day': 'j',
            'week': 'sem'
        }.get(self.pricing_unit, 'h')
        
        return f"+{time_price:.2f}€ ({self.hourly_rate:.2f}€/{unit_display})"
    
    def get_pricing_rate_display(self) -> str:
        """Retourne l'affichage du taux de facturation"""
        if not self.is_time_based_pricing or not self.hourly_rate:
            return ""
        
        unit_display = {
            'hour': 'heure',
            'day': 'jour',
            'week': 'semaine'
        }.get(self.pricing_unit, 'heure')
        
        return f"{self.hourly_rate:.2f}€/{unit_display}"
    
    def get_final_price_display(self) -> str:
        """Retourne l'affichage du prix final"""
        total_price = self.get_total_price()
        time_price = self.calculate_time_based_price()
        service_price = self.service_price or 0.0
        
        parts = [f"{total_price:.2f}€"]
        
        if self.is_paid_service and service_price:
            parts.append(f"dont {service_price:.2f}€ de frais")
        
        if self.is_time_based_pricing and time_price > 0:
            parts.append(f"et {time_price:.2f}€ de temps")
        
        if len(parts) > 1:
            return f"{parts[0]} ({parts.slice(1).join(', ')})"
        
        return parts[0]
    
    def __repr__(self):
        return f"<Promotion(id={self.id}, title='{self.title}', type='{self.promotion_type}')>"



from sqlalchemy.sql import func
from datetime import datetime, timedelta
import enum

from db.database import Base

class PromotionType(str, enum.Enum):
    """Types de promotions disponibles"""
    PERCENTAGE = "percentage"  # Réduction en pourcentage
    FIXED_AMOUNT = "fixed_amount"  # Réduction en montant fixe
    BUY_ONE_GET_ONE = "buy_one_get_one"  # Achetez un, obtenez-en un gratuit
    COMBO = "combo"  # Menu combo
    FLASH_SALE = "flash_sale"  # Vente flash
    SEASONAL = "seasonal"  # Promotion saisonnière

class PromotionStatus(str, enum.Enum):
    """Statuts des promotions"""
    DRAFT = "draft"  # Brouillon
    ACTIVE = "active"  # Active
    PAUSED = "paused"  # En pause
    EXPIRED = "expired"  # Expirée
    CANCELLED = "cancelled"  # Annulée

class Promotion(Base):
    """Modèle pour les promotions"""
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True, index=True)
    
    # Informations de base
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    short_description = Column(String(500), nullable=True)  # Description courte pour les cartes
    
    # Type et statut
    promotion_type = Column(Enum(PromotionType), nullable=False, default=PromotionType.PERCENTAGE)
    status = Column(Enum(PromotionStatus), nullable=False, default=PromotionStatus.DRAFT)
    
    # Plats concernés
    dish_id = Column(Integer, ForeignKey("dishes.id"), nullable=True)  # Plat spécifique
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)  # Restaurant propriétaire
    
    # Prix et réductions
    original_price = Column(Float, nullable=False)  # Prix original du plat
    discounted_price = Column(Float, nullable=True)  # Prix après réduction
    discount_percentage = Column(Float, nullable=True)  # Pourcentage de réduction
    discount_amount = Column(Float, nullable=True)  # Montant de réduction fixe
    
    # Prix du service de promotion
    service_price = Column(Float, nullable=True, default=0.0)  # Prix du service de promotion
    is_paid_service = Column(Boolean, default=False)  # Indique si c'est un service payant
    
    # Prix basé sur le temps
    hourly_rate = Column(Float, nullable=True, default=0.0)  # Prix par heure (ex: 12.0 pour 12$/h)
    is_time_based_pricing = Column(Boolean, default=False)  # Indique si le prix est basé sur le temps
    pricing_unit = Column(String(10), nullable=True, default='hour')  # Unité de temps: 'hour', 'day', 'week'
    
    # Images
    image_url = Column(String(500), nullable=True)  # Image principale
    banner_image_url = Column(String(500), nullable=True)  # Image bannière
    
    # Couleurs et design
    background_color = Column(String(7), nullable=True, default="#10B981")  # Couleur de fond (hex)
    text_color = Column(String(7), nullable=True, default="#FFFFFF")  # Couleur du texte (hex)
    accent_color = Column(String(7), nullable=True, default="#FEF3C7")  # Couleur d'accent (hex)
    
    # Dates et durée
    start_date = Column(DateTime, nullable=False, default=func.now())
    end_date = Column(DateTime, nullable=True)  # Si null, promotion permanente
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Limites et conditions
    max_uses = Column(Integer, nullable=True)  # Nombre maximum d'utilisations
    current_uses = Column(Integer, default=0)  # Nombre d'utilisations actuelles
    min_order_amount = Column(Float, nullable=True)  # Montant minimum de commande
    is_active = Column(Boolean, default=True)
    
    # Priorité d'affichage
    priority = Column(Integer, default=0)  # Plus élevé = plus prioritaire
    is_featured = Column(Boolean, default=False)  # Mise en avant
    
    # Relations
    dish = relationship("Dish", back_populates="promotions")
    restaurant = relationship("Restaurant", back_populates="promotions")
    
    # Méthodes utilitaires
    def is_valid(self) -> bool:
        """Vérifie si la promotion est valide"""
        now = datetime.utcnow()
        
        # Vérifier le statut
        if self.status != PromotionStatus.ACTIVE:
            return False
            
        # Vérifier les dates
        if self.start_date > now:
            return False
            
        if self.end_date and self.end_date < now:
            return False
            
        # Vérifier les limites d'utilisation
        if self.max_uses and self.current_uses >= self.max_uses:
            return False
            
        return True
    
    def calculate_discount(self, original_price: float) -> float:
        """Calcule le prix après réduction"""
        if self.promotion_type == PromotionType.PERCENTAGE and self.discount_percentage:
            return original_price * (1 - self.discount_percentage / 100)
        elif self.promotion_type == PromotionType.FIXED_AMOUNT and self.discount_amount:
            return max(0, original_price - self.discount_amount)
        elif self.discounted_price:
            return self.discounted_price
        return original_price
    
    def get_discount_display(self) -> str:
        """Retourne l'affichage de la réduction"""
        if self.promotion_type == PromotionType.PERCENTAGE and self.discount_percentage:
            return f"-{int(self.discount_percentage)}%"
        elif self.promotion_type == PromotionType.FIXED_AMOUNT and self.discount_amount:
            return f"-{self.discount_amount:.2f}€"
        elif self.discounted_price and self.original_price:
            percentage = ((self.original_price - self.discounted_price) / self.original_price) * 100
            return f"-{int(percentage)}%"
        return ""
    
    def get_remaining_uses(self) -> int:
        """Retourne le nombre d'utilisations restantes"""
        if not self.max_uses:
            return -1  # Illimité
        return max(0, self.max_uses - self.current_uses)
    
    def increment_usage(self):
        """Incrémente le compteur d'utilisation"""
        self.current_uses += 1
    
    def get_total_price(self) -> float:
        """Retourne le prix total (prix réduit + prix du service + prix basé sur le temps)"""
        discounted_price = self.calculate_discount(self.original_price)
        service_price = self.service_price or 0.0
        time_based_price = self.calculate_time_based_price()
        return discounted_price + service_price + time_based_price
    
    def get_service_fee_display(self) -> str:
        """Retourne l'affichage des frais de service"""
        if not self.is_paid_service or not self.service_price:
            return "Gratuit"
        return f"+{self.service_price:.2f}€ de frais"
    
    def calculate_time_based_price(self) -> float:
        """Calcule le prix basé sur le temps écoulé"""
        if not self.is_time_based_pricing or not self.hourly_rate:
            return 0.0
        
        now = datetime.utcnow()
        start_time = self.start_date
        
        # Calculer la durée écoulée
        duration = now - start_time
        
        # Convertir en unité de facturation
        if self.pricing_unit == 'hour':
            hours_elapsed = duration.total_seconds() / 3600
            return self.hourly_rate * hours_elapsed
        elif self.pricing_unit == 'day':
            days_elapsed = duration.total_seconds() / (24 * 3600)
            return self.hourly_rate * days_elapsed
        elif self.pricing_unit == 'week':
            weeks_elapsed = duration.total_seconds() / (7 * 24 * 3600)
            return self.hourly_rate * weeks_elapsed
        
        return 0.0
    
    def get_time_based_price_display(self) -> str:
        """Retourne l'affichage du prix basé sur le temps"""
        if not self.is_time_based_pricing or not self.hourly_rate:
            return ""
        
        time_price = self.calculate_time_based_price()
        unit_display = {
            'hour': 'h',
            'day': 'j',
            'week': 'sem'
        }.get(self.pricing_unit, 'h')
        
        return f"+{time_price:.2f}€ ({self.hourly_rate:.2f}€/{unit_display})"
    
    def get_pricing_rate_display(self) -> str:
        """Retourne l'affichage du taux de facturation"""
        if not self.is_time_based_pricing or not self.hourly_rate:
            return ""
        
        unit_display = {
            'hour': 'heure',
            'day': 'jour',
            'week': 'semaine'
        }.get(self.pricing_unit, 'heure')
        
        return f"{self.hourly_rate:.2f}€/{unit_display}"
    
    def get_final_price_display(self) -> str:
        """Retourne l'affichage du prix final"""
        total_price = self.get_total_price()
        time_price = self.calculate_time_based_price()
        service_price = self.service_price or 0.0
        
        parts = [f"{total_price:.2f}€"]
        
        if self.is_paid_service and service_price:
            parts.append(f"dont {service_price:.2f}€ de frais")
        
        if self.is_time_based_pricing and time_price > 0:
            parts.append(f"et {time_price:.2f}€ de temps")
        
        if len(parts) > 1:
            return f"{parts[0]} ({parts.slice(1).join(', ')})"
        
        return parts[0]
    
    def __repr__(self):
        return f"<Promotion(id={self.id}, title='{self.title}', type='{self.promotion_type}')>"


