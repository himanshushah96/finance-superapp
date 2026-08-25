from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(prefix="/family-members", tags=["family"])


@router.get("", response_model=list[schemas.FamilyMemberOut])
def list_family_members(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return (
        db.query(models.FamilyMember)
        .filter(models.FamilyMember.user_id == current_user.id)
        .order_by(models.FamilyMember.created_at)
        .all()
    )


@router.post("", response_model=schemas.FamilyMemberOut, status_code=201)
def add_family_member(
    payload: schemas.FamilyMemberCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    existing = (
        db.query(models.FamilyMember)
        .filter(models.FamilyMember.user_id == current_user.id, models.FamilyMember.name == payload.name)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="A family member with this name already exists")

    member = models.FamilyMember(
        user_id=current_user.id, name=payload.name, relationship_type=payload.relationship_type
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@router.delete("/{member_id}", status_code=204)
def delete_family_member(
    member_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)
):
    member = (
        db.query(models.FamilyMember)
        .filter(models.FamilyMember.id == member_id, models.FamilyMember.user_id == current_user.id)
        .first()
    )
    if not member:
        raise HTTPException(status_code=404, detail="Family member not found")
    db.delete(member)
    db.commit()
    return None
