from collections import defaultdict

from sqlalchemy import delete, insert, select
from sqlalchemy.orm import Session

from app.models.interaction import DrugInteraction, MedicationIngredient

CHUNK = 5_000


class InteractionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def ingredients_by_registration(
        self, registrations: list[str]
    ) -> dict[str, list[MedicationIngredient]]:
        if not registrations:
            return {}
        query = select(MedicationIngredient).where(
            MedicationIngredient.registration_number.in_(registrations)
        )
        result: dict[str, list[MedicationIngredient]] = defaultdict(list)
        for ingredient in self.db.scalars(query):
            result[ingredient.registration_number].append(ingredient)
        return result

    def between(self, drug_ids: set[str]) -> dict[tuple[str, str], DrugInteraction]:
        """Todas as interações em que os dois fármacos estão em `drug_ids`."""
        if len(drug_ids) < 2:
            return {}
        ids = list(drug_ids)
        query = select(DrugInteraction).where(
            DrugInteraction.drug_a.in_(ids), DrugInteraction.drug_b.in_(ids)
        )
        return {(i.drug_a, i.drug_b): i for i in self.db.scalars(query)}

    def replace_all(self, interactions: list[dict], ingredients: list[dict]) -> None:
        """Substitui as tabelas pelo resultado mais recente do modelo."""
        self.db.execute(delete(DrugInteraction))
        self.db.execute(delete(MedicationIngredient))
        for start in range(0, len(interactions), CHUNK):
            self.db.execute(
                insert(DrugInteraction), interactions[start : start + CHUNK]
            )
        for start in range(0, len(ingredients), CHUNK):
            self.db.execute(
                insert(MedicationIngredient), ingredients[start : start + CHUNK]
            )
        self.db.commit()
