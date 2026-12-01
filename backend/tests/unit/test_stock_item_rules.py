from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas.stock_item import ExpiryStatus, StockItemCreate
from app.services.stock_item import classify_expiry

HOJE = date(2026, 11, 28)


@pytest.mark.parametrize(
    ("validade", "esperado"),
    [
        (date(2026, 11, 27), ExpiryStatus.EXPIRED),
        (date(2026, 11, 28), ExpiryStatus.EXPIRING),
        (date(2026, 12, 28), ExpiryStatus.EXPIRING),
        (date(2026, 12, 29), ExpiryStatus.OK),
    ],
)
def test_classifica_a_validade(validade, esperado):
    assert classify_expiry(validade, HOJE) == esperado


def dados_validos(**alteracoes) -> dict:
    dados = {
        "registration_number": "100470472",
        "batch": "L123",
        "expiry_date": "2027-05-01",
        "quantity": 2,
        "location": "Armário da cozinha",
    }
    return {**dados, **alteracoes}


def test_item_aceita_dados_validos():
    item = StockItemCreate(**dados_validos())

    assert item.expiry_date == date(2027, 5, 1)
    assert item.notes is None
    assert item.frequency is None


@pytest.mark.parametrize(
    "alteracao",
    [
        {"quantity": 0},
        {"quantity": 1000},
        {"batch": ""},
        {"location": ""},
        {"expiry_date": "31/12/2027"},
        {"notes": "x" * 301},
        {"frequency": "x" * 121},
    ],
)
def test_item_rejeita_dados_invalidos(alteracao):
    with pytest.raises(ValidationError):
        StockItemCreate(**dados_validos(**alteracao))
