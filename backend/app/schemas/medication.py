from datetime import date

from pydantic import BaseModel, ConfigDict


class MedicationRead(BaseModel):
    """Medicamento da base de dados abertos da Anvisa."""

    model_config = ConfigDict(from_attributes=True)

    registration_number: str
    name: str
    active_ingredient: str | None
    regulatory_category: str | None
    therapeutic_class: str | None
    company: str | None
    registration_status: str
    registration_expiry: date | None


class MedicationSummary(BaseModel):
    """Dados do medicamento exibidos junto com o item do estoque."""

    model_config = ConfigDict(from_attributes=True)

    name: str
    active_ingredient: str | None
    company: str | None
    registration_status: str
