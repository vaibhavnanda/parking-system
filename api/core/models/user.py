from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.core.mixins import Base, IdentifierMixin, TimestampMixin


class User(Base, IdentifierMixin, TimestampMixin):
    """User model for storing user information."""

    __tablename__ = "users"

    name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)

    # Relationships (exclude from dataclass __init__)
    payments: Mapped[list["Payment"]] = relationship("Payment", back_populates="user", cascade="all, delete-orphan", init=False, default_factory=list)
