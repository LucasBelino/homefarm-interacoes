from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.medication import MedicationSummary


class ExpiryStatus(StrEnum):
    EXPIRED = "vencido"
    EXPIRING = "vencendo"
    OK = "ok"


class StockItemBase(BaseModel):
    registration_number: str = Field(min_length=1, max_length=20)
    batch: str = Field(min_length=1, max_length=50)
    expiry_date: date
    quantity: int = Field(ge=1, le=999)
    location: str = Field(min_length=1, max_length=60)
    frequency: str | None = Field(default=None, max_length=120)
    notes: str | None = Field(default=None, max_length=300)


class StockItemCreate(StockItemBase):
    """Dados para cadastrar um item no estoque (POST)."""


class StockItemUpdate(StockItemBase):
    """Dados para substituir um item do estoque (PUT)."""


class StockItemRead(StockItemBase):
    """Item do estoque devolvido pela API, com o status da validade."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    status: ExpiryStatus
    days_to_expiry: int
    medication: MedicationSummary
