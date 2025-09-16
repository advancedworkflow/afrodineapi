"""
Service de gestion des services traiteur
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional, Dict, Any
from datetime import date, datetime
from decimal import Decimal

from structure.catering_models import (
    CateringService,
    CateringPackage,
    CateringPackageService,
    CateringBooking,
    CateringReview
)
from structure.catering_schemas import (
    CateringServiceCreate,
    CateringServiceUpdate,
    CateringServiceRead,
    CateringServiceWithDetails,
    CateringPackageCreate,
    CateringPackageUpdate,
    CateringPackageRead,
    CateringPackageWithDetails,
    CateringPackageServiceCreate,
    CateringPackageServiceRead,
    CateringBookingCreate,
    CateringBookingUpdate,
    CateringBookingRead,
    CateringBookingWithDetails,
    CateringReviewCreate,
    CateringReviewRead,
    CateringServiceSearch,
    CateringServiceResponse
)

class CateringServiceManager:
    """Gestionnaire des services traiteur"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # =============================================================================
    # GESTION DES SERVICES
    # =============================================================================
    
    async def create_service(self, service_data: CateringServiceCreate, restaurant_id: int) -> CateringServiceRead:
        """Créer un nouveau service traiteur"""
        try:
            db_service = CateringService(
                restaurant_id=restaurant_id,
                **service_data.dict(exclude={'restaurant_id'})
            )
            
            self.db.add(db_service)
            self.db.commit()
            self.db.refresh(db_service)
            
            return CateringServiceRead.from_orm(db_service)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la création du service: {str(e)}")
    
    async def get_services(
        self,
        restaurant_id: Optional[int] = None,
        service_type: Optional[str] = None,
        is_active: bool = True,
        skip: int = 0,
        limit: int = 100
    ) -> List[CateringServiceRead]:
        """Récupérer la liste des services traiteur"""
        try:
            query = self.db.query(CateringService)
            
            if restaurant_id:
                query = query.filter(CateringService.restaurant_id == restaurant_id)
            
            if service_type:
                query = query.filter(CateringService.service_type == service_type)
            
            if is_active is not None:
                query = query.filter(CateringService.is_active == is_active)
            
            services = query.offset(skip).limit(limit).all()
            return [CateringServiceRead.from_orm(service) for service in services]
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des services: {str(e)}")
    
    async def get_service_by_id(self, service_id: int) -> Optional[CateringServiceWithDetails]:
        """Récupérer un service traiteur par ID avec détails"""
        try:
            service = self.db.query(CateringService).filter(CateringService.id == service_id).first()
            
            if not service:
                return None
            
            package_services = self.db.query(CateringPackageService).filter(
                CateringPackageService.service_id == service_id
            ).all()
            
            reviews = self.db.query(CateringReview).filter(
                CateringReview.service_id == service_id
            ).all()
            
            package_services_read = [CateringPackageServiceRead.from_orm(ps) for ps in package_services]
            reviews_read = [CateringReviewRead.from_orm(review) for review in reviews]
            
            service_with_details = CateringServiceWithDetails.from_orm(service)
            service_with_details.package_services = package_services_read
            service_with_details.reviews = reviews_read
            
            return service_with_details
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération du service: {str(e)}")
    
    async def update_service(
        self,
        service_id: int,
        service_data: CateringServiceUpdate,
        restaurant_id: int
    ) -> CateringServiceRead:
        """Mettre à jour un service traiteur"""
        try:
            service = self.db.query(CateringService).filter(
                and_(
                    CateringService.id == service_id,
                    CateringService.restaurant_id == restaurant_id
                )
            ).first()
            
            if not service:
                raise Exception("Service non trouvé ou accès non autorisé")
            
            update_data = service_data.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(service, field, value)
            
            service.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(service)
            
            return CateringServiceRead.from_orm(service)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la mise à jour du service: {str(e)}")
    
    async def delete_service(self, service_id: int, restaurant_id: int) -> None:
        """Supprimer un service traiteur"""
        try:
            service = self.db.query(CateringService).filter(
                and_(
                    CateringService.id == service_id,
                    CateringService.restaurant_id == restaurant_id
                )
            ).first()
            
            if not service:
                raise Exception("Service non trouvé ou accès non autorisé")
            
            self.db.delete(service)
            self.db.commit()
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la suppression du service: {str(e)}")
    
    # =============================================================================
    # GESTION DES PACKAGES
    # =============================================================================
    
    async def create_package(self, package_data: CateringPackageCreate, restaurant_id: int) -> CateringPackageRead:
        """Créer un nouveau package traiteur"""
        try:
            db_package = CateringPackage(
                restaurant_id=restaurant_id,
                **package_data.dict(exclude={'restaurant_id'})
            )
            
            self.db.add(db_package)
            self.db.commit()
            self.db.refresh(db_package)
            
            return CateringPackageRead.from_orm(db_package)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la création du package: {str(e)}")
    
    async def get_packages(
        self,
        restaurant_id: Optional[int] = None,
        package_type: Optional[str] = None,
        is_active: bool = True,
        skip: int = 0,
        limit: int = 100
    ) -> List[CateringPackageRead]:
        """Récupérer la liste des packages traiteur"""
        try:
            query = self.db.query(CateringPackage)
            
            if restaurant_id:
                query = query.filter(CateringPackage.restaurant_id == restaurant_id)
            
            if package_type:
                query = query.filter(CateringPackage.package_type == package_type)
            
            if is_active is not None:
                query = query.filter(CateringPackage.is_active == is_active)
            
            packages = query.offset(skip).limit(limit).all()
            return [CateringPackageRead.from_orm(package) for package in packages]
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des packages: {str(e)}")
    
    async def get_package_by_id(self, package_id: int) -> Optional[CateringPackageWithDetails]:
        """Récupérer un package traiteur par ID avec détails"""
        try:
            package = self.db.query(CateringPackage).filter(CateringPackage.id == package_id).first()
            
            if not package:
                return None
            
            package_services = self.db.query(CateringPackageService).filter(
                CateringPackageService.package_id == package_id
            ).all()
            
            package_services_read = [CateringPackageServiceRead.from_orm(ps) for ps in package_services]
            
            package_with_details = CateringPackageWithDetails.from_orm(package)
            package_with_details.package_services = package_services_read
            
            return package_with_details
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération du package: {str(e)}")
    
    # =============================================================================
    # GESTION DES RÉSERVATIONS
    # =============================================================================
    
    async def create_booking(self, booking_data: CateringBookingCreate, customer_id: int) -> CateringBookingRead:
        """Créer une nouvelle réservation traiteur"""
        try:
            db_booking = CateringBooking(
                customer_id=customer_id,
                **booking_data.dict(exclude={'customer_id'})
            )
            
            self.db.add(db_booking)
            self.db.commit()
            self.db.refresh(db_booking)
            
            return CateringBookingRead.from_orm(db_booking)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la création de la réservation: {str(e)}")
    
    async def get_bookings(
        self,
        customer_id: Optional[int] = None,
        restaurant_id: Optional[int] = None,
        status_filter: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[CateringBookingRead]:
        """Récupérer la liste des réservations traiteur"""
        try:
            query = self.db.query(CateringBooking)
            
            if customer_id:
                query = query.filter(CateringBooking.customer_id == customer_id)
            
            if restaurant_id:
                query = query.filter(CateringBooking.restaurant_id == restaurant_id)
            
            if status_filter:
                query = query.filter(CateringBooking.status == status_filter)
            
            query = query.order_by(CateringBooking.created_at.desc())
            bookings = query.offset(skip).limit(limit).all()
            
            return [CateringBookingRead.from_orm(booking) for booking in bookings]
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des réservations: {str(e)}")
    
    async def get_booking_by_id(self, booking_id: int, customer_id: int) -> Optional[CateringBookingWithDetails]:
        """Récupérer une réservation traiteur par ID avec détails"""
        try:
            booking = self.db.query(CateringBooking).filter(
                and_(
                    CateringBooking.id == booking_id,
                    CateringBooking.customer_id == customer_id
                )
            ).first()
            
            if not booking:
                return None
            
            service = None
            package = None
            review = None
            
            if booking.service_id:
                service = await self.get_service_by_id(booking.service_id)
            
            if booking.package_id:
                package = await self.get_package_by_id(booking.package_id)
            
            review_db = self.db.query(CateringReview).filter(
                CateringReview.booking_id == booking_id
            ).first()
            
            if review_db:
                review = CateringReviewRead.from_orm(review_db)
            
            booking_with_details = CateringBookingWithDetails.from_orm(booking)
            booking_with_details.service = service
            booking_with_details.package = package
            booking_with_details.review = review
            
            return booking_with_details
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération de la réservation: {str(e)}")
    
    # =============================================================================
    # GESTION DES AVIS
    # =============================================================================
    
    async def create_review(self, review_data: CateringReviewCreate, customer_id: int) -> CateringReviewRead:
        """Créer un nouvel avis traiteur"""
        try:
            booking = self.db.query(CateringBooking).filter(
                and_(
                    CateringBooking.id == review_data.booking_id,
                    CateringBooking.customer_id == customer_id
                )
            ).first()
            
            if not booking:
                raise Exception("Réservation non trouvée ou accès non autorisé")
            
            existing_review = self.db.query(CateringReview).filter(
                CateringReview.booking_id == review_data.booking_id
            ).first()
            
            if existing_review:
                raise Exception("Un avis existe déjà pour cette réservation")
            
            db_review = CateringReview(
                customer_id=customer_id,
                **review_data.dict(exclude={'customer_id'})
            )
            
            self.db.add(db_review)
            self.db.commit()
            self.db.refresh(db_review)
            
            return CateringReviewRead.from_orm(db_review)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la création de l'avis: {str(e)}")
    
    async def get_reviews(
        self,
        service_id: Optional[int] = None,
        package_id: Optional[int] = None,
        restaurant_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[CateringReviewRead]:
        """Récupérer la liste des avis traiteur"""
        try:
            query = self.db.query(CateringReview)
            
            if service_id:
                query = query.filter(CateringReview.service_id == service_id)
            
            if package_id:
                query = query.filter(CateringReview.package_id == package_id)
            
            if restaurant_id:
                query = query.filter(CateringReview.restaurant_id == restaurant_id)
            
            if customer_id:
                query = query.filter(CateringReview.customer_id == customer_id)
            
            query = query.order_by(CateringReview.created_at.desc())
            reviews = query.offset(skip).limit(limit).all()
            
            return [CateringReviewRead.from_orm(review) for review in reviews]
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des avis: {str(e)}")
    
    async def get_review_by_id(self, review_id: int) -> Optional[CateringReviewRead]:
        """Récupérer un avis traiteur par ID"""
        try:
            review = self.db.query(CateringReview).filter(CateringReview.id == review_id).first()
            
            if not review:
                return None
            
            return CateringReviewRead.from_orm(review)
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération de l'avis: {str(e)}")
    
    # =============================================================================
    # RECHERCHE ET STATISTIQUES
    # =============================================================================
    
    async def search_services(self, search_params: CateringServiceSearch) -> CateringServiceResponse:
        """Rechercher des services traiteur avec filtres avancés"""
        try:
            query = self.db.query(CateringService)
            
            if search_params.service_type:
                query = query.filter(CateringService.service_type == search_params.service_type)
            
            if search_params.min_guests:
                query = query.filter(CateringService.min_guests <= search_params.min_guests)
            
            if search_params.max_guests:
                query = query.filter(CateringService.max_guests >= search_params.max_guests)
            
            if search_params.max_price:
                query = query.filter(CateringService.base_price <= search_params.max_price)
            
            if search_params.delivery_available:
                query = query.filter(CateringService.delivery_available == True)
            
            if search_params.setup_available:
                query = query.filter(CateringService.setup_available == True)
            
            if search_params.staff_available:
                query = query.filter(CateringService.staff_available == True)
            
            if search_params.sort_by == "price":
                query = query.order_by(CateringService.base_price.asc())
            elif search_params.sort_by == "rating":
                query = query.order_by(CateringService.rating.desc())
            else:
                query = query.order_by(CateringService.created_at.desc())
            
            total = query.count()
            services = query.offset(search_params.skip).limit(search_params.limit).all()
            
            services_with_details = []
            for service in services:
                service_detail = await self.get_service_by_id(service.id)
                services_with_details.append(service_detail)
            
            return CateringServiceResponse(
                services=services_with_details,
                total=total,
                skip=search_params.skip,
                limit=search_params.limit
            )
            
        except Exception as e:
            raise Exception(f"Erreur lors de la recherche des services: {str(e)}")
    
    async def get_restaurant_stats(
        self,
        restaurant_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Récupérer les statistiques traiteur d'un restaurant"""
        try:
            query = self.db.query(CateringBooking).filter(
                CateringBooking.restaurant_id == restaurant_id
            )
            
            if start_date:
                query = query.filter(CateringBooking.event_date >= start_date)
            
            if end_date:
                query = query.filter(CateringBooking.event_date <= end_date)
            
            total_bookings = query.count()
            total_revenue = query.with_entities(func.sum(CateringBooking.total_amount)).scalar() or 0
            
            status_stats = {}
            for status in ['pending', 'confirmed', 'in_progress', 'completed', 'cancelled']:
                count = query.filter(CateringBooking.status == status).count()
                status_stats[status] = count
            
            return {
                "total_bookings": total_bookings,
                "total_revenue": float(total_revenue),
                "status_stats": status_stats
            }
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération des statistiques: {str(e)}")

    async def get_customer_history(
        self,
        customer_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[CateringBookingWithDetails]:
        """Récupérer l'historique des réservations traiteur d'un client"""
        try:
            bookings = self.db.query(CateringBooking).filter(
                CateringBooking.customer_id == customer_id
            ).order_by(CateringBooking.created_at.desc()).offset(skip).limit(limit).all()
            
            bookings_with_details = []
            for booking in bookings:
                booking_detail = await self.get_booking_by_id(booking.id, customer_id)
                if booking_detail:
                    bookings_with_details.append(booking_detail)
            
            return bookings_with_details
            
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération de l'historique: {str(e)}")

    # =============================================================================
    # FONCTIONS MANQUANTES POUR LES PACKAGES
    # =============================================================================

    async def update_package(self, package_id: int, package_data: CateringPackageUpdate, restaurant_id: int) -> CateringPackageRead:
        """Mettre à jour un package traiteur"""
        try:
            package = self.db.query(CateringPackage).filter(
                CateringPackage.id == package_id,
                CateringPackage.restaurant_id == restaurant_id
            ).first()
            
            if not package:
                raise Exception("Package non trouvé")
            
            for field, value in package_data.dict(exclude_unset=True).items():
                setattr(package, field, value)
            
            self.db.commit()
            self.db.refresh(package)
            
            return CateringPackageRead.from_orm(package)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la mise à jour du package: {str(e)}")

    async def delete_package(self, package_id: int, restaurant_id: int) -> bool:
        """Supprimer un package traiteur"""
        try:
            package = self.db.query(CateringPackage).filter(
                CateringPackage.id == package_id,
                CateringPackage.restaurant_id == restaurant_id
            ).first()
            
            if not package:
                raise Exception("Package non trouvé")
            
            # Supprimer d'abord les services associés
            self.db.query(CateringPackageService).filter(
                CateringPackageService.package_id == package_id
            ).delete()
            
            # Supprimer le package
            self.db.delete(package)
            self.db.commit()
            
            return True
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la suppression du package: {str(e)}")

    async def add_service_to_package(self, package_id: int, service_data: CateringPackageServiceCreate, restaurant_id: int) -> CateringPackageServiceRead:
        """Ajouter un service à un package"""
        try:
            # Vérifier que le package appartient au restaurant
            package = self.db.query(CateringPackage).filter(
                CateringPackage.id == package_id,
                CateringPackage.restaurant_id == restaurant_id
            ).first()
            
            if not package:
                raise Exception("Package non trouvé")
            
            # Vérifier que le service existe
            service = self.db.query(CateringService).filter(
                CateringService.id == service_data.service_id,
                CateringService.restaurant_id == restaurant_id
            ).first()
            
            if not service:
                raise Exception("Service non trouvé")
            
            # Vérifier que le service n'est pas déjà dans le package
            existing = self.db.query(CateringPackageService).filter(
                CateringPackageService.package_id == package_id,
                CateringPackageService.service_id == service_data.service_id
            ).first()
            
            if existing:
                raise Exception("Service déjà présent dans le package")
            
            package_service = CateringPackageService(
                package_id=package_id,
                **service_data.dict(exclude={'package_id'})
            )
            
            self.db.add(package_service)
            self.db.commit()
            self.db.refresh(package_service)
            
            return CateringPackageServiceRead.from_orm(package_service)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de l'ajout du service au package: {str(e)}")

    async def remove_service_from_package(self, package_id: int, service_id: int, restaurant_id: int) -> bool:
        """Retirer un service d'un package"""
        try:
            # Vérifier que le package appartient au restaurant
            package = self.db.query(CateringPackage).filter(
                CateringPackage.id == package_id,
                CateringPackage.restaurant_id == restaurant_id
            ).first()
            
            if not package:
                raise Exception("Package non trouvé")
            
            package_service = self.db.query(CateringPackageService).filter(
                CateringPackageService.package_id == package_id,
                CateringPackageService.service_id == service_id
            ).first()
            
            if not package_service:
                raise Exception("Service non trouvé dans le package")
            
            self.db.delete(package_service)
            self.db.commit()
            
            return True
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la suppression du service du package: {str(e)}")

    # =============================================================================
    # FONCTIONS MANQUANTES POUR LES RÉSERVATIONS
    # =============================================================================

    async def update_booking(self, booking_id: int, booking_data: CateringBookingUpdate, customer_id: int) -> CateringBookingRead:
        """Mettre à jour une réservation traiteur"""
        try:
            booking = self.db.query(CateringBooking).filter(
                CateringBooking.id == booking_id,
                CateringBooking.customer_id == customer_id
            ).first()
            
            if not booking:
                raise Exception("Réservation non trouvée")
            
            for field, value in booking_data.dict(exclude_unset=True).items():
                setattr(booking, field, value)
            
            self.db.commit()
            self.db.refresh(booking)
            
            return CateringBookingRead.from_orm(booking)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la mise à jour de la réservation: {str(e)}")

    async def update_booking_status(self, booking_id: int, status: str, restaurant_id: int) -> CateringBookingRead:
        """Mettre à jour le statut d'une réservation traiteur"""
        try:
            booking = self.db.query(CateringBooking).filter(
                CateringBooking.id == booking_id,
                CateringBooking.restaurant_id == restaurant_id
            ).first()
            
            if not booking:
                raise Exception("Réservation non trouvée")
            
            if status not in ['pending', 'confirmed', 'in_progress', 'completed', 'cancelled']:
                raise Exception("Statut invalide")
            
            booking.status = status
            self.db.commit()
            self.db.refresh(booking)
            
            return CateringBookingRead.from_orm(booking)
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de la mise à jour du statut: {str(e)}")

    async def cancel_booking(self, booking_id: int, customer_id: int) -> bool:
        """Annuler une réservation traiteur"""
        try:
            booking = self.db.query(CateringBooking).filter(
                CateringBooking.id == booking_id,
                CateringBooking.customer_id == customer_id
            ).first()
            
            if not booking:
                raise Exception("Réservation non trouvée")
            
            if booking.status in ['completed', 'cancelled']:
                raise Exception("Impossible d'annuler cette réservation")
            
            booking.status = 'cancelled'
            self.db.commit()
            
            return True
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Erreur lors de l'annulation de la réservation: {str(e)}")

    # =============================================================================
    # FONCTIONS MANQUANTES POUR LES AVIS
    # =============================================================================

    def _update_service_rating(self, service_id: int):
        """Mettre à jour la note moyenne d'un service"""
        try:
            reviews = self.db.query(CateringReview).filter(
                CateringReview.service_id == service_id
            ).all()
            
            if reviews:
                avg_rating = sum(review.rating for review in reviews) / len(reviews)
                service = self.db.query(CateringService).filter(CateringService.id == service_id).first()
                if service:
                    service.rating = round(avg_rating, 1)
                    self.db.commit()
        except Exception as e:
            self.db.rollback()
            print(f"Erreur lors de la mise à jour de la note du service: {str(e)}")

    def _update_package_rating(self, package_id: int):
        """Mettre à jour la note moyenne d'un package"""
        try:
            reviews = self.db.query(CateringReview).filter(
                CateringReview.package_id == package_id
            ).all()
            
            if reviews:
                avg_rating = sum(review.rating for review in reviews) / len(reviews)
                package = self.db.query(CateringPackage).filter(CateringPackage.id == package_id).first()
                if package:
                    package.rating = round(avg_rating, 1)
                    self.db.commit()
        except Exception as e:
            self.db.rollback()
            print(f"Erreur lors de la mise à jour de la note du package: {str(e)}")
