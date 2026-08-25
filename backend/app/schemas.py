from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict

from .models import AssetType, Relationship


# ---------- Auth ----------
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str = Field(min_length=6)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: EmailStr
    full_name: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ---------- Family ----------
class FamilyMemberCreate(BaseModel):
    name: str
    relationship_type: Relationship = Relationship.other


class FamilyMemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    relationship_type: Relationship
    created_at: datetime


# ---------- Assets ----------
class AssetCreate(BaseModel):
    symbol: str
    name: str
    asset_type: AssetType = AssetType.stock
    currency: str = "USD"
    exchange: Optional[str] = None


class AssetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    symbol: str
    name: str
    asset_type: AssetType
    currency: str
    exchange: Optional[str] = None


class AssetSearchResult(BaseModel):
    symbol: str
    name: str
    exchange: Optional[str] = None
    asset_type: AssetType = AssetType.stock
    currency: str = "USD"


# ---------- Holdings ----------
class HoldingCreate(BaseModel):
    family_member_id: str
    asset_id: Optional[str] = None
    # Convenience path: create-or-reuse an asset inline instead of requiring a prior /assets call
    asset: Optional[AssetCreate] = None
    quantity: float
    avg_cost: Optional[float] = None
    account_name: Optional[str] = None
    notes: Optional[str] = None


class HoldingUpdate(BaseModel):
    quantity: Optional[float] = None
    avg_cost: Optional[float] = None
    account_name: Optional[str] = None
    notes: Optional[str] = None


class HoldingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    family_member_id: str
    quantity: float
    avg_cost: Optional[float] = None
    account_name: Optional[str] = None
    notes: Optional[str] = None
    asset: AssetOut
    current_price: Optional[float] = None
    current_value: Optional[float] = None
    cost_basis: Optional[float] = None
    gain_loss: Optional[float] = None
    gain_loss_pct: Optional[float] = None
    updated_at: datetime


# ---------- Portfolio ----------
class MemberBreakdown(BaseModel):
    family_member_id: str
    name: str
    total_value: float
    holdings_count: int


class AssetTypeBreakdown(BaseModel):
    asset_type: AssetType
    total_value: float
    pct_of_total: float


class PortfolioSummary(BaseModel):
    total_net_worth: float
    total_cost_basis: float
    total_gain_loss: float
    total_gain_loss_pct: float
    by_member: List[MemberBreakdown]
    by_asset_type: List[AssetTypeBreakdown]
    holdings: List[HoldingOut]
    base_currency: str
    priced_as_of: Optional[datetime] = None
