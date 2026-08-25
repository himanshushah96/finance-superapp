from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import models, schemas, market_data
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("/search", response_model=list[schemas.AssetSearchResult])
def search_assets(q: str = Query(..., min_length=1), current_user: models.User = Depends(get_current_user)):
    """Live symbol search (stocks, ETFs, mutual funds, crypto) via market data provider."""
    return market_data.search_symbols(q)


@router.get("", response_model=list[schemas.AssetOut])
def list_assets(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.Asset).order_by(models.Asset.symbol).all()


@router.post("", response_model=schemas.AssetOut, status_code=201)
def create_asset(
    payload: schemas.AssetCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)
):
    """Create (or return existing) asset — used for manual assets like real estate or cash accounts."""
    existing = (
        db.query(models.Asset)
        .filter(models.Asset.symbol == payload.symbol.upper(), models.Asset.asset_type == payload.asset_type)
        .first()
    )
    if existing:
        return existing

    asset = models.Asset(
        symbol=payload.symbol.upper(),
        name=payload.name,
        asset_type=payload.asset_type,
        currency=payload.currency.upper(),
        exchange=payload.exchange,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset
