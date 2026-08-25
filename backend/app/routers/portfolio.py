from datetime import datetime
from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..auth import get_current_user
from ..config import settings
from ..valuation import value_holding
from .holdings import _owned_member_ids, _to_out

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


@router.get("/summary", response_model=schemas.PortfolioSummary)
def portfolio_summary(
    refresh: bool = False,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    members = db.query(models.FamilyMember).filter(models.FamilyMember.user_id == current_user.id).all()
    member_by_id = {m.id: m for m in members}
    owned_ids = set(member_by_id.keys())

    holdings = db.query(models.Holding).filter(models.Holding.family_member_id.in_(owned_ids)).all()

    total_value = 0.0
    total_cost = 0.0
    member_totals: dict[str, dict] = defaultdict(lambda: {"total_value": 0.0, "holdings_count": 0})
    type_totals: dict[str, float] = defaultdict(float)
    holdings_out = []
    latest_price_time = None

    for h in holdings:
        valuation = value_holding(db, h, force_refresh=refresh)
        value = valuation["current_value"] or 0
        cost = valuation["cost_basis"] or 0

        total_value += value
        total_cost += cost
        member_totals[h.family_member_id]["total_value"] += value
        member_totals[h.family_member_id]["holdings_count"] += 1
        type_totals[h.asset.asset_type.value] += value

        holdings_out.append(
            schemas.HoldingOut(
                id=h.id,
                family_member_id=h.family_member_id,
                quantity=h.quantity,
                avg_cost=h.avg_cost,
                account_name=h.account_name,
                notes=h.notes,
                asset=h.asset,
                updated_at=h.updated_at,
                **valuation,
            )
        )
        if h.asset.price_cache and (latest_price_time is None or h.asset.price_cache.updated_at > latest_price_time):
            latest_price_time = h.asset.price_cache.updated_at

    by_member = [
        schemas.MemberBreakdown(
            family_member_id=mid,
            name=member_by_id[mid].name,
            total_value=round(data["total_value"], 2),
            holdings_count=data["holdings_count"],
        )
        for mid, data in member_totals.items()
    ]
    # Include members with zero holdings too, for a complete family view
    for m in members:
        if m.id not in member_totals:
            by_member.append(schemas.MemberBreakdown(family_member_id=m.id, name=m.name, total_value=0, holdings_count=0))

    by_asset_type = [
        schemas.AssetTypeBreakdown(
            asset_type=t,
            total_value=round(v, 2),
            pct_of_total=round((v / total_value) * 100, 2) if total_value else 0,
        )
        for t, v in type_totals.items()
    ]

    total_gain_loss = total_value - total_cost
    total_gain_loss_pct = round((total_gain_loss / total_cost) * 100, 2) if total_cost else 0

    return schemas.PortfolioSummary(
        total_net_worth=round(total_value, 2),
        total_cost_basis=round(total_cost, 2),
        total_gain_loss=round(total_gain_loss, 2),
        total_gain_loss_pct=total_gain_loss_pct,
        by_member=sorted(by_member, key=lambda x: -x.total_value),
        by_asset_type=sorted(by_asset_type, key=lambda x: -x.total_value),
        holdings=holdings_out,
        base_currency=settings.BASE_CURRENCY,
        priced_as_of=latest_price_time,
    )
