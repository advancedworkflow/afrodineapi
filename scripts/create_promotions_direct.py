#!/usr/bin/env python3
"""
Script pour créer des promotions directement dans la base de données
"""

import sys
import os
from datetime import datetime, timedelta

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importer la configuration de base de données existante
from db.database import SessionLocal, engine
from sqlalchemy import text

def create_promotions_table():
    """Crée la table promotions avec SQL direct"""
    
    try:
        with engine.connect() as conn:
            # Créer la table promotions
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS promotions (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    short_description VARCHAR(500),
                    promotion_type VARCHAR(50) NOT NULL DEFAULT 'percentage',
                    status VARCHAR(50) NOT NULL DEFAULT 'draft',
                    dish_id INTEGER,
                    restaurant_id INTEGER NOT NULL,
                    original_price FLOAT NOT NULL,
                    discounted_price FLOAT,
                    discount_percentage FLOAT,
                    discount_amount FLOAT,
                    service_price FLOAT DEFAULT 0.0,
                    is_paid_service BOOLEAN DEFAULT FALSE,
                    hourly_rate FLOAT DEFAULT 0.0,
                    is_time_based_pricing BOOLEAN DEFAULT FALSE,
                    pricing_unit VARCHAR(10) DEFAULT 'hour',
                    image_url VARCHAR(500),
                    banner_image_url VARCHAR(500),
                    background_color VARCHAR(7) DEFAULT '#10B981',
                    text_color VARCHAR(7) DEFAULT '#FFFFFF',
                    accent_color VARCHAR(7) DEFAULT '#FEF3C7',
                    start_date TIMESTAMP NOT NULL DEFAULT NOW(),
                    end_date TIMESTAMP,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW(),
                    max_uses INTEGER,
                    current_uses INTEGER DEFAULT 0,
                    min_order_amount FLOAT,
                    priority INTEGER DEFAULT 0,
                    is_featured BOOLEAN DEFAULT FALSE,
                    is_active BOOLEAN DEFAULT TRUE
                )
            """))
            conn.commit()
            print("✅ Table promotions créée !")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de la création de la table: {e}")
        return False

def insert_promotions():
    """Insère des promotions d'exemple"""
    
    try:
        with engine.connect() as conn:
            # Vérifier si des promotions existent déjà
            result = conn.execute(text("SELECT COUNT(*) FROM promotions"))
            count = result.scalar()
            
            if count > 0:
                print(f"ℹ️ {count} promotions existent déjà. Suppression...")
                conn.execute(text("DELETE FROM promotions"))
                conn.commit()
            
            # Insérer les promotions d'exemple
            promotions = [
                {
                    'title': 'Poulet Braise -25%',
                    'description': 'Degustez notre poulet braise traditionnel avec une reduction exceptionnelle',
                    'short_description': 'Poulet marine aux epices traditionnelles avec accompagnement',
                    'promotion_type': 'percentage',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 24.00,
                    'discount_percentage': 25.0,
                    'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#10B981',
                    'text_color': '#FFFFFF',
                    'accent_color': '#FEF3C7',
                    'is_featured': True,
                    'priority': 10,
                    'max_uses': 50,
                    'is_paid_service': False,
                    'is_time_based_pricing': False
                },
                {
                    'title': 'Beignets de Banane -30%',
                    'description': 'Nos delicieux beignets de banane plantain avec sauce caramel',
                    'short_description': 'Beignets moelleux a la banane plantain avec sauce caramel',
                    'promotion_type': 'percentage',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 8.50,
                    'discount_percentage': 30.0,
                    'image_url': 'https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#EA580C',
                    'text_color': '#FFFFFF',
                    'accent_color': '#FED7AA',
                    'is_featured': True,
                    'priority': 9,
                    'max_uses': 30,
                    'is_paid_service': False,
                    'is_time_based_pricing': False
                },
                {
                    'title': 'Bissap Frais -20%',
                    'description': 'Boisson rafraichissante a base d\'hibiscus et gingembre',
                    'short_description': 'Boisson rafraichissante a base d\'hibiscus et gingembre',
                    'promotion_type': 'percentage',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 5.00,
                    'discount_percentage': 20.0,
                    'image_url': 'https://images.unsplash.com/photo-1556679343-c7306c1976bc?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#7C3AED',
                    'text_color': '#FFFFFF',
                    'accent_color': '#E9D5FF',
                    'is_featured': True,
                    'priority': 8,
                    'max_uses': 100,
                    'is_paid_service': False,
                    'is_time_based_pricing': False
                },
                {
                    'title': 'Menu Complet Africain',
                    'description': 'Degustez notre selection de plats traditionnels africains avec une reduction exceptionnelle',
                    'short_description': 'Menu complet avec poulet, riz, legumes et boisson',
                    'promotion_type': 'combo',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 38.00,
                    'discounted_price': 28.00,
                    'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#059669',
                    'text_color': '#FFFFFF',
                    'accent_color': '#D1FAE5',
                    'is_featured': True,
                    'priority': 10,
                    'max_uses': 25,
                    'is_paid_service': True,
                    'service_price': 2.00,
                    'is_time_based_pricing': False
                },
                {
                    'title': 'Vente Flash - Riz Jollof',
                    'description': 'Offre limitee dans le temps pour notre riz jollof traditionnel',
                    'short_description': 'Riz jollof avec poulet et legumes',
                    'promotion_type': 'flash_sale',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 18.00,
                    'discount_amount': 5.00,
                    'image_url': 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#DC2626',
                    'text_color': '#FFFFFF',
                    'accent_color': '#FEE2E2',
                    'is_featured': False,
                    'priority': 5,
                    'max_uses': 20,
                    'is_paid_service': False,
                    'is_time_based_pricing': True,
                    'hourly_rate': 2.50,
                    'pricing_unit': 'hour'
                },
                {
                    'title': 'Promotion Premium - Service VIP',
                    'description': 'Service premium avec prix base sur le temps',
                    'short_description': 'Service VIP avec facturation horaire',
                    'promotion_type': 'percentage',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 50.00,
                    'discount_percentage': 10.0,
                    'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#7C2D12',
                    'text_color': '#FFFFFF',
                    'accent_color': '#FED7AA',
                    'is_featured': True,
                    'priority': 10,
                    'max_uses': 10,
                    'is_paid_service': True,
                    'service_price': 5.00,
                    'is_time_based_pricing': True,
                    'hourly_rate': 12.00,
                    'pricing_unit': 'hour'
                }
            ]
            
            # Insérer chaque promotion
            for promo in promotions:
                # Ajouter les valeurs par défaut pour les champs manquants
                promo_data = {
                    'discounted_price': promo.get('discounted_price'),
                    'discount_percentage': promo.get('discount_percentage'),
                    'discount_amount': promo.get('discount_amount'),
                    'service_price': promo.get('service_price', 0.0),
                    'hourly_rate': promo.get('hourly_rate', 0.0),
                    'pricing_unit': promo.get('pricing_unit', 'hour'),
                    'is_active': promo.get('is_active', True),
                    **promo
                }
                
                conn.execute(text("""
                    INSERT INTO promotions (
                        title, description, short_description, promotion_type, status,
                        restaurant_id, original_price, discounted_price, discount_percentage, discount_amount,
                        service_price, is_paid_service, hourly_rate, is_time_based_pricing, pricing_unit,
                        image_url, background_color, text_color, accent_color,
                        is_featured, priority, max_uses, is_active
                    ) VALUES (
                        :title, :description, :short_description, :promotion_type, :status,
                        :restaurant_id, :original_price, :discounted_price, :discount_percentage, :discount_amount,
                        :service_price, :is_paid_service, :hourly_rate, :is_time_based_pricing, :pricing_unit,
                        :image_url, :background_color, :text_color, :accent_color,
                        :is_featured, :priority, :max_uses, :is_active
                    )
                """), promo_data)
            
            conn.commit()
            print(f"✅ {len(promotions)} promotions créées avec succès !")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de l'insertion des promotions: {e}")
        return False

