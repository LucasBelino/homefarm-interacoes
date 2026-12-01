from enum import StrEnum

from pydantic import BaseModel


class InteractionSource(StrEnum):
    KNOWN = "DDInter"
    PREDICTED = "Modelo"


class InteractionAlert(BaseModel):
    """Alerta de interação entre dois fármacos do estoque.

    `medications_a` são os remédios que contêm `drug_a` e `medications_b`,
    os que contêm `drug_b`.
    """

    medications_a: list[str]
    medications_b: list[str]
    drug_a: str
    drug_b: str
    severity: str
    source: InteractionSource
    probability: float | None
