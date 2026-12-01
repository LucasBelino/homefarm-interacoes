from itertools import combinations

from app.models.interaction import DrugInteraction, MedicationIngredient
from app.repositories.interaction import InteractionRepository
from app.repositories.medication import MedicationRepository
from app.repositories.stock_item import StockItemRepository
from app.schemas.interaction import InteractionAlert, InteractionSource
from app.services.medication import MedicationNotFoundError

SEVERITY_ORDER = {"Grave": 0, "Moderada": 1, "Menor": 2, "Desconhecida": 3}


def sort_alerts(alerts: list[InteractionAlert]) -> list[InteractionAlert]:
    """Mais graves primeiro; na mesma gravidade, a base curada vem antes da
    previsão do modelo, e previsões com maior probabilidade vêm antes."""
    return sorted(
        alerts,
        key=lambda a: (
            SEVERITY_ORDER.get(a.severity, 9),
            a.source != InteractionSource.KNOWN,
            -(a.probability or 0),
        ),
    )


def pair_alerts(
    medication_a: str,
    ingredients_a: list[MedicationIngredient],
    medication_b: str,
    ingredients_b: list[MedicationIngredient],
    known: dict[tuple[str, str], DrugInteraction],
) -> list[InteractionAlert]:
    """Alertas entre dois medicamentos: cruza cada fármaco de um com cada
    fármaco do outro (um medicamento pode ter mais de um princípio ativo)."""
    alerts = []
    for ia in ingredients_a:
        for ib in ingredients_b:
            if ia.drug_id == ib.drug_id:
                continue
            key = tuple(sorted((ia.drug_id, ib.drug_id)))
            interaction = known.get(key)
            if interaction is None:
                continue
            alerts.append(
                InteractionAlert(
                    medication_a=medication_a,
                    medication_b=medication_b,
                    drug_a=ia.drug_name,
                    drug_b=ib.drug_name,
                    severity=interaction.severity,
                    source=interaction.source,
                    probability=interaction.probability,
                )
            )
    return alerts


class InteractionService:
    """Confere se os remédios do estoque interagem entre si."""

    def __init__(
        self,
        interactions: InteractionRepository,
        stock: StockItemRepository,
        medications: MedicationRepository,
    ) -> None:
        self.interactions = interactions
        self.stock = stock
        self.medications = medications

    def stock_alerts(self) -> list[InteractionAlert]:
        """Interações entre todos os remédios que estão no estoque."""
        names = self._stock_medications()
        ingredients = self.interactions.ingredients_by_registration(list(names))
        known = self.interactions.between(self._drug_ids(ingredients))
        alerts = []
        for reg_a, reg_b in combinations(sorted(names), 2):
            alerts += pair_alerts(
                names[reg_a],
                ingredients.get(reg_a, []),
                names[reg_b],
                ingredients.get(reg_b, []),
                known,
            )
        return sort_alerts(alerts)

    def check_medication(self, registration_number: str) -> list[InteractionAlert]:
        """Interações que um medicamento teria com o que já está no estoque."""
        medication = self.medications.get_by_registration(registration_number)
        if medication is None:
            raise MedicationNotFoundError(registration_number)
        names = self._stock_medications()
        names.pop(registration_number, None)
        ingredients = self.interactions.ingredients_by_registration(
            [registration_number, *names]
        )
        known = self.interactions.between(self._drug_ids(ingredients))
        alerts = []
        for reg, name in names.items():
            alerts += pair_alerts(
                medication.name,
                ingredients.get(registration_number, []),
                name,
                ingredients.get(reg, []),
                known,
            )
        return sort_alerts(alerts)

    def _stock_medications(self) -> dict[str, str]:
        return {
            item.registration_number: item.medication.name for item in self.stock.list()
        }

    @staticmethod
    def _drug_ids(ingredients: dict[str, list[MedicationIngredient]]) -> set[str]:
        return {i.drug_id for group in ingredients.values() for i in group}
