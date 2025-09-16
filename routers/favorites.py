from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import structure.schemas as schemas
import structure.models as models
import main_services as services
from db import database
from main_services import get_current_user

router = APIRouter(
    prefix="/favoris",
    tags=["Favoris"]
)


# ➕ Ajouter un favori
@router.post("/", response_model=schemas.FavorisRead)
def add_favori(
    favori_data: schemas.FavorisBase,
    db: Session = Depends(services.get_database),
    current_user: models.User = Depends(get_current_user)
):
    favori = models.Favoris(
        user_id=current_user.id,
        favorited_object_id=favori_data.favorited_object_id,
        favorited_object_type=favori_data.favorited_object_type
    )
    db.add(favori)
    db.commit()
    db.refresh(favori)
    return schemas.FavorisRead(
        id=favori.id,
        user_id=favori.user_id,
        favorited_object_id=favori.favorited_object_id,
        favorited_object_type=favori.favorited_object_type,
        favorited_object=None
    )


#  Lister les favoris avec les objets liés
@router.get("/", response_model=List[schemas.FavorisRead])
def get_user_favoris(
    db: Session = Depends(services.get_database),
    current_user: models.User = Depends(get_current_user)
):
    return services.list_user_favorites(user=current_user, db=db)


#  Supprimer un favori
@router.delete("/{favori_id}", status_code=204)
def delete_favori(
    favori_id: int,
    db: Session = Depends(services.get_database),
    current_user: models.User = Depends(get_current_user)
):
    favori = db.query(models.Favoris).filter_by(id=favori_id, user_id=current_user.id).first()
    if not favori:
        raise HTTPException(status_code=404, detail="Favori non trouvé")
    db.delete(favori)
    db.commit()


@router.get("/check/{object_type}/{object_id}")
def check_favorite_status(
    object_type: str,
    object_id: int,
    db: Session = Depends(services.get_database),
    current_user: models.User = Depends(get_current_user)
):
    """Vérifie si un objet est en favori pour l'utilisateur actuel"""
    if object_type not in ["dish", "restaurant"]:
        raise HTTPException(status_code=400, detail="Type d'objet invalide")
    
    is_favorite = services.check_favorite_status(object_id, object_type, current_user.id, db)
    return {"is_favorite": is_favorite}