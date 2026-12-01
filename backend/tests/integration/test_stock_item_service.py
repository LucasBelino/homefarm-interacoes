from datetime import date

import pytest
from sqlalchemy.orm import Session

from app.repositories.medication import MedicationRepository
from app.repositories.stock_item import StockItemRepository
from app.schemas.stock_item import ExpiryStatus, StockItemCreate, StockItemUpdate
from app.services.medication import MedicationNotFoundError
from app.services.stock_item import (
    DuplicateBatchError,
    InactiveRegistrationError,
    StockItemNotFoundError,
    StockItemService,
)

HOJE = date(2026, 11, 28)


@pytest.fixture
def service(db_session: Session) -> StockItemService:
    """Service com repositórios reais e data de hoje fixa."""
    return StockItemService(
        StockItemRepository(db_session),
        MedicationRepository(db_session),
        today=lambda: HOJE,
    )


def novo_item(**alteracoes) -> StockItemCreate:
    dados = {
        "registration_number": "100470472",
        "batch": "L123",
        "expiry_date": date(2027, 5, 1),
        "quantity": 2,
        "location": "Cozinha",
    }
    return StockItemCreate(**{**dados, **alteracoes})


def test_cadastra_item_com_status_e_dados_do_medicamento(service):
    item = service.create_item(novo_item())

    assert item.id is not None
    assert item.status == ExpiryStatus.OK
    assert item.days_to_expiry == 154
    assert item.medication.name == "SINVASTATINA"
    assert item.medication.company.endswith(
        "SANDOZ DO BRASIL INDÚSTRIA FARMACÊUTICA LTDA"
    )


def test_nao_cadastra_medicamento_fora_da_base(service):
    with pytest.raises(MedicationNotFoundError):
        service.create_item(novo_item(registration_number="999999999"))


def test_nao_cadastra_medicamento_com_registro_inativo(service):
    with pytest.raises(InactiveRegistrationError):
        service.create_item(novo_item(registration_number="121430006"))


def test_nao_cadastra_lote_repetido_do_mesmo_medicamento(service):
    service.create_item(novo_item())

    with pytest.raises(DuplicateBatchError):
        service.create_item(novo_item(quantity=5))


def test_mesmo_lote_em_medicamentos_diferentes_e_permitido(service):
    service.create_item(novo_item())

    item = service.create_item(novo_item(registration_number="123420002"))

    assert item.batch == "L123"


def test_cadastra_item_com_frequencia_de_uso(service):
    item = service.create_item(novo_item(frequency="De 5 em 5 dias"))

    assert item.frequency == "De 5 em 5 dias"
    assert service.get_item(item.id).frequency == "De 5 em 5 dias"


def test_edicao_pode_manter_o_proprio_lote(service):
    criado = service.create_item(novo_item())

    editado = service.replace_item(
        criado.id, StockItemUpdate(**novo_item(quantity=1).model_dump())
    )

    assert editado.quantity == 1


def test_edicao_troca_o_medicamento(service):
    criado = service.create_item(novo_item())
    dados = novo_item(registration_number="123420002").model_dump()

    editado = service.replace_item(criado.id, StockItemUpdate(**dados))

    assert editado.medication.name == "SINUPRET"


def test_edicao_para_lote_de_outro_item_e_recusada(service):
    service.create_item(novo_item(batch="A1"))
    segundo = service.create_item(novo_item(batch="B2"))

    with pytest.raises(DuplicateBatchError):
        service.replace_item(
            segundo.id, StockItemUpdate(**novo_item(batch="A1").model_dump())
        )


@pytest.mark.parametrize(
    ("status", "lotes"),
    [
        (None, ["VENCIDO", "VENCENDO", "OK"]),
        (ExpiryStatus.EXPIRED, ["VENCIDO"]),
        (ExpiryStatus.EXPIRING, ["VENCENDO"]),
        (ExpiryStatus.OK, ["OK"]),
    ],
)
def test_lista_filtrando_por_status(service, status, lotes):
    service.create_item(novo_item(batch="OK", expiry_date=date(2027, 1, 10)))
    service.create_item(novo_item(batch="VENCIDO", expiry_date=date(2026, 10, 1)))
    service.create_item(novo_item(batch="VENCENDO", expiry_date=date(2026, 12, 5)))

    itens = service.list_items(status=status)

    assert [item.batch for item in itens] == lotes


def test_lista_filtrando_por_local(service):
    service.create_item(novo_item(batch="A", location="Cozinha"))
    service.create_item(novo_item(batch="B", location="Banheiro"))

    itens = service.list_items(location="Banheiro")

    assert [item.batch for item in itens] == ["B"]


def test_remove_item(service):
    criado = service.create_item(novo_item())

    service.delete_item(criado.id)

    assert service.list_items() == []


@pytest.mark.parametrize(
    "operacao",
    [
        lambda service: service.get_item(999),
        lambda service: service.replace_item(
            999, StockItemUpdate(**novo_item().model_dump())
        ),
        lambda service: service.delete_item(999),
    ],
    ids=["get", "replace", "delete"],
)
def test_operacoes_em_item_inexistente_levantam_erro(service, operacao):
    with pytest.raises(StockItemNotFoundError):
        operacao(service)
