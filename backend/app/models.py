import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Float, DateTime, ForeignKey, Enum, Text, Boolean, UniqueConstraint
)
from sqlalchemy.orm import relationship

from .database import Base


def gen_uuid():
    return str(uuid.uuid4())


class AssetType(str, enum.Enum):
    stock = "stock"
    etf = "etf"
    mutual_fund = "mutual_fund"
    crypto = "crypto"
    cash = "cash"
    real_estate = "real_estate"
    bond = "bond"
    other = "other"


class Relationship(str, enum.Enum):
    self = "self"
    spouse = "spouse"
    child = "child"
    other = "other"


class User(Base):
    """The login account for the household (e.g. you). Family members are managed under it."""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    family_members = relationship("FamilyMember", back_populates="user", cascade="all, delete-orphan")


class FamilyMember(Base):
    """A member of the household whose holdings roll up into family net worth (e.g. 'Me', 'Wife')."""
    __tablename__ = "family_members"
    __table_args__ = (UniqueConstraint("user_id", "name", name="uq_family_member_name_per_user"),)

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    relationship_type = Column(Enum(Relationship), default=Relationship.other, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="family_members")
    holdings = relationship("Holding", back_populates="family_member", cascade="all, delete-orphan")


class Asset(Base):
    """Catalog of tradeable / trackable assets. Shared across all users."""
    __tablename__ = "assets"
    __table_args__ = (UniqueConstraint("symbol", "asset_type", name="uq_symbol_type"),)

    id = Column(String(36), primary_key=True, default=gen_uuid)
    symbol = Column(String(64), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    asset_type = Column(Enum(AssetType), nullable=False, default=AssetType.stock)
    currency = Column(String(8), nullable=False, default="USD")
    exchange = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    holdings = relationship("Holding", back_populates="asset")
    price_cache = relationship("PriceCache", back_populates="asset", uselist=False, cascade="all, delete-orphan")


class Holding(Base):
    """A quantity of an asset owned by a specific family member."""
    __tablename__ = "holdings"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    family_member_id = Column(String(36), ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False)
    asset_id = Column(String(36), ForeignKey("assets.id"), nullable=False)
    quantity = Column(Float, nullable=False, default=0)
    avg_cost = Column(Float, nullable=True)  # average cost per unit, in asset currency
    account_name = Column(String(255), nullable=True)  # e.g. "Fidelity 401k", "Coinbase"
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    family_member = relationship("FamilyMember", back_populates="holdings")
    asset = relationship("Asset", back_populates="holdings")


class PriceCache(Base):
    """Latest fetched price for an asset, refreshed on demand / TTL basis."""
    __tablename__ = "price_cache"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    asset_id = Column(String(36), ForeignKey("assets.id", ondelete="CASCADE"), unique=True, nullable=False)
    price = Column(Float, nullable=False, default=0)
    currency = Column(String(8), nullable=False, default="USD")
    day_change_pct = Column(Float, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    asset = relationship("Asset", back_populates="price_cache")
