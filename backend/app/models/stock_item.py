from datetime import date

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.medication import Medication


class StockItem(Base):
    __tablename__ = "stock_items"
    __table_args__ = (
        UniqueConstraint("registration_number", "batch", name="uq_stock_item_batch"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    registration_number: Mapped[str] = mapped_column(
        ForeignKey("medications.registration_number")
    )
    batch: Mapped[str] = mapped_column(String(50))
    expiry_date: Mapped[date]
    quantity: Mapped[int]
    location: Mapped[str] = mapped_column(String(60))
    frequency: Mapped[str | None] = mapped_column(String(120))
    notes: Mapped[str | None] = mapped_column(String(300))

    medication: Mapped[Medication] = relationship(lazy="joined")
