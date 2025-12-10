"""Pydantic schemas for payment API."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class CreatePaymentLinkRequest(BaseModel):
    """Request schema for creating a payment link."""

    phone: str = Field(..., description="User's phone number", min_length=1, max_length=20)
    amount: int = Field(..., description="Payment amount in smallest currency unit (e.g., cents, paise)", gt=0)
    currency: str = Field(..., description="ISO 4217 currency code (e.g., USD, INR, EUR)", min_length=3, max_length=3)
    description: str | None = Field(None, description="Optional payment description")

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: str) -> str:
        """Validate and normalize currency code."""
        return v.upper()

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Validate phone number format."""
        phone = v.strip()
        if not phone:
            raise ValueError("Phone number cannot be empty")
        return phone


class CreatePaymentLinkResponse(BaseModel):
    """Response schema for payment link creation."""

    payment_id: UUID = Field(..., description="Unique payment ID")
    payment_url: str = Field(..., description="Stripe payment link URL")
    expires_at: datetime = Field(..., description="Payment link expiration timestamp")
    status: str = Field(..., description="Payment status (pending, completed, failed, expired)")

    class Config:
        from_attributes = True


class PaymentStatusResponse(BaseModel):
    """Response schema for payment status query."""

    payment_id: UUID
    user_id: UUID
    amount: int
    currency: str
    status: str
    description: str | None
    payment_method: str | None
    created_at: datetime
    updated_at: datetime
    expires_at: datetime
    completed_at: datetime | None

    class Config:
        from_attributes = True
