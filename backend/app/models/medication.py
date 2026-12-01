from datetime import date

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Medication(Base):
    __tablename__ = "medications"

    registration_number: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(index=True)
    active_ingredient: Mapped[str | None]
    regulatory_category: Mapped[str | None]
    therapeutic_class: Mapped[str | None]
    company: Mapped[str | None]
    registration_status: Mapped[str]
    registration_expiry: Mapped[date | None]
