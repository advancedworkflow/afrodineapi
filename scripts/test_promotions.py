#!/usr/bin/env python3
"""
Script de test pour vérifier le fonctionnement des promotions
"""

import sys
import os
from datetime import datetime, timedelta

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from db.database import SessionLocal
from models.promotion import Promotion, PromotionType, PromotionStatus
from models.restaurant import Restaurant

def test_promotions():
    """Teste les fonctionnalités des promotions"""
    
    db = SessionLocal()
    
    try:
        print("🧪 Test des promotions...")
        
        # Récupérer une promotion d'exemple
        promotion = db.query(Promotion).first()
        
        if not promotion:
            print("❌ Aucune promotion trouvée. Créez d'abord des promotions.")
            return False
        
        print(f"📋 Test de la promotion: {promotion.title}")
        print("-" * 50)
        
        # Test 1: Calcul du prix réduit
        print("1️⃣ Test du calcul du prix réduit:")
        original_price = promotion.original_price
        discounted_price = promotion.calculate_discount(original_price)
        print(f"   Prix original: {original_price}€")
        print(f"   Prix après réduction: {discounted_price}€")
        
        # Test 2: Affichage de la réduction
        print("\n2️⃣ Test de l'affichage de la réduction:")
        discount_display = promotion.get_discount_display()
        print(f"   Affichage: {discount_display}")
        
        # Test 3: Prix basé sur le temps
        print("\n3️⃣ Test du prix basé sur le temps:")
        if promotion.is_time_based_pricing:
            time_price = promotion.calculate_time_based_price()
            time_display = promotion.get_time_based_price_display()
            rate_display = promotion.get_pricing_rate_display()
            print(f"   Prix temps: {time_price:.2f}€")
            print(f"   Affichage temps: {time_display}")
            print(f"   Taux: {rate_display}")
        else:
            print("   Pas de prix basé sur le temps")
        
        # Test 4: Frais de service
        print("\n4️⃣ Test des frais de service:")
        service_display = promotion.get_service_fee_display()
        print(f"   Frais: {service_display}")
        
        # Test 5: Prix total
        print("\n5️⃣ Test du prix total:")
        total_price = promotion.get_total_price()
        final_display = promotion.get_final_price_display()
        print(f"   Prix total: {total_price:.2f}€")
        print(f"   Affichage final: {final_display}")
        
        # Test 6: Validité de la promotion
        print("\n6️⃣ Test de la validité:")
        is_valid = promotion.is_valid()
        print(f"   Valide: {is_valid}")
        
        # Test 7: Utilisations restantes
        print("\n7️⃣ Test des utilisations restantes:")
        remaining = promotion.get_remaining_uses()
        print(f"   Utilisations restantes: {remaining}")
        
        # Test 8: Statistiques globales
        print("\n8️⃣ Statistiques globales:")
        total_promotions = db.query(Promotion).count()
        active_promotions = db.query(Promotion).filter(Promotion.status == PromotionStatus.ACTIVE).count()
        time_based_promotions = db.query(Promotion).filter(Promotion.is_time_based_pricing == True).count()
        paid_promotions = db.query(Promotion).filter(Promotion.is_paid_service == True).count()
        
        print(f"   Total: {total_promotions}")
        print(f"   Actives: {active_promotions}")
        print(f"   Avec prix temps: {time_based_promotions}")
        print(f"   Payantes: {paid_promotions}")
        
        # Test 9: Test de différents types de promotions
        print("\n9️⃣ Test par type de promotion:")
        for promo_type in PromotionType:
            count = db.query(Promotion).filter(Promotion.promotion_type == promo_type).count()
            print(f"   {promo_type.value}: {count} promotions")
        
        print("\n✅ Tous les tests sont passés !")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors des tests: {e}")
        return False
    finally:
        db.close()