def show_promotions():
    """Affiche les promotions créées"""
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT title, original_price, discount_percentage, discounted_price, 
                       discount_amount, service_price, is_time_based_pricing, hourly_rate, pricing_unit
                FROM promotions 
                ORDER BY priority DESC, created_at DESC
            """))
            
            promotions = result.fetchall()
            
            if not promotions:
                print("❌ Aucune promotion trouvée.")
                return
            
            print(f"\n📋 {len(promotions)} promotions trouvées :")
            print("-" * 80)
            
            for promo in promotions:
                title, orig_price, disc_pct, disc_price, disc_amt, serv_price, is_time, hourly, unit = promo
                
                # Calculer le prix final
                if disc_price:
                    final_price = disc_price
                elif disc_pct:
                    final_price = orig_price * (1 - disc_pct / 100)
                elif disc_amt:
                    final_price = orig_price - disc_amt
                else:
                    final_price = orig_price
                
                final_price += serv_price or 0
                
                print(f"🏷️  {title}")
                print(f"   Prix: {orig_price}€ → {final_price:.2f}€")
                
                if disc_pct:
                    print(f"   Réduction: -{disc_pct}%")
                elif disc_amt:
                    print(f"   Réduction: -{disc_amt}€")
                elif disc_price:
                    pct = ((orig_price - disc_price) / orig_price) * 100
                    print(f"   Réduction: -{pct:.0f}%")
                
                if serv_price:
                    print(f"   Service: +{serv_price}€")
                
                if is_time and hourly:
                    print(f"   Prix temps: {hourly}€/{unit}")
                
                print("-" * 80)
                
    except Exception as e:
        print(f"❌ Erreur lors de l'affichage des promotions: {e}")

if __name__ == "__main__":
    print("🏪 Création des promotions d'exemple")
    print("=" * 50)
    
    # Créer la table
    if create_promotions_table():
        # Insérer les promotions
        if insert_promotions():
            # Afficher les promotions
            show_promotions()
            print("\n🎉 Promotions créées avec succès !")
        else:
            print("\n❌ L'insertion des promotions a échoué.")
    else:
        print("\n❌ La création de la table a échoué.")



Script pour créer des promotions directement dans la base de données
"""

