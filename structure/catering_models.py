"""
Modèles SQLAlchemy pour les services traiteur
"""

from datetime import datetime, date, time
from sqlalchemy import Column, Integer, String, Text, Boolean, Numeric, DateTime, Date, Time, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship, backref
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
from db.database import Base

class CateringService(Base):
    """Modèle pour les services traiteur"""
    __tablename__ = "catering_services"
    
    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)
    service_name = Column(String(255), nullable=False)
    service_description = Column(Text)
    service_type = Column(String(100), nullable=False)  # buffet, plateau, cocktail, mariage, entreprise, evenement
    min_guests = Column(Integer, default=1)
    max_guests = Column(Integer)
    base_price = Column(Numeric(10, 2), nullable=False)
    price_per_person = Column(Numeric(10, 2))
    currency = Column(String(3), default="EUR")
    preparation_time_hours = Column(Integer)  # Temps de préparation en heures
    delivery_available = Column(Boolean, default=False)
    delivery_radius_km = Column(Numeric(5, 2))  # Rayon de livraison en km
    delivery_fee = Column(Numeric(10, 2), default=0.00)
    setup_available = Column(Boolean, default=False)  # Service de mise en place
    setup_fee = Column(Numeric(10, 2), default=0.00)
    equipment_rental = Column(Boolean, default=False)  # Location d'équipements
    equipment_fee = Column(Numeric(10, 2), default=0.00)
    staff_available = Column(Boolean, default=False)  # Personnel de service
    staff_fee_per_hour = Column(Numeric(10, 2), default=0.00)
    min_notice_hours = Column(Integer, default=24)  # Délai minimum de réservation en heures
    cancellation_policy = Column(Text)  # Politique d'annulation
    dietary_options = Column(JSONB)  # Options alimentaires (végétarien, sans gluten, halal, etc.)
    allergens_info = Column(JSONB)  # Informations sur les allergènes
    service_area = Column(ARRAY(Text))  # Zones de service (quartiers, villes)
    available_days = Column(ARRAY(Integer))  # Jours disponibles (1=Lundi, 7=Dimanche)
    available_hours = Column(JSONB)  # Horaires disponibles par jour
    is_active = Column(Boolean, default=True)
    featured = Column(Boolean, default=False)  # Service mis en avant
    rating = Column(Numeric(3, 2), default=0.00)  # Note moyenne
    review_count = Column(Integer, default=0)  # Nombre d'avis
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    # restaurant = relationship("Restaurant", back_populates="catering_services")
    package_services = relationship("CateringPackageService", back_populates="service")
    bookings = relationship("CateringBooking", back_populates="service")
    reviews = relationship("CateringReview", back_populates="service")
    
    # Contraintes de validation
    __table_args__ = (
        CheckConstraint('min_guests <= max_guests OR max_guests IS NULL', name='chk_min_max_guests'),
        CheckConstraint('base_price >= 0', name='chk_base_price'),
        CheckConstraint('price_per_person >= 0 OR price_per_person IS NULL', name='chk_price_per_person'),
        CheckConstraint('rating >= 0 AND rating <= 5', name='chk_rating'),
    )

class CateringPackage(Base):
    """Modèle pour les packages de services traiteur"""
    __tablename__ = "catering_packages"
    
    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)
    package_name = Column(String(255), nullable=False)
    package_description = Column(Text)
    package_type = Column(String(100), nullable=False)  # standard, premium, luxury, custom
    base_price = Column(Numeric(10, 2), nullable=False)
    price_per_person = Column(Numeric(10, 2))
    currency = Column(String(3), default="EUR")
    min_guests = Column(Integer, default=1)
    max_guests = Column(Integer)
    includes_drinks = Column(Boolean, default=False)
    includes_dessert = Column(Boolean, default=False)
    includes_service = Column(Boolean, default=False)
    includes_setup = Column(Boolean, default=False)
    includes_equipment = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    featured = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    # restaurant = relationship("Restaurant", back_populates="catering_packages")
    package_services = relationship("CateringPackageService", back_populates="package")
    bookings = relationship("CateringBooking", back_populates="package")
    reviews = relationship("CateringReview", back_populates="package")

