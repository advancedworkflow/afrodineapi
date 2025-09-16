"""
Routes API pour le service traiteur
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import os
import shutil

from structure.schemas import (
    CateringServiceCreate, CateringServiceRead, CateringServiceUpdate,
    CateringRequestCreate, CateringRequestRead, CateringRequestUpdate,
    CateringMenuCreate, CateringMenuRead, CateringMenuUpdate,
    CateringMenuItemCreate, CateringMenuItemRead
)
from structure.models import Restaurant, CateringService, CateringRequest, CateringMenu, CateringMenuItem
from utils import get_current_restaurant, get_database


router = APIRouter(
    prefix="/catering",
    tags=["Catering Services"],
)

# === SERVICES TRAITEUR ===

@router.get("/services", response_model=List[CateringServiceRead])
async def get_catering_services(
    restaurant_id: Optional[int] = None,
    db: Session = Depends(get_database)
):
    """Récupérer tous les services traiteur ou ceux d'un restaurant spécifique"""
    query = db.query(CateringService)
    
    if restaurant_id:
        query = query.filter(CateringService.restaurant_id == restaurant_id)
    
    services = query.filter(CateringService.is_active == True).all()
    return services

@router.get("/services/restaurant/{restaurant_id}", response_model=List[CateringServiceRead])
async def get_restaurant_catering_services(
    restaurant_id: int,
    db: Session = Depends(get_database)
):
    """Récupérer tous les services traiteur d'un restaurant spécifique (endpoint public)"""
    services = db.query(CateringService).filter(
        CateringService.restaurant_id == restaurant_id,
        CateringService.is_active == True
    ).all()
    return services

