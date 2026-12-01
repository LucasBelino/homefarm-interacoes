from sqlalchemy import ColumnElement, case, insert, or_, select, update
from sqlalchemy.orm import Session

from app.models.medication import Medication

PRODUCT_REGISTRATION_LENGTH = 9


class MedicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def search(self, term: str, limit: int = 20) -> list[Medication]:
        """Cada palavra do termo precisa aparecer no nome, no princípio ativo,
        na farmacêutica ou no início do número de registro.

        O registro impresso na embalagem tem 13 dígitos: os 9 primeiros
        identificam o produto, que é o número guardado na base da Anvisa.
        """
        conditions = [self._matches(word) for word in term.split()]
        active_first = case((Medication.registration_status == "Ativo", 0), else_=1)
        query = (
            select(Medication)
            .where(*conditions)
            .order_by(active_first, Medication.name)
            .limit(limit)
        )
        return list(self.db.scalars(query))

    @staticmethod
    def _matches(word: str) -> ColumnElement[bool]:
        pattern = f"%{word}%"
        options = [
            Medication.name.ilike(pattern),
            Medication.active_ingredient.ilike(pattern),
            Medication.company.ilike(pattern),
        ]
        digits = word.replace(".", "").replace("-", "")
        if digits.isdigit():
            digits = digits[:PRODUCT_REGISTRATION_LENGTH]
            options.append(Medication.registration_number.startswith(digits))
        return or_(*options)

    def get_by_registration(self, registration_number: str) -> Medication | None:
        return self.db.get(Medication, registration_number)

    def upsert_many(self, rows: list[dict]) -> tuple[int, int]:
        existing = set(self.db.scalars(select(Medication.registration_number)))
        new_rows = [r for r in rows if r["registration_number"] not in existing]
        changed_rows = [r for r in rows if r["registration_number"] in existing]
        if new_rows:
            self.db.execute(insert(Medication), new_rows)
        if changed_rows:
            self.db.execute(update(Medication), changed_rows)
        self.db.commit()
        return len(new_rows), len(changed_rows)