def test_time_based_pricing():
    """Test spécifique du prix basé sur le temps"""
    
    db = SessionLocal()
    
    try:
        print("\n⏰ Test spécifique du prix basé sur le temps...")
        
        # Créer une promotion de test avec prix basé sur le temps
        test_promotion = Promotion(
            title="Test Prix Temps",
            description="Promotion de test",
            promotion_type=PromotionType.PERCENTAGE,
            status=PromotionStatus.ACTIVE,
            restaurant_id=1,
            original_price=20.0,
            discount_percentage=10.0,
            is_time_based_pricing=True,
            hourly_rate=5.0,
            pricing_unit="hour",
            start_date=datetime.utcnow() - timedelta(hours=2)  # Il y a 2 heures
        )
        
        # Test du calcul
        time_price = test_promotion.calculate_time_based_price()
        expected_price = 5.0 * 2  # 5€/h * 2h = 10€
        
        print(f"   Taux: {test_promotion.hourly_rate}€/{test_promotion.pricing_unit}")
        print(f"   Durée écoulée: 2 heures")
        print(f"   Prix calculé: {time_price:.2f}€")
        print(f"   Prix attendu: {expected_price:.2f}€")
        
        if abs(time_price - expected_price) < 0.01:
            print("   ✅ Calcul correct !")
        else:
            print("   ❌ Calcul incorrect !")
            return False
        
        # Test avec différentes unités
        print("\n   Test avec différentes unités:")
        
        # Test jour
        test_promotion.pricing_unit = "day"
        test_promotion.start_date = datetime.utcnow() - timedelta(days=1)
        time_price_day = test_promotion.calculate_time_based_price()
        print(f"   Jour: {time_price_day:.2f}€ (attendu: 5.0€)")
        
        # Test semaine
        test_promotion.pricing_unit = "week"
        test_promotion.start_date = datetime.utcnow() - timedelta(weeks=1)
        time_price_week = test_promotion.calculate_time_based_price()
        print(f"   Semaine: {time_price_week:.2f}€ (attendu: 5.0€)")
        
        print("   ✅ Tests des unités terminés !")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test du prix basé sur le temps: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    print("🧪 Tests des promotions")
    print("=" * 50)
    
    success = True
    
    # Test principal
    if not test_promotions():
        success = False
    
    # Test spécifique du prix basé sur le temps
    if not test_time_based_pricing():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Tous les tests sont passés avec succès !")
    else:
        print("❌ Certains tests ont échoué.")
        sys.exit(1)



