"""
Modèles simplifiés pour la configuration des paramètres restaurateur
"""

from sqlalchemy import Column, Integer, String, Boolean, Time, Text, ForeignKey, ARRAY, TIMESTAMP
from sqlalchemy.types import DECIMAL as Decimal
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from db.database import Base

# =====================================================
# 1. CONFIGURATION DES PAIEMENTS (ESSENTIEL)
# =====================================================

class RestaurantPaymentConfig(Base):
    """Configuration des paiements du restaurant"""
    __tablename__ = "restaurant_payment_configs"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Méthodes de paiement acceptées
    accept_cash = Column(Boolean, default=True)
    accept_card = Column(Boolean, default=True)
    
    # Configuration Stripe
    stripe_connect_enabled = Column(Boolean, default=False)
    stripe_account_id = Column(String(255))
    
    # Configuration des frais
    platform_commission_rate = Column(Decimal(5,4), default=0.1500)  # 15%
    
    # Seuils de paiement
    minimum_payout_amount = Column(Decimal(10,2), default=50.00)
    
    # Fréquence des payouts
    payout_frequency = Column(String(20), default="weekly")  # daily, weekly, monthly
    
    created_at = Column(TIMESTAMP, default=func.now())
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now())
    
    # Relations
    restaurant = relationship("Restaurant", back_populates="payment_config")
    bank_account = relationship("RestaurantBankAccount", back_populates="restaurant", uselist=False)
    payouts = relationship("RestaurantPayout", back_populates="restaurant", cascade="all, delete-orphan")


class RestaurantBankAccount(Base):
    """Compte bancaire du restaurant (un seul compte principal)"""
    __tablename__ = "restaurant_bank_accounts"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Informations du compte
    account_holder_name = Column(String(255), nullable=False)
    iban = Column(String(34), nullable=False)
    bank_name = Column(String(255), nullable=False)
    
    # Statut
    is_verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(TIMESTAMP, default=func.now())
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now())
    
    # Relations
    restaurant = relationship("Restaurant", back_populates="bank_account")
    payouts = relationship("RestaurantPayout", back_populates="bank_account", cascade="all, delete-orphan")


class RestaurantPayout(Base):
    """Historique des payouts (simplifié)"""
    __tablename__ = "restaurant_payouts"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False)
    bank_account_id = Column(Integer, ForeignKey("restaurant_bank_accounts.id"))
    
    # Informations du payout
    amount = Column(Decimal(10,2), nullable=False)
    currency = Column(String(3), default="EUR")
    
    # Statut
    status = Column(String(20), default="pending")  # pending, completed, failed
    
    # Métadonnées
    payout_reference = Column(String(100), unique=True, nullable=False)
    notes = Column(Text)
    
    created_at = Column(TIMESTAMP, default=func.now())
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now())
    
    # Relations
    restaurant = relationship("Restaurant", back_populates="payouts")
    bank_account = relationship("RestaurantBankAccount", back_populates="payouts")


# =====================================================
# 2. CONFIGURATION DE LIVRAISON (ESSENTIEL)
# =====================================================

class RestaurantDeliveryConfig(Base):
    """Configuration de livraison"""
    __tablename__ = "restaurant_delivery_configs"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Types de service
    delivery_enabled = Column(Boolean, default=True)
    pickup_enabled = Column(Boolean, default=True)
    
    # Délais
    delivery_preparation_time_minutes = Column(Integer, default=30)
    delivery_time_minutes = Column(Integer, default=45)
    
    # Commandes minimum
    minimum_delivery_order = Column(Decimal(8,2), default=15.00)
    minimum_pickup_order = Column(Decimal(8,2), default=10.00)
    
    # Frais de service
    delivery_fee_base = Column(Decimal(8,2), default=2.50)
    delivery_radius_km = Column(Decimal(5,2), default=5.00)
    free_delivery_threshold = Column(Decimal(8,2), default=25.00)
    
    # Horaires de livraison
    delivery_hours_start = Column(Time, default="11:00:00")
    delivery_hours_end = Column(Time, default="22:00:00")
    
    created_at = Column(TIMESTAMP, default=func.now())
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now())
    
    # Relations
    restaurant = relationship("Restaurant", back_populates="delivery_config")
    zones = relationship("DeliveryZone", back_populates="restaurant", cascade="all, delete-orphan")


class DeliveryZone(Base):
    """Zones de livraison (simplifiées)"""
    __tablename__ = "delivery_zones"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False)
    
    # Informations de la zone
    zone_name = Column(String(100), nullable=False)
    postal_codes = Column(ARRAY(Text))  # Array des codes postaux
    
    # Tarification
    delivery_fee = Column(Decimal(8,2), nullable=False)
    minimum_order = Column(Decimal(8,2), default=0.00)
    
    # Délais
    estimated_delivery_time_minutes = Column(Integer, default=45)
    
    # Statut
    is_active = Column(Boolean, default=True)
    
    created_at = Column(TIMESTAMP, default=func.now())
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now())
    
    # Relations
    restaurant = relationship("Restaurant", back_populates="delivery_zones")


# =====================================================
# 3. CONFIGURATION GÉNÉRALE (ESSENTIEL)
# =====================================================

class RestaurantSettings(Base):
    """Paramètres généraux du restaurant"""
    __tablename__ = "restaurant_settings"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Informations de contact
    contact_email = Column(String(255))
    contact_phone = Column(String(20))
    
    # Configuration de l'interface
    timezone = Column(String(50), default="Europe/Paris")
    currency = Column(String(3), default="EUR")
    language = Column(String(5), default="fr")
    
    # Configuration des commandes
    auto_accept_orders = Column(Boolean, default=False)
    order_confirmation_required = Column(Boolean, default=True)
    
    # Configuration des notifications
    email_notifications = Column(Boolean, default=True)
    notification_email = Column(String(255))
    
    created_at = Column(TIMESTAMP, default=func.now())
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now())
    
    # Relations
    restaurant = relationship("Restaurant", back_populates="settings")
ne

