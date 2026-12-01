from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.stock_item import StockItem


class StockItemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(
        self,
        location: str | None = None,
        expires_from: date | None = None,
        expires_until: date | None = None,
    ) -> list[StockItem]:
        query = select(StockItem).order_by(StockItem.expiry_date, StockItem.id)
        if location:
            query = query.where(StockItem.location == location)
        if expires_from:
            query = query.where(StockItem.expiry_date >= expires_from)
        if expires_until:
            query = query.where(StockItem.expiry_date <= expires_until)
        return list(self.db.scalars(query))

    def get_by_id(self, item_id: int) -> StockItem | None:
        return self.db.get(StockItem, item_id)

    def get_by_batch(self, registration_number: str, batch: str) -> StockItem | None:
        query = select(StockItem).where(
            StockItem.registration_number == registration_number,
            StockItem.batch == batch,
        )
        return self.db.scalars(query).first()

    def create(self, item: StockItem) -> StockItem:
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item: StockItem) -> StockItem:
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item: StockItem) -> None:
        self.db.delete(item)
        self.db.commit()
