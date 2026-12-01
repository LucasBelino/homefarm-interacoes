from enum import StrEnum

from pydantic import BaseModel


class InteractionSource(StrEnum):
    KNOWN = "DDInter"
    PREDICTED = "Modelo"


class InteractionAlert(BaseModel):
    """Alerta de interação entre dois remédios do estoque."""

    medication_a: str
    medication_b: str
    drug_a: str
    drug_b: str
    severity: str
    source: InteractionSource
    probability: float | None
