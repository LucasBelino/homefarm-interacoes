from itertools import combinations
from typing import NamedTuple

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


class Hit(NamedTuple):
    """Um cruzamento encontrado entre um fármaco de cada medicamento."""

    key: tuple[str, str]
    medication_a: str
    ingredient_a: MedicationIngredient
    medication_b: str
    ingredient_b: MedicationIngredient
    interaction: DrugInteraction


def pair_alerts(
    medication_a: str,
    ingredients_a: list[MedicationIngredient],
    medication_b: str,
    ingredients_b: list[MedicationIngredient],
    known: dict[tuple[str, str], DrugInteraction],
) -> list[Hit]:
    """Cruza cada fármaco de um medicamento com cada fármaco do outro
    (um medicamento pode ter mais de um princípio ativo)."""
    hits = []
    for ia in ingredients_a:
        for ib in ingredients_b:
            if ia.drug_id == ib.drug_id:
                continue
            key = tuple(sorted((ia.drug_id, ib.drug_id)))
            interaction = known.get(key)
            if interaction is not None:
                hits.append(Hit(key, medication_a, ia, medication_b, ib, interaction))
    return hits


def merge_hits(hits: list[Hit]) -> list[InteractionAlert]:
    """Um alerta por par de fármacos.

    Se dois remédios têm o mesmo princípio ativo (ex.: CLONAZEPAM e RIVOTRIL),
    a interação com um terceiro aparece uma vez só, citando os dois remédios.
    """
    grupos: dict[tuple[str, str], dict] = {}
    for hit in hits:
        lados = {
            hit.ingredient_a.drug_id: (hit.medication_a, hit.ingredient_a.drug_name),
            hit.ingredient_b.drug_id: (hit.medication_b, hit.ingredient_b.drug_name),
        }
        grupo = grupos.setdefault(
            hit.key,
            {
                "a": [],
                "b": [],
                "drug_a": lados[hit.key[0]][1],
                "drug_b": lados[hit.key[1]][1],
                "interaction": hit.interaction,
            },
        )
        for lado, drug_id in (("a", hit.key[0]), ("b", hit.key[1])):
            remedio = lados[drug_id][0]
            if remedio not in grupo[lado]:
                grupo[lado].append(remedio)
    return [
        InteractionAlert(
            medications_a=g["a"],
            medications_b=g["b"],
            drug_a=g["drug_a"],
            drug_b=g["drug_b"],
            severity=g["interaction"].severity,
            source=g["interaction"].source,
            probability=g["interaction"].probability,
        )
        for g in grupos.values()
    ]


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
        hits = []
        for reg_a, reg_b in combinations(sorted(names), 2):
            hits += pair_alerts(
                names[reg_a],
                ingredients.get(reg_a, []),
                names[reg_b],
                ingredients.get(reg_b, []),
                known,
            )
        return sort_alerts(merge_hits(hits))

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
        hits = []
        for reg, name in names.items():
            hits += pair_alerts(
                medication.name,
                ingredients.get(registration_number, []),
                name,
                ingredients.get(reg, []),
                known,
            )
        return sort_alerts(merge_hits(hits))

    def _stock_medications(self) -> dict[str, str]:
        return {
            item.registration_number: item.medication.name for item in self.stock.list()
        }

    @staticmethod
    def _drug_ids(ingredients: dict[str, list[MedicationIngredient]]) -> set[str]:
        return {i.drug_id for group in ingredients.values() for i in group}
