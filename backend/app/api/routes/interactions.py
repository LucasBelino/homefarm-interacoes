from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories.interaction import InteractionRepository
from app.repositories.medication import MedicationRepository
from app.repositories.stock_item import StockItemRepository
from app.schemas.interaction import InteractionAlert
from app.services.interaction import InteractionService
from app.services.medication import MedicationNotFoundError

router = APIRouter(prefix="/interacoes", tags=["Interações"])


def get_interaction_service(
    db: Annotated[Session, Depends(get_db)],
) -> InteractionService:
    return InteractionService(
        InteractionRepository(db), StockItemRepository(db), MedicationRepository(db)
    )


InteractionServiceDep = Annotated[InteractionService, Depends(get_interaction_service)]


@router.get("", response_model=list[InteractionAlert])
def list_stock_interactions(service: InteractionServiceDep):
    """Interações entre os remédios que estão no estoque."""
    return service.stock_alerts()


@router.get("/verificar", response_model=list[InteractionAlert])
def check_medication(
    service: InteractionServiceDep,
    registro: Annotated[str, Query(min_length=1, max_length=20)],
):
    """Interações que o medicamento informado teria com o estoque atual."""
    try:
        return service.check_medication(registro)
    except MedicationNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error)) from error
