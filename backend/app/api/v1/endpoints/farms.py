from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.crop import CropRecord
from app.models.farm import Farm
from app.models.user import User
from app.schemas.farm import (
    CropRecordCreate,
    CropRecordOut,
    CropRecordUpdate,
    FarmCreate,
    FarmOut,
    FarmUpdate,
)

router = APIRouter()


def _get_owned_farm(db: Session, farm_id: str, user: User) -> Farm:
    farm = db.get(Farm, farm_id)
    if not farm or farm.owner_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Farm not found")
    return farm


@router.get("", response_model=list[FarmOut])
def list_farms(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Farm).filter(Farm.owner_id == current_user.id).all()


@router.post("", response_model=FarmOut, status_code=status.HTTP_201_CREATED)
def create_farm(payload: FarmCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    farm = Farm(owner_id=current_user.id, **payload.model_dump())
    db.add(farm)
    db.commit()
    db.refresh(farm)
    return farm


@router.get("/{farm_id}", response_model=FarmOut)
def get_farm(farm_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _get_owned_farm(db, farm_id, current_user)


@router.patch("/{farm_id}", response_model=FarmOut)
def update_farm(
    farm_id: str, payload: FarmUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    farm = _get_owned_farm(db, farm_id, current_user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(farm, field, value)
    db.commit()
    db.refresh(farm)
    return farm


@router.delete("/{farm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_farm(farm_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    farm = _get_owned_farm(db, farm_id, current_user)
    db.delete(farm)
    db.commit()


@router.get("/{farm_id}/crops", response_model=list[CropRecordOut])
def list_crop_records(
    farm_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    _get_owned_farm(db, farm_id, current_user)
    return db.query(CropRecord).filter(CropRecord.farm_id == farm_id).order_by(CropRecord.created_at.desc()).all()


@router.post("/{farm_id}/crops", response_model=CropRecordOut, status_code=status.HTTP_201_CREATED)
def create_crop_record(
    farm_id: str,
    payload: CropRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_owned_farm(db, farm_id, current_user)
    record = CropRecord(farm_id=farm_id, **payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.patch("/{farm_id}/crops/{crop_id}", response_model=CropRecordOut)
def update_crop_record(
    farm_id: str,
    crop_id: str,
    payload: CropRecordUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_owned_farm(db, farm_id, current_user)
    record = db.get(CropRecord, crop_id)
    if not record or record.farm_id != farm_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Crop record not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record