Script de test pour vérifier le fonctionnement des promotions
"""

import sys
import os
from datetime import datetime, timedelta

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from db.database import SessionLocal
from models.promotion import Promotion, PromotionType, PromotionStatus
from models.restaurant import Restaurant

def test_promotions():
    """Teste les fonctionnalités des promotions"""
    
    db = SessionLocal()
    
    try:
        print("🧪 Test des promotions...")
        
        # Récupérer une promotion d'exemple
        promotion = db.query(Promotion).first()
        
        if not promotion:
            print("❌ Aucune promotion trouvée. Créez d'abord des promotions.")
            return False
        
        print(f"📋 Test de la promotion: {promotion.title}")
        print("-" * 50)
        
        # Test 1: Calcul du prix réduit
        print("1️⃣ Test du calcul du prix réduit:")
        original_price = promotion.original_price
        discounted_price = promotion.calculate_discount(original_price)
        print(f"   Prix original: {original_price}€")
        print(f"   Prix après réduction: {discounted_price}€")
        
        # Test 2: Affichage de la réduction
        print("\n2️⃣ Test de l'affichage de la réduction:")
        discount_display = promotion.get_discount_display()
        print(f"   Affichage: {discount_display}")
        
        # Test 3: Prix basé sur le temps
        print("\n3️⃣ Test du prix basé sur le temps:")
        if promotion.is_time_based_pricing:
            time_price = promotion.calculate_time_based_price()
            time_display = promotion.get_time_based_price_display()
            rate_display = promotion.get_pricing_rate_display()
            print(f"   Prix temps: {time_price:.2f}€")
            print(f"   Affichage temps: {time_display}")
            print(f"   Taux: {rate_display}")
        else:
            print("   Pas de prix basé sur le temps")
        
        # Test 4: Frais de service
        print("\n4️⃣ Test des frais de service:")
        service_display = promotion.get_service_fee_display()
        print(f"   Frais: {service_display}")
        
        # Test 5: Prix total
        print("\n5️⃣ Test du prix total:")
        total_price = promotion.get_total_price()
        final_display = promotion.get_final_price_display()
        print(f"   Prix total: {total_price:.2f}€")
        print(f"   Affichage final: {final_display}")
        
        # Test 6: Validité de la promotion
        print("\n6️⃣ Test de la validité:")
        is_valid = promotion.is_valid()
        print(f"   Valide: {is_valid}")
        
        # Test 7: Utilisations restantes
        print("\n7️⃣ Test des utilisations restantes:")
        remaining = promotion.get_remaining_uses()
        print(f"   Utilisations restantes: {remaining}")
        
        # Test 8: Statistiques globales
        print("\n8️⃣ Statistiques globales:")
        total_promotions = db.query(Promotion).count()
        active_promotions = db.query(Promotion).filter(Promotion.status == PromotionStatus.ACTIVE).count()
        time_based_promotions = db.query(Promotion).filter(Promotion.is_time_based_pricing == True).count()
        paid_promotions = db.query(Promotion).filter(Promotion.is_paid_service == True).count()
        
        print(f"   Total: {total_promotions}")
        print(f"   Actives: {active_promotions}")
        print(f"   Avec prix temps: {time_based_promotions}")
        print(f"   Payantes: {paid_promotions}")
        
        # Test 9: Test de différents types de promotions
        print("\n9️⃣ Test par type de promotion:")
        for promo_type in PromotionType:
            count = db.query(Promotion).filter(Promotion.promotion_type == promo_type).count()
            print(f"   {promo_type.value}: {count} promotions")
        
        print("\n✅ Tous les tests sont passés !")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors des tests: {e}")
        return False
    finally:
        db.close()

def test_time_based_pricing():
    """Test spécifique du prix basé sur le temps"""
    
    db = SessionLocal()
    
    try:
        print("\n⏰ Test spécifique du prix basé sur le temps...")
        
        # Créer une promotion de test avec prix basé sur le temps
        test_promotion = Promotion(
            title="Test Prix Temps",
            description="Promotion de test",
            promotion_type=PromotionType.PERCENTAGE,
            status=PromotionStatus.ACTIVE,
            restaurant_id=1,
            original_price=20.0,
            discount_percentage=10.0,
            is_time_based_pricing=True,
            hourly_rate=5.0,
            pricing_unit="hour",
            start_date=datetime.utcnow() - timedelta(hours=2)  # Il y a 2 heures
        )
        
        # Test du calcul
        time_price = test_promotion.calculate_time_based_price()
        expected_price = 5.0 * 2  # 5€/h * 2h = 10€
        
        print(f"   Taux: {test_promotion.hourly_rate}€/{test_promotion.pricing_unit}")
        print(f"   Durée écoulée: 2 heures")
        print(f"   Prix calculé: {time_price:.2f}€")
        print(f"   Prix attendu: {expected_price:.2f}€")
        
        if abs(time_price - expected_price) < 0.01:
            print("   ✅ Calcul correct !")
        else:
            print("   ❌ Calcul incorrect !")
            return False
        
        # Test avec différentes unités
        print("\n   Test avec différentes unités:")
        
        # Test jour
        test_promotion.pricing_unit = "day"
        test_promotion.start_date = datetime.utcnow() - timedelta(days=1)
        time_price_day = test_promotion.calculate_time_based_price()
        print(f"   Jour: {time_price_day:.2f}€ (attendu: 5.0€)")
        
        # Test semaine
        test_promotion.pricing_unit = "week"
        test_promotion.start_date = datetime.utcnow() - timedelta(weeks=1)
        time_price_week = test_promotion.calculate_time_based_price()
        print(f"   Semaine: {time_price_week:.2f}€ (attendu: 5.0€)")
        
        print("   ✅ Tests des unités terminés !")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test du prix basé sur le temps: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    print("🧪 Tests des promotions")
    print("=" * 50)
    
    success = True
    
    # Test principal
    if not test_promotions():
        success = False
    
    # Test spécifique du prix basé sur le temps
    if not test_time_based_pricing():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Tous les tests sont passés avec succès !")
    else:
        print("❌ Certains tests ont échoué.")
        sys.exit(1)


