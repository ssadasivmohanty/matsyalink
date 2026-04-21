"""MatsyaLink — Market, Catch Listing & Weather Cache Models"""

import uuid
from datetime import datetime, timezone, date
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Market(db.Model):
    __tablename__ = "markets"

    id              = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name            = db.Column(db.String(100), nullable=False)
    address         = db.Column(db.Text, nullable=False)
    district        = db.Column(db.String(100), nullable=False, index=True)
    state           = db.Column(db.String(50), nullable=False, index=True)
    latitude        = db.Column(db.Numeric(10, 7), nullable=False)
    longitude       = db.Column(db.Numeric(10, 7), nullable=False)
    contact         = db.Column(db.String(15))
    operating_hours = db.Column(db.String(100))
    is_active       = db.Column(db.Boolean, default=True, nullable=False)
    created_at      = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    prices = db.relationship("MarketPrice", back_populates="market", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Market {self.name} - {self.district}>"


class MarketPrice(db.Model):
    __tablename__ = "market_prices"
    __table_args__ = (
        db.UniqueConstraint("market_id", "species", "price_date", name="uq_market_species_date"),
        db.Index("idx_market_prices_date", "market_id", "price_date"),
        db.Index("idx_market_prices_species", "species", "price_date"),
    )

    id           = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    market_id    = db.Column(db.UUID(as_uuid=True), db.ForeignKey("markets.id", ondelete="CASCADE"), nullable=False)
    species      = db.Column(db.String(80), nullable=False)
    grade        = db.Column(db.String(20), default="A")
    price_per_kg = db.Column(db.Numeric(8, 2), nullable=False)
    availability = db.Column(db.String(20), default="available")
    price_date   = db.Column(db.Date, default=date.today, nullable=False)
    updated_by   = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    created_at   = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    market  = db.relationship("Market", back_populates="prices")
    vendor  = db.relationship("User", foreign_keys=[updated_by])


class CatchListing(db.Model):
    __tablename__ = "catch_listings"
    __table_args__ = (
        db.Index("idx_catch_listings_active", "user_id", "is_active"),
    )

    id               = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id          = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    species          = db.Column(db.String(80), nullable=False)
    quantity_kg      = db.Column(db.Numeric(8, 2), nullable=False)
    price_per_kg     = db.Column(db.Numeric(8, 2), nullable=False)
    available_until  = db.Column(db.DateTime(timezone=True), nullable=False)
    is_active        = db.Column(db.Boolean, default=True, nullable=False)
    contact_override = db.Column(db.String(15))
    created_at       = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="catch_listings")


class PriceAlert(db.Model):
    __tablename__ = "price_alerts"

    id              = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id         = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    species         = db.Column(db.String(80), nullable=False)
    threshold_price = db.Column(db.Numeric(8, 2), nullable=False)
    alert_above     = db.Column(db.Boolean, default=True, nullable=False)
    is_active       = db.Column(db.Boolean, default=True, nullable=False)
    created_at      = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    user = db.relationship("User")


class WeatherCache(db.Model):
    __tablename__ = "weather_cache"
    __table_args__ = (
        db.UniqueConstraint("district", "state", name="uq_weather_district_state"),
    )

    id            = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    district      = db.Column(db.String(100), nullable=False)
    state         = db.Column(db.String(50), nullable=False)
    current_data  = db.Column(db.JSON, nullable=False)
    forecast_data = db.Column(db.JSON, nullable=False)
    alerts_data   = db.Column(db.JSON)
    fetched_at    = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