import sys
import os
from datetime import datetime, timedelta

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importer la configuration de base de données existante
from db.database import SessionLocal, engine
from sqlalchemy import text

def create_promotions_table():
    """Crée la table promotions avec SQL direct"""
    
    try:
        with engine.connect() as conn:
            # Créer la table promotions
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS promotions (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    short_description VARCHAR(500),
                    promotion_type VARCHAR(50) NOT NULL DEFAULT 'percentage',
                    status VARCHAR(50) NOT NULL DEFAULT 'draft',
                    dish_id INTEGER,
                    restaurant_id INTEGER NOT NULL,
                    original_price FLOAT NOT NULL,
                    discounted_price FLOAT,
                    discount_percentage FLOAT,
                    discount_amount FLOAT,
                    service_price FLOAT DEFAULT 0.0,
                    is_paid_service BOOLEAN DEFAULT FALSE,
                    hourly_rate FLOAT DEFAULT 0.0,
                    is_time_based_pricing BOOLEAN DEFAULT FALSE,
                    pricing_unit VARCHAR(10) DEFAULT 'hour',
                    image_url VARCHAR(500),
                    banner_image_url VARCHAR(500),
                    background_color VARCHAR(7) DEFAULT '#10B981',
                    text_color VARCHAR(7) DEFAULT '#FFFFFF',
                    accent_color VARCHAR(7) DEFAULT '#FEF3C7',
                    start_date TIMESTAMP NOT NULL DEFAULT NOW(),
                    end_date TIMESTAMP,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW(),
                    max_uses INTEGER,
                    current_uses INTEGER DEFAULT 0,
                    min_order_amount FLOAT,
                    priority INTEGER DEFAULT 0,
                    is_featured BOOLEAN DEFAULT FALSE,
                    is_active BOOLEAN DEFAULT TRUE
                )
            """))
            conn.commit()
            print("✅ Table promotions créée !")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de la création de la table: {e}")
        return False

def insert_promotions():
    """Insère des promotions d'exemple"""
    
    try:
        with engine.connect() as conn:
            # Vérifier si des promotions existent déjà
            result = conn.execute(text("SELECT COUNT(*) FROM promotions"))
            count = result.scalar()
            
            if count > 0:
                print(f"ℹ️ {count} promotions existent déjà. Suppression...")
                conn.execute(text("DELETE FROM promotions"))
                conn.commit()
            
            # Insérer les promotions d'exemple
            promotions = [
                {
                    'title': 'Poulet Braise -25%',
                    'description': 'Degustez notre poulet braise traditionnel avec une reduction exceptionnelle',
                    'short_description': 'Poulet marine aux epices traditionnelles avec accompagnement',
                    'promotion_type': 'percentage',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 24.00,
                    'discount_percentage': 25.0,
                    'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#10B981',
                    'text_color': '#FFFFFF',
                    'accent_color': '#FEF3C7',
                    'is_featured': True,
                    'priority': 10,
                    'max_uses': 50,
                    'is_paid_service': False,
                    'is_time_based_pricing': False
                },
                {
                    'title': 'Beignets de Banane -30%',
                    'description': 'Nos delicieux beignets de banane plantain avec sauce caramel',
                    'short_description': 'Beignets moelleux a la banane plantain avec sauce caramel',
                    'promotion_type': 'percentage',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 8.50,
                    'discount_percentage': 30.0,
                    'image_url': 'https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#EA580C',
                    'text_color': '#FFFFFF',
                    'accent_color': '#FED7AA',
                    'is_featured': True,
                    'priority': 9,
                    'max_uses': 30,
                    'is_paid_service': False,
                    'is_time_based_pricing': False
                },
                {
                    'title': 'Bissap Frais -20%',
                    'description': 'Boisson rafraichissante a base d\'hibiscus et gingembre',
                    'short_description': 'Boisson rafraichissante a base d\'hibiscus et gingembre',
                    'promotion_type': 'percentage',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 5.00,
                    'discount_percentage': 20.0,
                    'image_url': 'https://images.unsplash.com/photo-1556679343-c7306c1976bc?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#7C3AED',
                    'text_color': '#FFFFFF',
                    'accent_color': '#E9D5FF',
                    'is_featured': True,
                    'priority': 8,
                    'max_uses': 100,
                    'is_paid_service': False,
                    'is_time_based_pricing': False
                },
                {
                    'title': 'Menu Complet Africain',
                    'description': 'Degustez notre selection de plats traditionnels africains avec une reduction exceptionnelle',
                    'short_description': 'Menu complet avec poulet, riz, legumes et boisson',
                    'promotion_type': 'combo',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 38.00,
                    'discounted_price': 28.00,
                    'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#059669',
                    'text_color': '#FFFFFF',
                    'accent_color': '#D1FAE5',
                    'is_featured': True,
                    'priority': 10,
                    'max_uses': 25,
                    'is_paid_service': True,
                    'service_price': 2.00,
                    'is_time_based_pricing': False
                },
                {
                    'title': 'Vente Flash - Riz Jollof',
                    'description': 'Offre limitee dans le temps pour notre riz jollof traditionnel',
                    'short_description': 'Riz jollof avec poulet et legumes',
                    'promotion_type': 'flash_sale',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 18.00,
                    'discount_amount': 5.00,
                    'image_url': 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#DC2626',
                    'text_color': '#FFFFFF',
                    'accent_color': '#FEE2E2',
                    'is_featured': False,
                    'priority': 5,
                    'max_uses': 20,
                    'is_paid_service': False,
                    'is_time_based_pricing': True,
                    'hourly_rate': 2.50,
                    'pricing_unit': 'hour'
                },
                {
                    'title': 'Promotion Premium - Service VIP',
                    'description': 'Service premium avec prix base sur le temps',
                    'short_description': 'Service VIP avec facturation horaire',
                    'promotion_type': 'percentage',
                    'status': 'active',
                    'restaurant_id': 1,
                    'original_price': 50.00,
                    'discount_percentage': 10.0,
                    'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?auto=format&fit=crop&w=600&h=400&q=80',
                    'background_color': '#7C2D12',
                    'text_color': '#FFFFFF',
                    'accent_color': '#FED7AA',
                    'is_featured': True,
                    'priority': 10,
                    'max_uses': 10,
                    'is_paid_service': True,
                    'service_price': 5.00,
                    'is_time_based_pricing': True,
                    'hourly_rate': 12.00,
                    'pricing_unit': 'hour'
                }
            ]
            
            # Insérer chaque promotion
            for promo in promotions:
                # Ajouter les valeurs par défaut pour les champs manquants
                promo_data = {
                    'discounted_price': promo.get('discounted_price'),
                    'discount_percentage': promo.get('discount_percentage'),
                    'discount_amount': promo.get('discount_amount'),
                    'service_price': promo.get('service_price', 0.0),
                    'hourly_rate': promo.get('hourly_rate', 0.0),
                    'pricing_unit': promo.get('pricing_unit', 'hour'),
                    'is_active': promo.get('is_active', True),
                    **promo
                }
                
                conn.execute(text("""
                    INSERT INTO promotions (
                        title, description, short_description, promotion_type, status,
                        restaurant_id, original_price, discounted_price, discount_percentage, discount_amount,
                        service_price, is_paid_service, hourly_rate, is_time_based_pricing, pricing_unit,
                        image_url, background_color, text_color, accent_color,
                        is_featured, priority, max_uses, is_active
                    ) VALUES (
                        :title, :description, :short_description, :promotion_type, :status,
                        :restaurant_id, :original_price, :discounted_price, :discount_percentage, :discount_amount,
                        :service_price, :is_paid_service, :hourly_rate, :is_time_based_pricing, :pricing_unit,
                        :image_url, :background_color, :text_color, :accent_color,
                        :is_featured, :priority, :max_uses, :is_active
                    )
                """), promo_data)
            
            conn.commit()
            print(f"✅ {len(promotions)} promotions créées avec succès !")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de l'insertion des promotions: {e}")
        return False

