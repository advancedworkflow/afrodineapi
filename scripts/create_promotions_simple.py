#!/usr/bin/env python3
"""
Script simple pour créer des promotions d'exemple
"""

import sys
import os
from datetime import datetime, timedelta
import random

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import enum

# Configuration de la base de données
DATABASE_URL = "postgresql://postgres:password@localhost:5432/afrodine?client_encoding=utf8"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Enums
class PromotionType(str, enum.Enum):
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    BUY_ONE_GET_ONE = "buy_one_get_one"
    COMBO = "combo"
    FLASH_SALE = "flash_sale"
    SEASONAL = "seasonal"

class PromotionStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

# Modèle Promotion simplifié
class Promotion(Base):
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True, index=True)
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
    start_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Limites
    max_uses = Column(Integer, nullable=True)
    current_uses = Column(Integer, default=0)
    min_order_amount = Column(Float, nullable=True)
    
    # Priorité
    priority = Column(Integer, default=0)
    is_featured = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

def create_promotions():
    """Crée des promotions d'exemple"""
    
    try:
        # Créer la table
        print("🔄 Création de la table promotions...")
        Base.metadata.create_all(bind=engine)
        print("✅ Table promotions créée !")
        
        # Créer une session
        db = SessionLocal()
        
        # Données de promotions d'exemple
        promotions_data = [
            {
                "title": "Poulet Braisé -25%",
                "description": "Dégustez notre poulet braisé traditionnel avec une réduction exceptionnelle",
                "short_description": "Poulet mariné aux épices traditionnelles avec accompagnement",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 24.00,
                "discount_percentage": 25.0,
                "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#10B981",
                "text_color": "#FFFFFF",
                "accent_color": "#FEF3C7",
                "is_featured": True,
                "priority": 10,
                "max_uses": 50,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Beignets de Banane -30%",
                "description": "Nos délicieux beignets de banane plantain avec sauce caramel",
                "short_description": "Beignets moelleux à la banane plantain avec sauce caramel",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 8.50,
                "discount_percentage": 30.0,
                "image_url": "https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#EA580C",
                "text_color": "#FFFFFF",
                "accent_color": "#FED7AA",
                "is_featured": True,
                "priority": 9,
                "max_uses": 30,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Bissap Frais -20%",
                "description": "Boisson rafraîchissante à base d'hibiscus et gingembre",
                "short_description": "Boisson rafraîchissante à base d'hibiscus et gingembre",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 5.00,
                "discount_percentage": 20.0,
                "image_url": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#7C3AED",
                "text_color": "#FFFFFF",
                "accent_color": "#E9D5FF",
                "is_featured": True,
                "priority": 8,
                "max_uses": 100,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Menu Complet Africain",
                "description": "Dégustez notre sélection de plats traditionnels africains avec une réduction exceptionnelle",
                "short_description": "Menu complet avec poulet, riz, légumes et boisson",
                "promotion_type": PromotionType.COMBO,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 38.00,
                "discounted_price": 28.00,
                "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#059669",
                "text_color": "#FFFFFF",
                "accent_color": "#D1FAE5",
                "is_featured": True,
                "priority": 10,
                "max_uses": 25,
                "is_paid_service": True,
                "service_price": 2.00,
                "is_time_based_pricing": False
            },
            {
                "title": "Vente Flash - Riz Jollof",
                "description": "Offre limitée dans le temps pour notre riz jollof traditionnel",
                "short_description": "Riz jollof avec poulet et légumes",
                "promotion_type": PromotionType.FLASH_SALE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 18.00,
                "discount_amount": 5.00,
                "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#DC2626",
                "text_color": "#FFFFFF",
                "accent_color": "#FEE2E2",
                "is_featured": False,
                "priority": 5,
                "max_uses": 20,
                "is_paid_service": False,
                "is_time_based_pricing": True,
                "hourly_rate": 2.50,
                "pricing_unit": "hour"
            },
            {
                "title": "Promotion Premium - Service VIP",
                "description": "Service premium avec prix basé sur le temps",
                "short_description": "Service VIP avec facturation horaire",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 50.00,
                "discount_percentage": 10.0,
                "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#7C2D12",
                "text_color": "#FFFFFF",
                "accent_color": "#FED7AA",
                "is_featured": True,
                "priority": 10,
                "max_uses": 10,
                "is_paid_service": True,
                "service_price": 5.00,
                "is_time_based_pricing": True,
                "hourly_rate": 12.00,
                "pricing_unit": "hour"
            }
        ]
        
        # Créer les promotions
        created_count = 0
        for promo_data in promotions_data:
            promotion = Promotion(**promo_data)
            db.add(promotion)
            created_count += 1
        
        # Sauvegarder
        db.commit()
        print(f"✅ {created_count} promotions créées avec succès !")
        
        # Afficher un résumé
        print("\n📊 Résumé des promotions créées :")
        for promo in db.query(Promotion).all():
            print(f"  - {promo.title}: {promo.original_price}€ → {promo.original_price * (1 - promo.discount_percentage/100) if promo.discount_percentage else promo.discounted_price}€")
            if promo.is_time_based_pricing:
                print(f"    ⏰ Prix basé sur le temps: {promo.hourly_rate}€/{promo.pricing_unit}")
            if promo.is_paid_service:
                print(f"    💰 Service payant: {promo.service_price}€")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des promotions: {e}")
        return False

if __name__ == "__main__":
    print("🏪 Création des promotions d'exemple")
    print("=" * 50)
    
    if create_promotions():
        print("\n🎉 Promotions créées avec succès !")
        print("Vous pouvez maintenant tester les endpoints des promotions.")
    else:
        print("\n❌ La création des promotions a échoué.")
        sys.exit(1)



