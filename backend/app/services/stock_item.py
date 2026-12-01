from collections.abc import Callable
from datetime import date, timedelta

from app.models.stock_item import StockItem
from app.repositories.medication import MedicationRepository
from app.repositories.stock_item import StockItemRepository
from app.schemas.stock_item import (
    ExpiryStatus,
    StockItemCreate,
    StockItemRead,
    StockItemUpdate,
)
from app.services.medication import MedicationNotFoundError

EXPIRING_WINDOW_DAYS = 30


class StockItemNotFoundError(Exception):
    def __init__(self, item_id: int) -> None:
        super().__init__(f"Item {item_id} não encontrado no estoque")
        self.item_id = item_id


class InactiveRegistrationError(Exception):
    def __init__(self, registration_number: str) -> None:
        super().__init__("Registro inativo na Anvisa")
        self.registration_number = registration_number


class DuplicateBatchError(Exception):
    def __init__(self, batch: str) -> None:
        super().__init__("Este lote já está cadastrado para o medicamento")
        self.batch = batch


def classify_expiry(expiry_date: date, today: date) -> ExpiryStatus:
    if expiry_date < today:
        return ExpiryStatus.EXPIRED
    if expiry_date <= today + timedelta(days=EXPIRING_WINDOW_DAYS):
        return ExpiryStatus.EXPIRING
    return ExpiryStatus.OK


class StockItemService:
    """Regras de negócio do estoque de medicamentos de casa."""

    def __init__(
        self,
        repository: StockItemRepository,
        medications: MedicationRepository,
        today: Callable[[], date] = date.today,
    ) -> None:
        self.repository = repository
        self.medications = medications
        self.today = today

    def list_items(
        self, status: ExpiryStatus | None = None, location: str | None = None
    ) -> list[StockItemRead]:
        today = self.today()
        window_end = today + timedelta(days=EXPIRING_WINDOW_DAYS)
        ranges = {
            ExpiryStatus.EXPIRED: (None, today - timedelta(days=1)),
            ExpiryStatus.EXPIRING: (today, window_end),
            ExpiryStatus.OK: (window_end + timedelta(days=1), None),
        }
        expires_from, expires_until = ranges.get(status, (None, None))
        items = self.repository.list(location, expires_from, expires_until)
        return [self._to_read(item) for item in items]

    def get_item(self, item_id: int) -> StockItemRead:
        return self._to_read(self._get_model(item_id))

    def create_item(self, data: StockItemCreate) -> StockItemRead:
        self._validate(data)
        item = self.repository.create(StockItem(**data.model_dump()))
        return self._to_read(item)

    def replace_item(self, item_id: int, data: StockItemUpdate) -> StockItemRead:
        item = self._get_model(item_id)
        self._validate(data, item_id)
        for field, value in data.model_dump().items():
            setattr(item, field, value)
        return self._to_read(self.repository.update(item))

    def delete_item(self, item_id: int) -> None:
        self.repository.delete(self._get_model(item_id))

    def _get_model(self, item_id: int) -> StockItem:
        item = self.repository.get_by_id(item_id)
        if item is None:
            raise StockItemNotFoundError(item_id)
        return item

    def _validate(
        self, data: StockItemCreate | StockItemUpdate, item_id: int | None = None
    ) -> None:
        medication = self.medications.get_by_registration(data.registration_number)
        if medication is None:
            raise MedicationNotFoundError(data.registration_number)
        if medication.registration_status != "Ativo":
            raise InactiveRegistrationError(data.registration_number)
        existing = self.repository.get_by_batch(data.registration_number, data.batch)
        if existing is not None and existing.id != item_id:
            raise DuplicateBatchError(data.batch)

    def _to_read(self, item: StockItem) -> StockItemRead:
        today = self.today()
        return StockItemRead(
            id=item.id,
            registration_number=item.registration_number,
            batch=item.batch,
            expiry_date=item.expiry_date,
            quantity=item.quantity,
            location=item.location,
            frequency=item.frequency,
            notes=item.notes,
            status=classify_expiry(item.expiry_date, today),
            days_to_expiry=(item.expiry_date - today).days,
            medication=item.medication,
        )
