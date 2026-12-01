from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories.medication import MedicationRepository
from app.schemas.medication import MedicationRead
from app.services.medication import MedicationNotFoundError, MedicationService

router = APIRouter(prefix="/medicamentos", tags=["Medicamentos"])


def get_medication_service(
    db: Annotated[Session, Depends(get_db)],
) -> MedicationService:
    return MedicationService(MedicationRepository(db))


MedicationServiceDep = Annotated[MedicationService, Depends(get_medication_service)]


@router.get("", response_model=list[MedicationRead])
def search_medications(
    service: MedicationServiceDep,
    busca: Annotated[str, Query(min_length=2, max_length=100)],
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
):
    return service.search(busca, limit=limit)


@router.get("/{registration_number}", response_model=MedicationRead)
def get_medication(registration_number: str, service: MedicationServiceDep):
    try:
        return service.get_medication(registration_number)
    except MedicationNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error)) from error
