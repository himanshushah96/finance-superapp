from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from . import models, market_data
from .config import settings


def get_current_price(db: Session, asset: models.Asset, force_refresh: bool = False) -> Optional[float]:
    """
    Return the latest known price for an asset, in the asset's own currency.
    Cash holdings are always worth 1 unit of themselves.
    Real estate / manually-tracked assets have no live price feed — the caller
    should treat quantity itself as the value (quantity = current appraised value).
    """
    if asset.asset_type in (models.AssetType.cash, models.AssetType.real_estate, models.AssetType.other):
        return 1.0

    cache = asset.price_cache
    is_stale = (
        cache is None
        or force_refresh
        or (datetime.utcnow() - cache.updated_at) > timedelta(seconds=settings.PRICE_CACHE_TTL_SECONDS)
    )

    if is_stale:
        fetched = market_data.get_price(asset.symbol)
        if fetched:
            if cache is None:
                cache = models.PriceCache(asset_id=asset.id)
                db.add(cache)
            cache.price = fetched["price"]
            cache.currency = fetched["currency"]
            cache.day_change_pct = fetched.get("day_change_pct")
            cache.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(cache)
        elif cache is None:
            # No cache and fetch failed — nothing we can report
            return None

    return cache.price if cache else None


def value_holding(db: Session, holding: models.Holding, force_refresh: bool = False) -> dict:
    price = get_current_price(db, holding.asset, force_refresh=force_refresh)
    current_value = (price or 0) * holding.quantity if price is not None else None
    cost_basis = (holding.avg_cost or 0) * holding.quantity if holding.avg_cost is not None else None
    gain_loss = None
    gain_loss_pct = None
    if current_value is not None and cost_basis is not None and cost_basis != 0:
        gain_loss = current_value - cost_basis
        gain_loss_pct = round((gain_loss / cost_basis) * 100, 2)

    return {
        "current_price": price,
        "current_value": current_value,
        "cost_basis": cost_basis,
        "gain_loss": gain_loss,
        "gain_loss_pct": gain_loss_pct,
    }
