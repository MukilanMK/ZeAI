from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.scheme import GovernmentScheme
from app.models.user import User
from app.schemas.scheme import SchemeOut

router = APIRouter()


@router.get("", response_model=list[SchemeOut])
def list_schemes(
    state: str | None = None,
    category: str | None = None,
    for_my_profile: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(GovernmentScheme)
    if state:
        query = query.filter((GovernmentScheme.state == state) | (GovernmentScheme.state.is_(None)))
    if category:
        query = query.filter(GovernmentScheme.category == category)
    if for_my_profile and current_user.state:
        query = query.filter(
            (GovernmentScheme.state == current_user.state) | (GovernmentScheme.state.is_(None))
        )
    return query.order_by(GovernmentScheme.name.asc()).all()


@router.get("/{scheme_id}", response_model=SchemeOut)
def get_scheme(scheme_id: str, db: Session = Depends(get_db)):
    scheme = db.get(GovernmentScheme, scheme_id)
    if not scheme:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scheme not found")
    return scheme