class CateringPackageService(Base):
    """Modèle de liaison entre packages et services"""
    __tablename__ = "catering_package_services"
    
    id = Column(Integer, primary_key=True, index=True)
    package_id = Column(Integer, ForeignKey("catering_packages.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("catering_services.id"), nullable=False)
    quantity = Column(Integer, default=1)
    included = Column(Boolean, default=True)  # Si le service est inclus ou en supplément
    additional_cost = Column(Numeric(10, 2), default=0.00)  # Coût supplémentaire si applicable
    
    # Relations
    package = relationship("CateringPackage", back_populates="package_services")
    service = relationship("CateringService", back_populates="package_services")
    
    # Contrainte d'unicité
    __table_args__ = (
        CheckConstraint('package_id != service_id', name='uq_package_service'),
    )

class CateringBooking(Base):
    """Modèle pour les réservations de services traiteur"""
    __tablename__ = "catering_bookings"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("catering_services.id"))
    package_id = Column(Integer, ForeignKey("catering_packages.id"))
    event_date = Column(Date, nullable=False)
    event_time = Column(Time, nullable=False)
    guest_count = Column(Integer, nullable=False)
    total_amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="EUR")
    status = Column(String(50), default="pending")  # pending, confirmed, in_progress, completed, cancelled
    special_requests = Column(Text)
    dietary_requirements = Column(JSONB)
    delivery_address = Column(Text)
    delivery_instructions = Column(Text)
    contact_phone = Column(String(20))
    contact_email = Column(String(255))
    payment_status = Column(String(50), default="pending")  # pending, partial, paid, refunded
    deposit_amount = Column(Numeric(10, 2), default=0.00)
    deposit_paid = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    # customer = relationship("User", back_populates="catering_bookings")
    # restaurant = relationship("Restaurant", back_populates="catering_bookings")
    service = relationship("CateringService", back_populates="bookings")
    package = relationship("CateringPackage", back_populates="bookings")
    review = relationship("CateringReview", back_populates="booking", uselist=False)
    
    # Contraintes de validation
    __table_args__ = (
        CheckConstraint('guest_count > 0', name='chk_guest_count'),
        CheckConstraint('total_amount >= 0', name='chk_total_amount'),
        CheckConstraint('event_date >= CURRENT_DATE', name='chk_event_date'),
    )

class CateringReview(Base):
    """Modèle pour les avis sur les services traiteur"""
    __tablename__ = "catering_reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("catering_bookings.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("catering_services.id"))
    package_id = Column(Integer, ForeignKey("catering_packages.id"))
    rating = Column(Integer, nullable=False)  # 1-5 étoiles
    review_text = Column(Text)
    food_quality_rating = Column(Integer)  # 1-5 étoiles
    service_quality_rating = Column(Integer)  # 1-5 étoiles
    value_for_money_rating = Column(Integer)  # 1-5 étoiles
    overall_experience_rating = Column(Integer)  # 1-5 étoiles
    is_verified = Column(Boolean, default=False)  # Si la réservation a été confirmée
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relations
    booking = relationship("CateringBooking", back_populates="review")
    # customer = relationship("User", back_populates="catering_reviews")
    # restaurant = relationship("Restaurant", back_populates="catering_reviews")
    service = relationship("CateringService", back_populates="reviews")
    package = relationship("CateringPackage", back_populates="reviews")
    
    # Contraintes de validation
    __table_args__ = (
        CheckConstraint('rating >= 1 AND rating <= 5', name='chk_rating_range'),
        CheckConstraint('food_quality_rating >= 1 AND food_quality_rating <= 5', name='chk_food_rating'),
        CheckConstraint('service_quality_rating >= 1 AND service_quality_rating <= 5', name='chk_service_rating'),
        CheckConstraint('value_for_money_rating >= 1 AND value_for_money_rating <= 5', name='chk_value_rating'),
        CheckConstraint('overall_experience_rating >= 1 AND overall_experience_rating <= 5', name='chk_experience_rating'),
    )
