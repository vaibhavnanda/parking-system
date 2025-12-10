from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.core.mixins import Base, IdentifierMixin, TimestampMixin


class Payment(Base, IdentifierMixin, TimestampMixin):
    """Payment model for tracking payment transactions."""

    __tablename__ = "payments"

    # Foreign Key to User
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    # Stripe IDs (required fields first)
    stripe_payment_link_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)

    # Payment Details (required fields)
    amount: Mapped[int] = mapped_column(Integer)  # Amount in smallest currency unit (cents, paise, etc.)
    currency: Mapped[str] = mapped_column(String(3))  # ISO 4217 currency code (e.g., USD, INR, EUR)

    # Timestamps (required field)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    # Optional fields with defaults
    stripe_payment_intent_id: Mapped[str | None] = mapped_column(String(255), default=None, index=True)
    description: Mapped[str | None] = mapped_column(Text, default=None)

    # Payment Status (with default)
    # Status values: "pending", "completed", "failed", "expired"
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)

    # Payment Method (captured from webhook)
    payment_method: Mapped[str | None] = mapped_column(String(50), default=None)

    # Optional timestamp
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    # Relationship (exclude from dataclass __init__)
    user: Mapped["User"] = relationship("User", back_populates="payments", init=False)
