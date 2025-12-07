from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import DeclarativeBase, Mapped, MappedAsDataclass, mapped_column
from sqlalchemy.sql.schema import MetaData


def get_utc_now() -> datetime:
    """Get current UTC datetime without timezone info."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(MappedAsDataclass, DeclarativeBase):
    """Base class for all database models."""

    type_annotation_map = {
        dict[str, Any]: MutableDict.as_mutable(JSONB),
        datetime: DateTime(timezone=False),
    }

    metadata = MetaData(
        naming_convention={
            'ix': 'ix_%(column_0_label)s',
            'uq': 'uq_%(table_name)s_%(column_0_name)s',
            'ck': 'ck_%(table_name)s_%(constraint_name)s',
            'fk': 'fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s',
            'pk': 'pk_%(table_name)s',
        }
    )


class IdentifierMixin(MappedAsDataclass):
    """Mixin for models with UUID primary key field.

    The UUID is generated at the database level using gen_random_uuid()
    via server_default on INSERT.
    """

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=text('gen_random_uuid()'), init=False
    )


class TimestampMixin(MappedAsDataclass):
    """Mixin for models with created_at and updated_at timestamp fields.

    Both timestamps are generated at the database level:
    - created_at: Set via CURRENT_TIMESTAMP on INSERT
    - updated_at: Set via CURRENT_TIMESTAMP on INSERT and auto-updated via database trigger on UPDATE
    """

    created_at: Mapped[datetime] = mapped_column(
        init=False, server_default=text('CURRENT_TIMESTAMP')
    )
    updated_at: Mapped[datetime] = mapped_column(
        init=False, server_default=text('CURRENT_TIMESTAMP')
    )


class SoftDeleteMixin(MappedAsDataclass):
    """Mixin for models with soft delete functionality via deleted_at timestamp."""

    deleted_at: Mapped[datetime | None] = mapped_column(default=None, init=False)

    @property
    def is_deleted(self) -> bool:
        """Check if the record is soft-deleted."""
        return self.deleted_at is not None

    def delete(self) -> None:
        """Mark the record as deleted with current UTC timestamp."""
        self.deleted_at = get_utc_now()

    def restore(self) -> None:
        """Restore a soft-deleted record by clearing the deleted_at timestamp."""
        self.deleted_at = None
