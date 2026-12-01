import pytest
from fastapi import status


def test_busca_por_nome(client):
    response = client.get("/medicamentos", params={"busca": "sinv"})

    assert response.status_code == status.HTTP_200_OK
    assert [m["name"] for m in response.json()] == ["SINVASTATINA"]


def test_busca_por_principio_ativo(client):
    response = client.get("/medicamentos", params={"busca": "oximetazolina"})

    assert [m["name"] for m in response.json()] == ["SINEX AP"]


def test_busca_por_nome_e_farmaceutica(client):
    response = client.get("/medicamentos", params={"busca": "sinvastatina sandoz"})

    assert [m["name"] for m in response.json()] == ["SINVASTATINA"]


def test_busca_com_farmaceutica_diferente_nao_encontra(client):
    response = client.get("/medicamentos", params={"busca": "sinvastatina procter"})

    assert response.json() == []


@pytest.mark.parametrize(
    "registro",
    ["100470472", "1.0047.0472", "1004704", "1004704720011", "1.0047.0472.001-1"],
)
def test_busca_pelo_numero_de_registro(client, registro):
    response = client.get("/medicamentos", params={"busca": registro})

    assert [m["name"] for m in response.json()] == ["SINVASTATINA"]


def test_busca_mostra_registros_ativos_primeiro(client):
    response = client.get("/medicamentos", params={"busca": "SIN"})

    nomes = [m["name"] for m in response.json()]
    assert nomes == ["SINUPRET", "SINVASTATINA", "SINEX AP"]


def test_busca_respeita_o_limite(client):
    response = client.get("/medicamentos", params={"busca": "sin", "limit": 1})

    assert len(response.json()) == 1


@pytest.mark.parametrize("params", [{}, {"busca": "s"}, {"busca": "sin", "limit": 0}])
def test_busca_invalida_retorna_422(client, params):
    response = client.get("/medicamentos", params=params)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_detalhe_do_medicamento(client):
    response = client.get("/medicamentos/123420002")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["regulatory_category"] == "Fitoterápico"


def test_medicamento_inexistente_retorna_404(client):
    response = client.get("/medicamentos/000")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Medicamento não encontrado na base da Anvisa"}
