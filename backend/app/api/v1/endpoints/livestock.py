from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.livestock import Livestock
from app.models.user import User
from app.schemas.livestock import LivestockCreate, LivestockOut, LivestockUpdate

router = APIRouter()


def _get_owned(db: Session, livestock_id: str, user: User) -> Livestock:
    entry = db.get(Livestock, livestock_id)
    if not entry or entry.owner_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Livestock entry not found")
    return entry


@router.get("", response_model=list[LivestockOut])
def list_livestock(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Livestock).filter(Livestock.owner_id == current_user.id).all()


@router.post("", response_model=LivestockOut, status_code=status.HTTP_201_CREATED)
def create_livestock(
    payload: LivestockCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    entry = Livestock(owner_id=current_user.id, **payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.patch("/{livestock_id}", response_model=LivestockOut)
def update_livestock(
    livestock_id: str,
    payload: LivestockUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = _get_owned(db, livestock_id, current_user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{livestock_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_livestock(
    livestock_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    entry = _get_owned(db, livestock_id, current_user)
    db.delete(entry)
    db.commit()
