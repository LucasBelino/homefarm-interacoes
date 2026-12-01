from datetime import date, timedelta

import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.api.routes.stock_items import get_stock_item_service
from app.main import app
from app.repositories.medication import MedicationRepository
from app.repositories.stock_item import StockItemRepository
from app.services.stock_item import StockItemService

HOJE = date(2026, 11, 28)


@pytest.fixture(autouse=True)
def data_fixa(db_session: Session):
    """Faz a API calcular os status considerando HOJE como a data atual."""
    app.dependency_overrides[get_stock_item_service] = lambda: StockItemService(
        StockItemRepository(db_session),
        MedicationRepository(db_session),
        today=lambda: HOJE,
    )


def payload(**alteracoes) -> dict:
    dados = {
        "registration_number": "100470472",
        "batch": "L123",
        "expiry_date": (HOJE + timedelta(days=200)).isoformat(),
        "quantity": 2,
        "location": "Cozinha",
        "frequency": "De 8 em 8 horas",
        "notes": "Tomar à noite",
    }
    return {**dados, **alteracoes}


@pytest.fixture
def item_criado(client) -> dict:
    return client.post("/estoque", json=payload()).json()


def test_lista_vazia(client):
    response = client.get("/estoque")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


def test_cadastra_item(client):
    response = client.post("/estoque", json=payload())

    assert response.status_code == status.HTTP_201_CREATED
    corpo = response.json()
    assert corpo["status"] == "ok"
    assert corpo["frequency"] == "De 8 em 8 horas"
    assert corpo["days_to_expiry"] == 200
    assert corpo["medication"]["name"] == "SINVASTATINA"


def test_item_vencendo_recebe_status_vencendo(client):
    validade = (HOJE + timedelta(days=10)).isoformat()

    response = client.post("/estoque", json=payload(expiry_date=validade))

    assert response.json()["status"] == "vencendo"


def test_busca_item_por_id(client, item_criado):
    response = client.get(f"/estoque/{item_criado['id']}")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == item_criado


def test_filtra_por_status_e_local(client):
    vencido = (HOJE - timedelta(days=1)).isoformat()
    client.post("/estoque", json=payload(batch="A", expiry_date=vencido))
    client.post("/estoque", json=payload(batch="B", location="Banheiro"))

    vencidos = client.get("/estoque", params={"status": "vencido"}).json()
    banheiro = client.get("/estoque", params={"local": "Banheiro"}).json()

    assert [item["batch"] for item in vencidos] == ["A"]
    assert [item["batch"] for item in banheiro] == ["B"]


def test_status_invalido_no_filtro_retorna_422(client):
    response = client.get("/estoque", params={"status": "qualquer"})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_substitui_item(client, item_criado):
    response = client.put(
        f"/estoque/{item_criado['id']}",
        json=payload(quantity=1, notes=None, frequency="Uma vez após o almoço"),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["quantity"] == 1
    assert response.json()["notes"] is None
    assert response.json()["frequency"] == "Uma vez após o almoço"


def test_remove_item(client, item_criado):
    response = client.delete(f"/estoque/{item_criado['id']}")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert client.get(f"/estoque/{item_criado['id']}").status_code == 404


@pytest.mark.parametrize(
    ("dados", "codigo", "mensagem"),
    [
        (
            payload(registration_number="999999999"),
            status.HTTP_404_NOT_FOUND,
            "Medicamento não encontrado na base da Anvisa",
        ),
        (
            payload(registration_number="121430006"),
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "Registro inativo na Anvisa",
        ),
    ],
)
def test_regras_do_medicamento(client, dados, codigo, mensagem):
    response = client.post("/estoque", json=dados)

    assert response.status_code == codigo
    assert response.json() == {"detail": mensagem}


def test_lote_repetido_retorna_409(client, item_criado):
    response = client.post("/estoque", json=payload())

    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json() == {
        "detail": "Este lote já está cadastrado para o medicamento"
    }


@pytest.mark.parametrize(
    "alteracao",
    [{"quantity": 0}, {"batch": ""}, {"expiry_date": "amanhã"}],
)
def test_payload_invalido_retorna_422(client, alteracao):
    response = client.post("/estoque", json=payload(**alteracao))

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.parametrize(
    ("metodo", "corpo"),
    [("get", None), ("put", payload()), ("delete", None)],
)
def test_item_inexistente_retorna_404(client, metodo, corpo):
    response = client.request(metodo.upper(), "/estoque/999", json=corpo)

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Item 999 não encontrado no estoque"}
