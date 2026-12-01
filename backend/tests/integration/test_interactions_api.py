import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.models.interaction import DrugInteraction, MedicationIngredient
from app.models.medication import Medication

VALIDADE = "2035-01-01"


@pytest.fixture(autouse=True)
def interacoes(db_session: Session):
    """Três remédios com princípios ativos e duas interações entre eles:
    sinvastatina + claritromicina (conhecida, Grave) e
    claritromicina + dipirona (prevista pelo modelo, Moderada)."""
    db_session.add_all(
        [
            Medication(
                registration_number="900000001",
                name="CLARITROMICINA",
                active_ingredient="claritromicina",
                registration_status="Ativo",
            ),
            Medication(
                registration_number="900000002",
                name="NOVALGINA",
                active_ingredient="dipirona monoidratada",
                registration_status="Ativo",
            ),
            MedicationIngredient(
                registration_number="100470472",
                drug_id="D_SIMV",
                drug_name="sinvastatina",
            ),
            MedicationIngredient(
                registration_number="900000001",
                drug_id="D_CLAR",
                drug_name="claritromicina",
            ),
            MedicationIngredient(
                registration_number="900000002", drug_id="D_DIPI", drug_name="dipirona"
            ),
            DrugInteraction(
                drug_a="D_CLAR",
                drug_b="D_SIMV",
                name_a="claritromicina",
                name_b="sinvastatina",
                severity="Grave",
                source="DDInter",
                probability=None,
            ),
            DrugInteraction(
                drug_a="D_CLAR",
                drug_b="D_DIPI",
                name_a="claritromicina",
                name_b="dipirona",
                severity="Moderada",
                source="Modelo",
                probability=0.81,
            ),
        ]
    )
    db_session.commit()


def adicionar(client, registro: str, lote: str = "L1") -> None:
    resposta = client.post(
        "/estoque",
        json={
            "registration_number": registro,
            "batch": lote,
            "expiry_date": VALIDADE,
            "quantity": 1,
            "location": "Cozinha",
        },
    )
    assert resposta.status_code == status.HTTP_201_CREATED


def test_estoque_vazio_nao_tem_alertas(client):
    resposta = client.get("/interacoes")

    assert resposta.status_code == status.HTTP_200_OK
    assert resposta.json() == []


def test_um_remedio_sozinho_nao_gera_alerta(client):
    adicionar(client, "100470472")

    assert client.get("/interacoes").json() == []


def test_alerta_interacao_conhecida_do_estoque(client):
    adicionar(client, "100470472")
    adicionar(client, "900000001")

    alertas = client.get("/interacoes").json()

    assert len(alertas) == 1
    assert alertas[0]["severity"] == "Grave"
    assert alertas[0]["source"] == "DDInter"
    assert {alertas[0]["drug_a"], alertas[0]["drug_b"]} == {
        "sinvastatina",
        "claritromicina",
    }


def test_ordena_grave_antes_de_moderada(client):
    adicionar(client, "100470472")
    adicionar(client, "900000001")
    adicionar(client, "900000002")

    alertas = client.get("/interacoes").json()

    assert [a["severity"] for a in alertas] == ["Grave", "Moderada"]
    assert alertas[1]["source"] == "Modelo"
    assert alertas[1]["probability"] == pytest.approx(0.81)


def test_mesmo_remedio_em_dois_lotes_nao_interage_consigo(client):
    adicionar(client, "100470472", "L1")
    adicionar(client, "100470472", "L2")

    assert client.get("/interacoes").json() == []


def test_verifica_medicamento_antes_de_cadastrar(client):
    adicionar(client, "100470472")

    alertas = client.get(
        "/interacoes/verificar", params={"registro": "900000001"}
    ).json()

    assert len(alertas) == 1
    assert alertas[0]["medications_a"] == ["CLARITROMICINA"]
    assert alertas[0]["medications_b"] == ["SINVASTATINA"]


def test_verifica_medicamento_sem_interacao(client):
    adicionar(client, "100470472")

    resposta = client.get("/interacoes/verificar", params={"registro": "900000002"})

    assert resposta.status_code == status.HTTP_200_OK
    assert resposta.json() == []


def test_verifica_medicamento_fora_da_base(client):
    resposta = client.get("/interacoes/verificar", params={"registro": "000000000"})

    assert resposta.status_code == status.HTTP_404_NOT_FOUND
    assert resposta.json()["detail"] == "Medicamento não encontrado na base da Anvisa"


def test_nao_repete_interacao_de_remedios_com_o_mesmo_farmaco(
    client, db_session: Session
):
    """Dois remédios de sinvastatina com a claritromicina: um alerta só,
    citando os dois remédios de sinvastatina."""
    db_session.add_all(
        [
            Medication(
                registration_number="900000003",
                name="ZOCOR",
                active_ingredient="sinvastatina",
                registration_status="Ativo",
            ),
            MedicationIngredient(
                registration_number="900000003",
                drug_id="D_SIMV",
                drug_name="sinvastatina",
            ),
        ]
    )
    db_session.commit()
    adicionar(client, "100470472")
    adicionar(client, "900000003")
    adicionar(client, "900000001")

    alertas = client.get("/interacoes").json()

    assert len(alertas) == 1
    assert alertas[0]["medications_a"] == ["CLARITROMICINA"]
    assert sorted(alertas[0]["medications_b"]) == ["SINVASTATINA", "ZOCOR"]