@router.get("/services/{service_id}", response_model=CateringServiceRead)
async def get_catering_service(
    service_id: int,
    db: Session = Depends(get_database)
):
    """Récupérer un service traiteur spécifique"""
    service = db.query(CateringService).filter(CateringService.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service traiteur non trouvé")
    return service

@router.post("/services", response_model=CateringServiceRead, status_code=status.HTTP_201_CREATED)
async def create_catering_service(
    service: CateringServiceCreate,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Créer un nouveau service traiteur"""
    db_service = CateringService(
        **service.dict(),
        restaurant_id=current_restaurant.id
    )
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service

@router.put("/services/{service_id}", response_model=CateringServiceRead)
async def update_catering_service(
    service_id: int,
    service_update: CateringServiceUpdate,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Mettre à jour un service traiteur"""
    db_service = db.query(CateringService).filter(
        CateringService.id == service_id,
        CateringService.restaurant_id == current_restaurant.id
    ).first()
    
    if not db_service:
        raise HTTPException(status_code=404, detail="Service traiteur non trouvé")
    
    for field, value in service_update.dict(exclude_unset=True).items():
        setattr(db_service, field, value)
    
    db_service.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_service)
    return db_service

@router.delete("/services/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_catering_service(
    service_id: int,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Supprimer un service traiteur"""
    db_service = db.query(CateringService).filter(
        CateringService.id == service_id,
        CateringService.restaurant_id == current_restaurant.id
    ).first()
    
    if not db_service:
        raise HTTPException(status_code=404, detail="Service traiteur non trouvé")
    
    db.delete(db_service)
    db.commit()

@router.post("/services/{service_id}/upload-image")
async def upload_service_image(
    service_id: int,
    image: UploadFile = File(...),
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Uploader une image pour un service traiteur"""
    # Vérifier le service
    service = db.query(CateringService).filter(
        CateringService.id == service_id,
        CateringService.restaurant_id == current_restaurant.id
    ).first()
    
    if not service:
        raise HTTPException(status_code=404, detail="Service traiteur non trouvé")
    
    # Vérifier le type de fichier
    if not image.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Le fichier doit être une image")
    
    # Créer le dossier d'upload s'il n'existe pas
    upload_dir = "static/images/catering"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Générer un nom de fichier unique
    file_extension = os.path.splitext(image.filename)[1]
    filename = f"service_{service_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    # Sauvegarder le fichier
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    # Mettre à jour l'URL de l'image dans la base
    image_url = f"/images/catering/{filename}"
    service.image_url = image_url
    service.updated_at = datetime.utcnow()
    db.commit()
    
    return {"image_url": image_url, "message": "Image uploadée avec succès"}

# === DEMANDES DE SERVICE ===

@router.get("/requests", response_model=List[CateringRequestRead])
async def get_catering_requests(
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    status_filter: Optional[str] = None,
    db: Session = Depends(get_database)
):
    """Récupérer les demandes de service traiteur du restaurant"""
    query = db.query(CateringRequest).join(CateringService).filter(
        CateringService.restaurant_id == current_restaurant.id
    )
    
    if status_filter and status_filter != 'all':
        query = query.filter(CateringRequest.status == status_filter)
    
    requests = query.order_by(CateringRequest.created_at.desc()).all()
    return requests

@router.get("/requests/{request_id}", response_model=CateringRequestRead)
async def get_catering_request(
    request_id: int,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Récupérer une demande de service spécifique"""
    request = db.query(CateringRequest).join(CateringService).filter(
        CateringRequest.id == request_id,
        CateringService.restaurant_id == current_restaurant.id
    ).first()
    
    if not request:
        raise HTTPException(status_code=404, detail="Demande de service non trouvée")
    return request

@router.post("/requests", response_model=CateringRequestRead, status_code=status.HTTP_201_CREATED)
async def create_catering_request(
    request: CateringRequestCreate,
    db: Session = Depends(get_database)
):
    """Créer une nouvelle demande de service traiteur"""
    # Vérifier que le service existe
    service = db.query(CateringService).filter(CateringService.id == request.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service traiteur non trouvé")
    
    # Calculer le prix total
    total_price = service.price_per_person * request.guest_count
    
    db_request = CateringRequest(
        **request.dict(),
        total_price=total_price
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

@router.put("/requests/{request_id}/status")
async def update_request_status(
    request_id: int,
    status: str = Form(...),
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Mettre à jour le statut d'une demande de service"""
    request = db.query(CateringRequest).join(CateringService).filter(
        CateringRequest.id == request_id,
        CateringService.restaurant_id == current_restaurant.id
    ).first()
    
    if not request:
        raise HTTPException(status_code=404, detail="Demande de service non trouvée")
    
    valid_statuses = ['pending', 'confirmed', 'completed', 'cancelled']
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Statut invalide. Valeurs autorisées: {valid_statuses}")
    
    request.status = status
    request.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": f"Statut mis à jour vers {status}", "status": status}

# === MENUS TRAITEUR ===

@router.get("/menus", response_model=List[CateringMenuRead])
async def get_catering_menus(
    service_id: Optional[int] = None,
    db: Session = Depends(get_database)
):
    """Récupérer les menus traiteur"""
    query = db.query(CateringMenu)
    
    if service_id:
        query = query.filter(CateringMenu.service_id == service_id)
    
    menus = query.filter(CateringMenu.is_active == True).all()
    return menus

@router.get("/menus/service/{service_id}", response_model=List[CateringMenuRead])
async def get_catering_menus_by_service(
    service_id: int,
    db: Session = Depends(get_database)
):
    """Récupérer les menus d'un service traiteur spécifique (endpoint public)"""
    menus = db.query(CateringMenu).filter(
        CateringMenu.service_id == service_id,
        CateringMenu.is_active == True
    ).all()
    return menus

@router.post("/menus", response_model=CateringMenuRead, status_code=status.HTTP_201_CREATED)
async def create_catering_menu(
    menu: CateringMenuCreate,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Créer un nouveau menu traiteur"""
    # Vérifier que le service appartient au restaurant
    service = db.query(CateringService).filter(
        CateringService.id == menu.service_id,
        CateringService.restaurant_id == current_restaurant.id
    ).first()
    
    if not service:
        raise HTTPException(status_code=404, detail="Service traiteur non trouvé")
    
    db_menu = CateringMenu(**menu.dict())
    db.add(db_menu)
    db.commit()
    db.refresh(db_menu)
    return db_menu

# === PLATS DANS LES MENUS ===

@router.get("/menus/{menu_id}/items", response_model=List[CateringMenuItemRead])
async def get_menu_items(
    menu_id: int,
    db: Session = Depends(get_database)
):
    """Récupérer les plats d'un menu traiteur"""
    items = db.query(CateringMenuItem).filter(CateringMenuItem.menu_id == menu_id).all()
    return items

@router.post("/menus/{menu_id}/items", response_model=CateringMenuItemRead, status_code=status.HTTP_201_CREATED)
async def add_menu_item(
    menu_id: int,
    item: CateringMenuItemCreate,
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Ajouter un plat à un menu traiteur"""
    # Vérifier que le menu appartient à un service du restaurant
    menu = db.query(CateringMenu).join(CateringService).filter(
        CateringMenu.id == menu_id,
        CateringService.restaurant_id == current_restaurant.id
    ).first()
    
    if not menu:
        raise HTTPException(status_code=404, detail="Menu traiteur non trouvé")
    
    db_item = CateringMenuItem(**item.dict(), menu_id=menu_id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

# === STATISTIQUES ===

@router.get("/stats")
async def get_catering_stats(
    current_restaurant: Restaurant = Depends(get_current_restaurant),
    db: Session = Depends(get_database)
):
    """Récupérer les statistiques du service traiteur"""
    # Compter les services
    total_services = db.query(CateringService).filter(
        CateringService.restaurant_id == current_restaurant.id
    ).count()
    
    # Compter les demandes par statut
    requests_stats = db.query(
        CateringRequest.status,
        db.func.count(CateringRequest.id)
    ).join(CateringService).filter(
        CateringService.restaurant_id == current_restaurant.id
    ).group_by(CateringRequest.status).all()
    
    # Revenus totaux
    total_revenue = db.query(
        db.func.sum(CateringRequest.total_price)
    ).join(CateringService).filter(
        CateringService.restaurant_id == current_restaurant.id,
        CateringRequest.status == 'completed'
    ).scalar() or 0
    
    return {
        "total_services": total_services,
        "requests_by_status": dict(requests_stats),
        "total_revenue": float(total_revenue),
        "total_requests": sum(count for _, count in requests_stats)
    }