Script simple pour créer des promotions d'exemple
"""

import sys
import os
from datetime import datetime, timedelta
import random

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import enum

# Configuration de la base de données
DATABASE_URL = "postgresql://postgres:password@localhost:5432/afrodine?client_encoding=utf8"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Enums
class PromotionType(str, enum.Enum):
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    BUY_ONE_GET_ONE = "buy_one_get_one"
    COMBO = "combo"
    FLASH_SALE = "flash_sale"
    SEASONAL = "seasonal"

class PromotionStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

# Modèle Promotion simplifié
class Promotion(Base):
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True, index=True)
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
    start_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Limites
    max_uses = Column(Integer, nullable=True)
    current_uses = Column(Integer, default=0)
    min_order_amount = Column(Float, nullable=True)
    
    # Priorité
    priority = Column(Integer, default=0)
    is_featured = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

def create_promotions():
    """Crée des promotions d'exemple"""
    
    try:
        # Créer la table
        print("🔄 Création de la table promotions...")
        Base.metadata.create_all(bind=engine)
        print("✅ Table promotions créée !")
        
        # Créer une session
        db = SessionLocal()
        
        # Données de promotions d'exemple
        promotions_data = [
            {
                "title": "Poulet Braisé -25%",
                "description": "Dégustez notre poulet braisé traditionnel avec une réduction exceptionnelle",
                "short_description": "Poulet mariné aux épices traditionnelles avec accompagnement",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 24.00,
                "discount_percentage": 25.0,
                "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#10B981",
                "text_color": "#FFFFFF",
                "accent_color": "#FEF3C7",
                "is_featured": True,
                "priority": 10,
                "max_uses": 50,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Beignets de Banane -30%",
                "description": "Nos délicieux beignets de banane plantain avec sauce caramel",
                "short_description": "Beignets moelleux à la banane plantain avec sauce caramel",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 8.50,
                "discount_percentage": 30.0,
                "image_url": "https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#EA580C",
                "text_color": "#FFFFFF",
                "accent_color": "#FED7AA",
                "is_featured": True,
                "priority": 9,
                "max_uses": 30,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Bissap Frais -20%",
                "description": "Boisson rafraîchissante à base d'hibiscus et gingembre",
                "short_description": "Boisson rafraîchissante à base d'hibiscus et gingembre",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 5.00,
                "discount_percentage": 20.0,
                "image_url": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#7C3AED",
                "text_color": "#FFFFFF",
                "accent_color": "#E9D5FF",
                "is_featured": True,
                "priority": 8,
                "max_uses": 100,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Menu Complet Africain",
                "description": "Dégustez notre sélection de plats traditionnels africains avec une réduction exceptionnelle",
                "short_description": "Menu complet avec poulet, riz, légumes et boisson",
                "promotion_type": PromotionType.COMBO,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 38.00,
                "discounted_price": 28.00,
                "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#059669",
                "text_color": "#FFFFFF",
                "accent_color": "#D1FAE5",
                "is_featured": True,
                "priority": 10,
                "max_uses": 25,
                "is_paid_service": True,
                "service_price": 2.00,
                "is_time_based_pricing": False
            },
            {
                "title": "Vente Flash - Riz Jollof",
                "description": "Offre limitée dans le temps pour notre riz jollof traditionnel",
                "short_description": "Riz jollof avec poulet et légumes",
                "promotion_type": PromotionType.FLASH_SALE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 18.00,
                "discount_amount": 5.00,
                "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#DC2626",
                "text_color": "#FFFFFF",
                "accent_color": "#FEE2E2",
                "is_featured": False,
                "priority": 5,
                "max_uses": 20,
                "is_paid_service": False,
                "is_time_based_pricing": True,
                "hourly_rate": 2.50,
                "pricing_unit": "hour"
            },
            {
                "title": "Promotion Premium - Service VIP",
                "description": "Service premium avec prix basé sur le temps",
                "short_description": "Service VIP avec facturation horaire",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
                "restaurant_id": 1,
                "original_price": 50.00,
                "discount_percentage": 10.0,
                "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#7C2D12",
                "text_color": "#FFFFFF",
                "accent_color": "#FED7AA",
                "is_featured": True,
                "priority": 10,
                "max_uses": 10,
                "is_paid_service": True,
                "service_price": 5.00,
                "is_time_based_pricing": True,
                "hourly_rate": 12.00,
                "pricing_unit": "hour"
            }
        ]
        
        # Créer les promotions
        created_count = 0
        for promo_data in promotions_data:
            promotion = Promotion(**promo_data)
            db.add(promotion)
            created_count += 1
        
        # Sauvegarder
        db.commit()
        print(f"✅ {created_count} promotions créées avec succès !")
        
        # Afficher un résumé
        print("\n📊 Résumé des promotions créées :")
        for promo in db.query(Promotion).all():
            print(f"  - {promo.title}: {promo.original_price}€ → {promo.original_price * (1 - promo.discount_percentage/100) if promo.discount_percentage else promo.discounted_price}€")
            if promo.is_time_based_pricing:
                print(f"    ⏰ Prix basé sur le temps: {promo.hourly_rate}€/{promo.pricing_unit}")
            if promo.is_paid_service:
                print(f"    💰 Service payant: {promo.service_price}€")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des promotions: {e}")
        return False

if __name__ == "__main__":
    print("🏪 Création des promotions d'exemple")
    print("=" * 50)
    
    if create_promotions():
        print("\n🎉 Promotions créées avec succès !")
        print("Vous pouvez maintenant tester les endpoints des promotions.")
    else:
        print("\n❌ La création des promotions a échoué.")
        sys.exit(1)


