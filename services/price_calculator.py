"""
Service de calcul des prix pour le service traiteur
"""

from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from decimal import Decimal
from datetime import datetime, time

from structure.catering_models import CateringService, CateringPackage
from structure.catering_schemas import (
    CateringPriceCalculation,
    CateringPriceBreakdown
)

class CateringPriceCalculator:
    """Calculateur de prix pour les services traiteur"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def calculate_price(self, price_data: CateringPriceCalculation) -> CateringPriceBreakdown:
        """Calculer le prix d'un service ou package traiteur"""
        try:
            base_price = Decimal('0.00')
            price_per_person = Decimal('0.00')
            delivery_fee = Decimal('0.00')
            setup_fee = Decimal('0.00')
            equipment_fee = Decimal('0.00')
            staff_fee = Decimal('0.00')
            additional_services_fee = Decimal('0.00')
            
            # Calculer le prix de base selon le type (service ou package)
            if price_data.service_id:
                service = self.db.query(CateringService).filter(
                    CateringService.id == price_data.service_id
                ).first()
                
                if not service:
                    raise Exception("Service non trouvé")
                
                base_price = service.base_price
                price_per_person = service.price_per_person or Decimal('0.00')
                
                # Frais de livraison
                if price_data.delivery_required and service.delivery_available:
                    delivery_fee = service.delivery_fee
                
                # Frais de mise en place
                if price_data.setup_required and service.setup_available:
                    setup_fee = service.setup_fee
                
                # Frais d'équipement
                if price_data.equipment_required and service.equipment_rental:
                    equipment_fee = service.equipment_fee
                
                # Frais de personnel
                if price_data.staff_required and service.staff_available:
                    staff_hours = price_data.staff_hours or 4  # Par défaut 4 heures
                    staff_fee = service.staff_fee_per_hour * staff_hours
            
            elif price_data.package_id:
                package = self.db.query(CateringPackage).filter(
                    CateringPackage.id == price_data.package_id
                ).first()
                
                if not package:
                    raise Exception("Package non trouvé")
                
                base_price = package.base_price
                price_per_person = package.price_per_person or Decimal('0.00')
            
            else:
                raise Exception("Service ou package requis")
            
            # Calcul du prix par personne
            guest_price = price_per_person * price_data.guest_count
            
            # Calcul du prix total
            subtotal = base_price + guest_price
            services_total = delivery_fee + setup_fee + equipment_fee + staff_fee + additional_services_fee
            total = subtotal + services_total
            
            # Calcul de la TVA (20% en France)
            tva_rate = Decimal('0.20')
            tva_amount = total * tva_rate
            total_with_tva = total + tva_amount
            
            # Calcul de l'acompte (30% par défaut)
            deposit_rate = Decimal('0.30')
            deposit_amount = total_with_tva * deposit_rate
            
            return CateringPriceBreakdown(
                base_price=float(base_price),
                price_per_person=float(price_per_person),
                guest_count=price_data.guest_count,
                guest_price=float(guest_price),
                subtotal=float(subtotal),
                delivery_fee=float(delivery_fee),
                setup_fee=float(setup_fee),
                equipment_fee=float(equipment_fee),
                staff_fee=float(staff_fee),
                additional_services_fee=float(additional_services_fee),
                services_total=float(services_total),
                total=float(total),
                tva_rate=float(tva_rate),
                tva_amount=float(tva_amount),
                total_with_tva=float(total_with_tva),
                deposit_rate=float(deposit_rate),
                deposit_amount=float(deposit_amount),
                currency=price_data.currency or "EUR"
            )
            
        except Exception as e:
            raise Exception(f"Erreur lors du calcul du prix: {str(e)}")
    
    async def calculate_package_price(
        self,
        package_id: int,
        guest_count: int,
        additional_services: Optional[Dict[str, Any]] = None
    ) -> CateringPriceBreakdown:
        """Calculer le prix d'un package avec services additionnels"""
        try:
            package = self.db.query(CateringPackage).filter(
                CateringPackage.id == package_id
            ).first()
            
            if not package:
                raise Exception("Package non trouvé")
            
            # Prix de base du package
            base_price = package.base_price
            price_per_person = package.price_per_person or Decimal('0.00')
            
            # Calcul du prix par personne
            guest_price = price_per_person * guest_count
            subtotal = base_price + guest_price
            
            # Services additionnels
            additional_services_fee = Decimal('0.00')
            if additional_services:
                # Calculer les frais pour chaque service additionnel
                for service_type, service_data in additional_services.items():
                    if service_type == "delivery" and service_data.get("required"):
                        additional_services_fee += Decimal(str(service_data.get("fee", 0)))
                    elif service_type == "setup" and service_data.get("required"):
                        additional_services_fee += Decimal(str(service_data.get("fee", 0)))
                    elif service_type == "equipment" and service_data.get("required"):
                        additional_services_fee += Decimal(str(service_data.get("fee", 0)))
                    elif service_type == "staff" and service_data.get("required"):
                        hours = service_data.get("hours", 4)
                        hourly_rate = Decimal(str(service_data.get("hourly_rate", 50)))
                        additional_services_fee += hourly_rate * hours
            
            total = subtotal + additional_services_fee
            
            # TVA
            tva_rate = Decimal('0.20')
            tva_amount = total * tva_rate
            total_with_tva = total + tva_amount
            
            # Acompte
            deposit_rate = Decimal('0.30')
            deposit_amount = total_with_tva * deposit_rate
            
            return CateringPriceBreakdown(
                base_price=float(base_price),
                price_per_person=float(price_per_person),
                guest_count=guest_count,
                guest_price=float(guest_price),
                subtotal=float(subtotal),
                delivery_fee=0.0,  # Géré dans additional_services_fee
                setup_fee=0.0,     # Géré dans additional_services_fee
                equipment_fee=0.0, # Géré dans additional_services_fee
                staff_fee=0.0,     # Géré dans additional_services_fee
                additional_services_fee=float(additional_services_fee),
                services_total=float(additional_services_fee),
                total=float(total),
                tva_rate=float(tva_rate),
                tva_amount=float(tva_amount),
                total_with_tva=float(total_with_tva),
                deposit_rate=float(deposit_rate),
                deposit_amount=float(deposit_amount),
                currency="EUR"
            )
            
        except Exception as e:
            raise Exception(f"Erreur lors du calcul du prix du package: {str(e)}")
    
    async def calculate_custom_price(
        self,
        base_price: Decimal,
        price_per_person: Decimal,
        guest_count: int,
        services: Dict[str, Any]
    ) -> CateringPriceBreakdown:
        """Calculer un prix personnalisé"""
        try:
            # Prix de base
            guest_price = price_per_person * guest_count
            subtotal = base_price + guest_price
            
            # Services additionnels
            delivery_fee = Decimal(str(services.get("delivery_fee", 0)))
            setup_fee = Decimal(str(services.get("setup_fee", 0)))
            equipment_fee = Decimal(str(services.get("equipment_fee", 0)))
            staff_fee = Decimal(str(services.get("staff_fee", 0)))
            additional_services_fee = Decimal(str(services.get("additional_services_fee", 0)))
            
            services_total = delivery_fee + setup_fee + equipment_fee + staff_fee + additional_services_fee
            total = subtotal + services_total
            
            # TVA
            tva_rate = Decimal('0.20')
            tva_amount = total * tva_rate
            total_with_tva = total + tva_amount
            
            # Acompte
            deposit_rate = Decimal('0.30')
            deposit_amount = total_with_tva * deposit_rate
            
            return CateringPriceBreakdown(
                base_price=float(base_price),
                price_per_person=float(price_per_person),
                guest_count=guest_count,
                guest_price=float(guest_price),
                subtotal=float(subtotal),
                delivery_fee=float(delivery_fee),
                setup_fee=float(setup_fee),
                equipment_fee=float(equipment_fee),
                staff_fee=float(staff_fee),
                additional_services_fee=float(additional_services_fee),
                services_total=float(services_total),
                total=float(total),
                tva_rate=float(tva_rate),
                tva_amount=float(tva_amount),
                total_with_tva=float(total_with_tva),
                deposit_rate=float(deposit_rate),
                deposit_amount=float(deposit_amount),
                currency="EUR"
            )
            
        except Exception as e:
            raise Exception(f"Erreur lors du calcul du prix personnalisé: {str(e)}")
    
    async def get_price_estimate(
        self,
        service_type: str,
        guest_count: int,
        location: str,
        event_date: datetime,
        additional_requirements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Obtenir une estimation de prix basée sur les critères"""
        try:
            # Rechercher des services similaires
            services = self.db.query(CateringService).filter(
                CateringService.service_type == service_type,
                CateringService.is_active == True
            ).all()
            
            if not services:
                return {"error": "Aucun service trouvé pour ce type d'événement"}
            
            # Calculer une moyenne des prix
            total_base_price = sum(service.base_price for service in services)
            total_price_per_person = sum(service.price_per_person or 0 for service in services)
            
            avg_base_price = total_base_price / len(services)
            avg_price_per_person = total_price_per_person / len(services)
            
            # Calculer l'estimation
            estimated_base = avg_base_price
            estimated_per_person = avg_price_per_person * guest_count
            estimated_subtotal = estimated_base + estimated_per_person
            
            # Ajouter les services additionnels
            additional_fees = 0
            if additional_requirements.get("delivery"):
                additional_fees += 100  # Estimation
            if additional_requirements.get("setup"):
                additional_fees += 200  # Estimation
            if additional_requirements.get("staff"):
                hours = additional_requirements.get("staff_hours", 4)
                additional_fees += 50 * hours  # Estimation
            
            estimated_total = estimated_subtotal + additional_fees
            
            # TVA
            tva_amount = estimated_total * 0.20
            total_with_tva = estimated_total + tva_amount
            
            return {
                "estimated_base_price": float(estimated_base),
                "estimated_price_per_person": float(avg_price_per_person),
                "estimated_subtotal": float(estimated_subtotal),
                "additional_fees": float(additional_fees),
                "estimated_total": float(estimated_total),
                "tva_amount": float(tva_amount),
                "total_with_tva": float(total_with_tva),
                "currency": "EUR",
                "note": "Cette estimation est basée sur des services similaires. Le prix final peut varier."
            }
            
        except Exception as e:
            raise Exception(f"Erreur lors du calcul de l'estimation: {str(e)}")
