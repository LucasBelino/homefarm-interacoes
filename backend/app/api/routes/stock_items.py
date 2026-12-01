from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories.medication import MedicationRepository
from app.repositories.stock_item import StockItemRepository
from app.schemas.stock_item import (
    ExpiryStatus,
    StockItemCreate,
    StockItemRead,
    StockItemUpdate,
)
from app.services.medication import MedicationNotFoundError
from app.services.stock_item import (
    DuplicateBatchError,
    InactiveRegistrationError,
    StockItemNotFoundError,
    StockItemService,
)

router = APIRouter(prefix="/estoque", tags=["Estoque"])


def get_stock_item_service(
    db: Annotated[Session, Depends(get_db)],
) -> StockItemService:
    return StockItemService(StockItemRepository(db), MedicationRepository(db))


StockItemServiceDep = Annotated[StockItemService, Depends(get_stock_item_service)]


ERROR_STATUS = {
    StockItemNotFoundError: status.HTTP_404_NOT_FOUND,
    MedicationNotFoundError: status.HTTP_404_NOT_FOUND,
    InactiveRegistrationError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    DuplicateBatchError: status.HTTP_409_CONFLICT,
}
DOMAIN_ERRORS = tuple(ERROR_STATUS)


def to_http_error(error: Exception) -> HTTPException:
    return HTTPException(ERROR_STATUS[type(error)], str(error))


@router.get("", response_model=list[StockItemRead])
def list_stock_items(
    service: StockItemServiceDep,
    status_filter: Annotated[ExpiryStatus | None, Query(alias="status")] = None,
    local: Annotated[str | None, Query(max_length=60)] = None,
):
    return service.list_items(status=status_filter, location=local)


@router.get("/{item_id}", response_model=StockItemRead)
def get_stock_item(item_id: int, service: StockItemServiceDep):
    try:
        return service.get_item(item_id)
    except DOMAIN_ERRORS as error:
        raise to_http_error(error) from error


@router.post("", response_model=StockItemRead, status_code=status.HTTP_201_CREATED)
def create_stock_item(data: StockItemCreate, service: StockItemServiceDep):
    try:
        return service.create_item(data)
    except DOMAIN_ERRORS as error:
        raise to_http_error(error) from error


@router.put("/{item_id}", response_model=StockItemRead)
def replace_stock_item(
    item_id: int, data: StockItemUpdate, service: StockItemServiceDep
):
    try:
        return service.replace_item(item_id, data)
    except DOMAIN_ERRORS as error:
        raise to_http_error(error) from error


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_stock_item(item_id: int, service: StockItemServiceDep):
    try:
        service.delete_item(item_id)
    except DOMAIN_ERRORS as error:
        raise to_http_error(error) from error
