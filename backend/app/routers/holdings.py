from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..auth import get_current_user
from ..valuation import value_holding

router = APIRouter(prefix="/holdings", tags=["holdings"])


def _owned_member_ids(db: Session, user: models.User) -> set[str]:
    rows = db.query(models.FamilyMember.id).filter(models.FamilyMember.user_id == user.id).all()
    return {r[0] for r in rows}


def _to_out(db: Session, holding: models.Holding) -> schemas.HoldingOut:
    valuation = value_holding(db, holding)
    return schemas.HoldingOut(
        id=holding.id,
        family_member_id=holding.family_member_id,
        quantity=holding.quantity,
        avg_cost=holding.avg_cost,
        account_name=holding.account_name,
        notes=holding.notes,
        asset=holding.asset,
        updated_at=holding.updated_at,
        **valuation,
    )


@router.get("", response_model=list[schemas.HoldingOut])
def list_holdings(
    family_member_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    owned_ids = _owned_member_ids(db, current_user)
    query = db.query(models.Holding).filter(models.Holding.family_member_id.in_(owned_ids))
    if family_member_id:
        if family_member_id not in owned_ids:
            raise HTTPException(status_code=404, detail="Family member not found")
        query = query.filter(models.Holding.family_member_id == family_member_id)

    holdings = query.order_by(models.Holding.created_at.desc()).all()
    return [_to_out(db, h) for h in holdings]


@router.post("", response_model=schemas.HoldingOut, status_code=201)
def add_holding(
    payload: schemas.HoldingCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    owned_ids = _owned_member_ids(db, current_user)
    if payload.family_member_id not in owned_ids:
        raise HTTPException(status_code=404, detail="Family member not found")

    asset = None
    if payload.asset_id:
        asset = db.query(models.Asset).filter(models.Asset.id == payload.asset_id).first()
        if not asset:
            raise HTTPException(status_code=404, detail="Asset not found")
    elif payload.asset:
        asset = (
            db.query(models.Asset)
            .filter(
                models.Asset.symbol == payload.asset.symbol.upper(),
                models.Asset.asset_type == payload.asset.asset_type,
            )
            .first()
        )
        if not asset:
            asset = models.Asset(
                symbol=payload.asset.symbol.upper(),
                name=payload.asset.name,
                asset_type=payload.asset.asset_type,
                currency=payload.asset.currency.upper(),
                exchange=payload.asset.exchange,
            )
            db.add(asset)
            db.commit()
            db.refresh(asset)
    else:
        raise HTTPException(status_code=400, detail="Either asset_id or asset must be provided")

    holding = models.Holding(
        family_member_id=payload.family_member_id,
        asset_id=asset.id,
        quantity=payload.quantity,
        avg_cost=payload.avg_cost,
        account_name=payload.account_name,
        notes=payload.notes,
    )
    db.add(holding)
    db.commit()
    db.refresh(holding)
    return _to_out(db, holding)


@router.put("/{holding_id}", response_model=schemas.HoldingOut)
def update_holding(
    holding_id: str,
    payload: schemas.HoldingUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    owned_ids = _owned_member_ids(db, current_user)
    holding = (
        db.query(models.Holding)
        .filter(models.Holding.id == holding_id, models.Holding.family_member_id.in_(owned_ids))
        .first()
    )
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(holding, field, value)

    db.commit()
    db.refresh(holding)
    return _to_out(db, holding)


@router.delete("/{holding_id}", status_code=204)
def delete_holding(
    holding_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)
):
    owned_ids = _owned_member_ids(db, current_user)
    holding = (
        db.query(models.Holding)
        .filter(models.Holding.id == holding_id, models.Holding.family_member_id.in_(owned_ids))
        .first()
    )
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    db.delete(holding)
    db.commit()
    return None
