#!/usr/bin/env python3
"""
Script pour créer des promotions d'exemple dans la base de données
"""

import sys
import os
from datetime import datetime, timedelta
import random

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from db.database import SessionLocal, engine
from models.promotion import Promotion, PromotionType, PromotionStatus
from models.restaurant import Restaurant
from models.dish import Dish
from models.base import Base

def create_promotions():
    """Crée des promotions d'exemple pour les restaurants"""
    
    # Créer les tables si elles n'existent pas
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Récupérer les restaurants existants
        restaurants = db.query(Restaurant).all()
        if not restaurants:
            print("❌ Aucun restaurant trouvé. Créez d'abord des restaurants.")
            return
        
        # Récupérer quelques plats
        dishes = db.query(Dish).limit(10).all()
        
        # Données de promotions d'exemple
        promotions_data = [
            {
                "title": "Poulet Braisé -25%",
                "description": "Dégustez notre poulet braisé traditionnel avec une réduction exceptionnelle",
                "short_description": "Poulet mariné aux épices traditionnelles avec accompagnement",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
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
                "title": "Pack Boissons Africaines",
                "description": "Découvrez nos boissons traditionnelles authentiques",
                "short_description": "Pack de 4 boissons traditionnelles",
                "promotion_type": PromotionType.COMBO,
                "status": PromotionStatus.ACTIVE,
                "original_price": 22.00,
                "discounted_price": 15.00,
                "image_url": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#D97706",
                "text_color": "#FFFFFF",
                "accent_color": "#FEF3C7",
                "is_featured": True,
                "priority": 7,
                "max_uses": 40,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Vente Flash - Riz Jollof",
                "description": "Offre limitée dans le temps pour notre riz jollof traditionnel",
                "short_description": "Riz jollof avec poulet et légumes",
                "promotion_type": PromotionType.FLASH_SALE,
                "status": PromotionStatus.ACTIVE,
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
                "title": "Achetez 1, Obtenez 1 Gratuit - Desserts",
                "description": "Offre spéciale sur tous nos desserts africains",
                "short_description": "Achetez un dessert, obtenez le second gratuit",
                "promotion_type": PromotionType.BUY_ONE_GET_ONE,
                "status": PromotionStatus.ACTIVE,
                "original_price": 12.00,
                "discounted_price": 12.00,  # Prix pour 2 desserts
                "image_url": "https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#7C2D12",
                "text_color": "#FFFFFF",
                "accent_color": "#FED7AA",
                "is_featured": False,
                "priority": 6,
                "max_uses": 15,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Promotion Saisonnière - Plats Chauds",
                "description": "Profitez de l'hiver avec nos plats chauds traditionnels",
                "short_description": "Plats chauds pour se réchauffer",
                "promotion_type": PromotionType.SEASONAL,
                "status": PromotionStatus.ACTIVE,
                "original_price": 20.00,
                "discount_percentage": 15.0,
                "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#1E40AF",
                "text_color": "#FFFFFF",
                "accent_color": "#DBEAFE",
                "is_featured": False,
                "priority": 4,
                "max_uses": 60,
                "is_paid_service": True,
                "service_price": 1.50,
                "is_time_based_pricing": True,
                "hourly_rate": 1.00,
                "pricing_unit": "day"
            },
            {
                "title": "Réduction Fixe - Salades",
                "description": "3€ de réduction sur toutes nos salades fraîches",
                "short_description": "Salades fraîches avec ingrédients locaux",
                "promotion_type": PromotionType.FIXED_AMOUNT,
                "status": PromotionStatus.ACTIVE,
                "original_price": 15.00,
                "discount_amount": 3.00,
                "image_url": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#16A34A",
                "text_color": "#FFFFFF",
                "accent_color": "#DCFCE7",
                "is_featured": False,
                "priority": 3,
                "max_uses": 80,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Promotion Premium - Service VIP",
                "description": "Service premium avec prix basé sur le temps",
                "short_description": "Service VIP avec facturation horaire",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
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
        
        # Créer les promotions pour chaque restaurant
        created_count = 0
        for restaurant in restaurants:
            print(f"🏪 Création des promotions pour {restaurant.name}...")
            
            # Sélectionner aléatoirement 3-5 promotions par restaurant
            selected_promotions = random.sample(promotions_data, random.randint(3, 5))
            
            for promo_data in selected_promotions:
                # Assigner un plat aléatoire si disponible
                dish_id = None
                if dishes:
                    dish_id = random.choice(dishes).id
                
                # Créer la promotion
                promotion = Promotion(
                    title=promo_data["title"],
                    description=promo_data["description"],
                    short_description=promo_data["short_description"],
                    promotion_type=promo_data["promotion_type"],
                    status=promo_data["status"],
                    restaurant_id=restaurant.id,
                    dish_id=dish_id,
                    original_price=promo_data["original_price"],
                    discount_percentage=promo_data.get("discount_percentage"),
                    discount_amount=promo_data.get("discount_amount"),
                    discounted_price=promo_data.get("discounted_price"),
                    image_url=promo_data["image_url"],
                    background_color=promo_data["background_color"],
                    text_color=promo_data["text_color"],
                    accent_color=promo_data["accent_color"],
                    start_date=datetime.utcnow() - timedelta(days=random.randint(0, 7)),
                    end_date=datetime.utcnow() + timedelta(days=random.randint(7, 30)),
                    max_uses=promo_data["max_uses"],
                    current_uses=random.randint(0, promo_data["max_uses"] // 2),
                    priority=promo_data["priority"],
                    is_featured=promo_data["is_featured"],
                    is_paid_service=promo_data["is_paid_service"],
                    service_price=promo_data.get("service_price", 0.0),
                    is_time_based_pricing=promo_data["is_time_based_pricing"],
                    hourly_rate=promo_data.get("hourly_rate", 0.0),
                    pricing_unit=promo_data.get("pricing_unit", "hour")
                )
                
                db.add(promotion)
                created_count += 1
        
        # Sauvegarder en base
        db.commit()
        
        print(f"✅ {created_count} promotions créées avec succès !")
        
        # Afficher un résumé
        print("\n📊 Résumé des promotions créées :")
        for restaurant in restaurants:
            restaurant_promotions = db.query(Promotion).filter(Promotion.restaurant_id == restaurant.id).count()
            print(f"  - {restaurant.name}: {restaurant_promotions} promotions")
        
        # Afficher les statistiques par type
        print("\n📈 Répartition par type :")
        for promo_type in PromotionType:
            count = db.query(Promotion).filter(Promotion.promotion_type == promo_type).count()
            print(f"  - {promo_type.value}: {count} promotions")
        
        # Afficher les promotions avec prix basé sur le temps
        time_based_count = db.query(Promotion).filter(Promotion.is_time_based_pricing == True).count()
        print(f"\n⏰ Promotions avec prix basé sur le temps: {time_based_count}")
        
        # Afficher les promotions payantes
        paid_count = db.query(Promotion).filter(Promotion.is_paid_service == True).count()
        print(f"💰 Promotions payantes: {paid_count}")
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des promotions: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def show_promotions():
    """Affiche les promotions existantes"""
    db = SessionLocal()
    
    try:
        promotions = db.query(Promotion).all()
        
        if not promotions:
            print("❌ Aucune promotion trouvée.")
            return
        
        print(f"\n📋 {len(promotions)} promotions trouvées :")
        print("-" * 80)
        
        for promo in promotions:
            restaurant = db.query(Restaurant).filter(Restaurant.id == promo.restaurant_id).first()
            restaurant_name = restaurant.name if restaurant else "Restaurant inconnu"
            
            print(f"🏷️  {promo.title}")
            print(f"   Restaurant: {restaurant_name}")
            print(f"   Type: {promo.promotion_type.value}")
            print(f"   Statut: {promo.status.value}")
            print(f"   Prix: {promo.original_price}€ → {promo.calculate_discount(promo.original_price):.2f}€")
            
            if promo.is_paid_service and promo.service_price:
                print(f"   Frais de service: {promo.service_price}€")
            
            if promo.is_time_based_pricing and promo.hourly_rate:
                time_price = promo.calculate_time_based_price()
                print(f"   Prix temps: {time_price:.2f}€ ({promo.get_pricing_rate_display()})")
            
            print(f"   Total: {promo.get_total_price():.2f}€")
            print(f"   Utilisations: {promo.current_uses}/{promo.max_uses if promo.max_uses else '∞'}")
            print("-" * 80)
            
    except Exception as e:
        print(f"❌ Erreur lors de l'affichage des promotions: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Gestion des promotions")
    parser.add_argument("--create", action="store_true", help="Créer des promotions d'exemple")
    parser.add_argument("--show", action="store_true", help="Afficher les promotions existantes")
    
    args = parser.parse_args()
    
    if args.create:
        create_promotions()
    elif args.show:
        show_promotions()
    else:
        print("Usage: python create_promotions.py --create ou --show")
        print("  --create: Créer des promotions d'exemple")
        print("  --show: Afficher les promotions existantes")



Script pour créer des promotions d'exemple dans la base de données
"""

import sys
import os
from datetime import datetime, timedelta
import random

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from db.database import SessionLocal, engine
from models.promotion import Promotion, PromotionType, PromotionStatus
from models.restaurant import Restaurant
from models.dish import Dish
from models.base import Base

def create_promotions():
    """Crée des promotions d'exemple pour les restaurants"""
    
    # Créer les tables si elles n'existent pas
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Récupérer les restaurants existants
        restaurants = db.query(Restaurant).all()
        if not restaurants:
            print("❌ Aucun restaurant trouvé. Créez d'abord des restaurants.")
            return
        
        # Récupérer quelques plats
        dishes = db.query(Dish).limit(10).all()
        
        # Données de promotions d'exemple
        promotions_data = [
            {
                "title": "Poulet Braisé -25%",
                "description": "Dégustez notre poulet braisé traditionnel avec une réduction exceptionnelle",
                "short_description": "Poulet mariné aux épices traditionnelles avec accompagnement",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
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
                "title": "Pack Boissons Africaines",
                "description": "Découvrez nos boissons traditionnelles authentiques",
                "short_description": "Pack de 4 boissons traditionnelles",
                "promotion_type": PromotionType.COMBO,
                "status": PromotionStatus.ACTIVE,
                "original_price": 22.00,
                "discounted_price": 15.00,
                "image_url": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#D97706",
                "text_color": "#FFFFFF",
                "accent_color": "#FEF3C7",
                "is_featured": True,
                "priority": 7,
                "max_uses": 40,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Vente Flash - Riz Jollof",
                "description": "Offre limitée dans le temps pour notre riz jollof traditionnel",
                "short_description": "Riz jollof avec poulet et légumes",
                "promotion_type": PromotionType.FLASH_SALE,
                "status": PromotionStatus.ACTIVE,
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
                "title": "Achetez 1, Obtenez 1 Gratuit - Desserts",
                "description": "Offre spéciale sur tous nos desserts africains",
                "short_description": "Achetez un dessert, obtenez le second gratuit",
                "promotion_type": PromotionType.BUY_ONE_GET_ONE,
                "status": PromotionStatus.ACTIVE,
                "original_price": 12.00,
                "discounted_price": 12.00,  # Prix pour 2 desserts
                "image_url": "https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#7C2D12",
                "text_color": "#FFFFFF",
                "accent_color": "#FED7AA",
                "is_featured": False,
                "priority": 6,
                "max_uses": 15,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Promotion Saisonnière - Plats Chauds",
                "description": "Profitez de l'hiver avec nos plats chauds traditionnels",
                "short_description": "Plats chauds pour se réchauffer",
                "promotion_type": PromotionType.SEASONAL,
                "status": PromotionStatus.ACTIVE,
                "original_price": 20.00,
                "discount_percentage": 15.0,
                "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#1E40AF",
                "text_color": "#FFFFFF",
                "accent_color": "#DBEAFE",
                "is_featured": False,
                "priority": 4,
                "max_uses": 60,
                "is_paid_service": True,
                "service_price": 1.50,
                "is_time_based_pricing": True,
                "hourly_rate": 1.00,
                "pricing_unit": "day"
            },
            {
                "title": "Réduction Fixe - Salades",
                "description": "3€ de réduction sur toutes nos salades fraîches",
                "short_description": "Salades fraîches avec ingrédients locaux",
                "promotion_type": PromotionType.FIXED_AMOUNT,
                "status": PromotionStatus.ACTIVE,
                "original_price": 15.00,
                "discount_amount": 3.00,
                "image_url": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=600&h=400&q=80",
                "background_color": "#16A34A",
                "text_color": "#FFFFFF",
                "accent_color": "#DCFCE7",
                "is_featured": False,
                "priority": 3,
                "max_uses": 80,
                "is_paid_service": False,
                "is_time_based_pricing": False
            },
            {
                "title": "Promotion Premium - Service VIP",
                "description": "Service premium avec prix basé sur le temps",
                "short_description": "Service VIP avec facturation horaire",
                "promotion_type": PromotionType.PERCENTAGE,
                "status": PromotionStatus.ACTIVE,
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
        
        # Créer les promotions pour chaque restaurant
        created_count = 0
        for restaurant in restaurants:
            print(f"🏪 Création des promotions pour {restaurant.name}...")
            
            # Sélectionner aléatoirement 3-5 promotions par restaurant
            selected_promotions = random.sample(promotions_data, random.randint(3, 5))
            
            for promo_data in selected_promotions:
                # Assigner un plat aléatoire si disponible
                dish_id = None
                if dishes:
                    dish_id = random.choice(dishes).id
                
                # Créer la promotion
                promotion = Promotion(
                    title=promo_data["title"],
                    description=promo_data["description"],
                    short_description=promo_data["short_description"],
                    promotion_type=promo_data["promotion_type"],
                    status=promo_data["status"],
                    restaurant_id=restaurant.id,
                    dish_id=dish_id,
                    original_price=promo_data["original_price"],
                    discount_percentage=promo_data.get("discount_percentage"),
                    discount_amount=promo_data.get("discount_amount"),
                    discounted_price=promo_data.get("discounted_price"),
                    image_url=promo_data["image_url"],
                    background_color=promo_data["background_color"],
                    text_color=promo_data["text_color"],
                    accent_color=promo_data["accent_color"],
                    start_date=datetime.utcnow() - timedelta(days=random.randint(0, 7)),
                    end_date=datetime.utcnow() + timedelta(days=random.randint(7, 30)),
                    max_uses=promo_data["max_uses"],
                    current_uses=random.randint(0, promo_data["max_uses"] // 2),
                    priority=promo_data["priority"],
                    is_featured=promo_data["is_featured"],
                    is_paid_service=promo_data["is_paid_service"],
                    service_price=promo_data.get("service_price", 0.0),
                    is_time_based_pricing=promo_data["is_time_based_pricing"],
                    hourly_rate=promo_data.get("hourly_rate", 0.0),
                    pricing_unit=promo_data.get("pricing_unit", "hour")
                )
                
                db.add(promotion)
                created_count += 1
        
        # Sauvegarder en base
        db.commit()
        
        print(f"✅ {created_count} promotions créées avec succès !")
        
        # Afficher un résumé
        print("\n📊 Résumé des promotions créées :")
        for restaurant in restaurants:
            restaurant_promotions = db.query(Promotion).filter(Promotion.restaurant_id == restaurant.id).count()
            print(f"  - {restaurant.name}: {restaurant_promotions} promotions")
        
        # Afficher les statistiques par type
        print("\n📈 Répartition par type :")
        for promo_type in PromotionType:
            count = db.query(Promotion).filter(Promotion.promotion_type == promo_type).count()
            print(f"  - {promo_type.value}: {count} promotions")
        
        # Afficher les promotions avec prix basé sur le temps
        time_based_count = db.query(Promotion).filter(Promotion.is_time_based_pricing == True).count()
        print(f"\n⏰ Promotions avec prix basé sur le temps: {time_based_count}")
        
        # Afficher les promotions payantes
        paid_count = db.query(Promotion).filter(Promotion.is_paid_service == True).count()
        print(f"💰 Promotions payantes: {paid_count}")
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des promotions: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def show_promotions():
    """Affiche les promotions existantes"""
    db = SessionLocal()
    
    try:
        promotions = db.query(Promotion).all()
        
        if not promotions:
            print("❌ Aucune promotion trouvée.")
            return
        
        print(f"\n📋 {len(promotions)} promotions trouvées :")
        print("-" * 80)
        
        for promo in promotions:
            restaurant = db.query(Restaurant).filter(Restaurant.id == promo.restaurant_id).first()
            restaurant_name = restaurant.name if restaurant else "Restaurant inconnu"
            
            print(f"🏷️  {promo.title}")
            print(f"   Restaurant: {restaurant_name}")
            print(f"   Type: {promo.promotion_type.value}")
            print(f"   Statut: {promo.status.value}")
            print(f"   Prix: {promo.original_price}€ → {promo.calculate_discount(promo.original_price):.2f}€")
            
            if promo.is_paid_service and promo.service_price:
                print(f"   Frais de service: {promo.service_price}€")
            
            if promo.is_time_based_pricing and promo.hourly_rate:
                time_price = promo.calculate_time_based_price()
                print(f"   Prix temps: {time_price:.2f}€ ({promo.get_pricing_rate_display()})")
            
            print(f"   Total: {promo.get_total_price():.2f}€")
            print(f"   Utilisations: {promo.current_uses}/{promo.max_uses if promo.max_uses else '∞'}")
            print("-" * 80)
            
    except Exception as e:
        print(f"❌ Erreur lors de l'affichage des promotions: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Gestion des promotions")
    parser.add_argument("--create", action="store_true", help="Créer des promotions d'exemple")
    parser.add_argument("--show", action="store_true", help="Afficher les promotions existantes")
    
    args = parser.parse_args()
    
    if args.create:
        create_promotions()
    elif args.show:
        show_promotions()
    else:
        print("Usage: python create_promotions.py --create ou --show")
        print("  --create: Créer des promotions d'exemple")
        print("  --show: Afficher les promotions existantes")


