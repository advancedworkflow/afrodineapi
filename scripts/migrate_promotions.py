#!/usr/bin/env python3
"""
Script de migration pour ajouter les nouvelles colonnes de prix basé sur le temps
"""

import sys
import os
from sqlalchemy import text

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import engine

def migrate_promotions_table():
    """Ajoute les nouvelles colonnes pour le prix basé sur le temps"""
    
    try:
        with engine.connect() as conn:
            # Vérifier si la table promotions existe (PostgreSQL)
            result = conn.execute(text("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' AND table_name = 'promotions'
            """))
            
            if not result.fetchone():
                print("❌ La table 'promotions' n'existe pas.")
                print("Exécutez d'abord le script de création des modèles.")
                return False
            
            # Vérifier si les nouvelles colonnes existent déjà (PostgreSQL)
            result = conn.execute(text("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'promotions' AND table_schema = 'public'
            """))
            columns = [row[0] for row in result.fetchall()]
            
            new_columns = [
                ("hourly_rate", "FLOAT DEFAULT 0.0"),
                ("is_time_based_pricing", "BOOLEAN DEFAULT FALSE"),
                ("pricing_unit", "VARCHAR(10) DEFAULT 'hour'")
            ]
            
            columns_to_add = []
            for col_name, col_type in new_columns:
                if col_name not in columns:
                    columns_to_add.append(f"ADD COLUMN {col_name} {col_type}")
            
            if not columns_to_add:
                print("✅ Toutes les colonnes existent déjà.")
                return True
            
            # Ajouter les nouvelles colonnes
            for column_sql in columns_to_add:
                try:
                    conn.execute(text(f"ALTER TABLE promotions {column_sql}"))
                    print(f"✅ Colonne ajoutée: {column_sql}")
                except Exception as e:
                    print(f"❌ Erreur lors de l'ajout de la colonne {column_sql}: {e}")
                    return False
            
            conn.commit()
            print("✅ Migration terminée avec succès !")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de la migration: {e}")
        return False

def verify_migration():
    """Vérifie que la migration s'est bien passée"""
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'promotions' AND table_schema = 'public'
            """))
            columns = [row[0] for row in result.fetchall()]
            
            required_columns = [
                "hourly_rate",
                "is_time_based_pricing", 
                "pricing_unit"
            ]
            
            missing_columns = [col for col in required_columns if col not in columns]
            
            if missing_columns:
                print(f"❌ Colonnes manquantes: {missing_columns}")
                return False
            else:
                print("✅ Toutes les colonnes requises sont présentes")
                return True
                
    except Exception as e:
        print(f"❌ Erreur lors de la vérification: {e}")
        return False

if __name__ == "__main__":
    print("🔄 Migration de la table promotions...")
    
    if migrate_promotions_table():
        print("\n🔍 Vérification de la migration...")
        if verify_migration():
            print("\n✅ Migration réussie !")
            print("Vous pouvez maintenant exécuter le script de création des promotions.")
        else:
            print("\n❌ La migration a échoué.")
            sys.exit(1)
    else:
        print("\n❌ La migration a échoué.")
        sys.exit(1)



Script de migration pour ajouter les nouvelles colonnes de prix basé sur le temps
"""

import sys
import os
from sqlalchemy import text

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import engine

def migrate_promotions_table():
    """Ajoute les nouvelles colonnes pour le prix basé sur le temps"""
    
    try:
        with engine.connect() as conn:
            # Vérifier si la table promotions existe (PostgreSQL)
            result = conn.execute(text("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' AND table_name = 'promotions'
            """))
            
            if not result.fetchone():
                print("❌ La table 'promotions' n'existe pas.")
                print("Exécutez d'abord le script de création des modèles.")
                return False
            
            # Vérifier si les nouvelles colonnes existent déjà (PostgreSQL)
            result = conn.execute(text("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'promotions' AND table_schema = 'public'
            """))
            columns = [row[0] for row in result.fetchall()]
            
            new_columns = [
                ("hourly_rate", "FLOAT DEFAULT 0.0"),
                ("is_time_based_pricing", "BOOLEAN DEFAULT FALSE"),
                ("pricing_unit", "VARCHAR(10) DEFAULT 'hour'")
            ]
            
            columns_to_add = []
            for col_name, col_type in new_columns:
                if col_name not in columns:
                    columns_to_add.append(f"ADD COLUMN {col_name} {col_type}")
            
            if not columns_to_add:
                print("✅ Toutes les colonnes existent déjà.")
                return True
            
            # Ajouter les nouvelles colonnes
            for column_sql in columns_to_add:
                try:
                    conn.execute(text(f"ALTER TABLE promotions {column_sql}"))
                    print(f"✅ Colonne ajoutée: {column_sql}")
                except Exception as e:
                    print(f"❌ Erreur lors de l'ajout de la colonne {column_sql}: {e}")
                    return False
            
            conn.commit()
            print("✅ Migration terminée avec succès !")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de la migration: {e}")
        return False

def verify_migration():
    """Vérifie que la migration s'est bien passée"""
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'promotions' AND table_schema = 'public'
            """))
            columns = [row[0] for row in result.fetchall()]
            
            required_columns = [
                "hourly_rate",
                "is_time_based_pricing", 
                "pricing_unit"
            ]
            
            missing_columns = [col for col in required_columns if col not in columns]
            
            if missing_columns:
                print(f"❌ Colonnes manquantes: {missing_columns}")
                return False
            else:
                print("✅ Toutes les colonnes requises sont présentes")
                return True
                
    except Exception as e:
        print(f"❌ Erreur lors de la vérification: {e}")
        return False

if __name__ == "__main__":
    print("🔄 Migration de la table promotions...")
    
    if migrate_promotions_table():
        print("\n🔍 Vérification de la migration...")
        if verify_migration():
            print("\n✅ Migration réussie !")
            print("Vous pouvez maintenant exécuter le script de création des promotions.")
        else:
            print("\n❌ La migration a échoué.")
            sys.exit(1)
    else:
        print("\n❌ La migration a échoué.")
        sys.exit(1)


