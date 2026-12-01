from app.models.medication import Medication
from app.repositories.medication import MedicationRepository


class MedicationNotFoundError(Exception):
    def __init__(self, registration_number: str) -> None:
        super().__init__("Medicamento não encontrado na base da Anvisa")
        self.registration_number = registration_number


class MedicationService:
    """Consulta à base de medicamentos importada da Anvisa."""

    def __init__(self, repository: MedicationRepository) -> None:
        self.repository = repository

    def search(self, term: str, limit: int = 20) -> list[Medication]:
        return self.repository.search(term.strip(), limit=limit)

    def get_medication(self, registration_number: str) -> Medication:
        medication = self.repository.get_by_registration(registration_number)
        if medication is None:
            raise MedicationNotFoundError(registration_number)
        return medication