def show_promotions():
    """Affiche les promotions créées"""
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT title, original_price, discount_percentage, discounted_price, 
                       discount_amount, service_price, is_time_based_pricing, hourly_rate, pricing_unit
                FROM promotions 
                ORDER BY priority DESC, created_at DESC
            """))
            
            promotions = result.fetchall()
            
            if not promotions:
                print("❌ Aucune promotion trouvée.")
                return
            
            print(f"\n📋 {len(promotions)} promotions trouvées :")
            print("-" * 80)
            
            for promo in promotions:
                title, orig_price, disc_pct, disc_price, disc_amt, serv_price, is_time, hourly, unit = promo
                
                # Calculer le prix final
                if disc_price:
                    final_price = disc_price
                elif disc_pct:
                    final_price = orig_price * (1 - disc_pct / 100)
                elif disc_amt:
                    final_price = orig_price - disc_amt
                else:
                    final_price = orig_price
                
                final_price += serv_price or 0
                
                print(f"🏷️  {title}")
                print(f"   Prix: {orig_price}€ → {final_price:.2f}€")
                
                if disc_pct:
                    print(f"   Réduction: -{disc_pct}%")
                elif disc_amt:
                    print(f"   Réduction: -{disc_amt}€")
                elif disc_price:
                    pct = ((orig_price - disc_price) / orig_price) * 100
                    print(f"   Réduction: -{pct:.0f}%")
                
                if serv_price:
                    print(f"   Service: +{serv_price}€")
                
                if is_time and hourly:
                    print(f"   Prix temps: {hourly}€/{unit}")
                
                print("-" * 80)
                
    except Exception as e:
        print(f"❌ Erreur lors de l'affichage des promotions: {e}")

if __name__ == "__main__":
    print("🏪 Création des promotions d'exemple")
    print("=" * 50)
    
    # Créer la table
    if create_promotions_table():
        # Insérer les promotions
        if insert_promotions():
            # Afficher les promotions
            show_promotions()
            print("\n🎉 Promotions créées avec succès !")
        else:
            print("\n❌ L'insertion des promotions a échoué.")
    else:
        print("\n❌ La création de la table a échoué.")


