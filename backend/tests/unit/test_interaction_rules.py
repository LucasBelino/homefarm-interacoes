import csv
import io

import pytest

from app.models.interaction import DrugInteraction, MedicationIngredient
from app.schemas.interaction import InteractionAlert
from app.services.interaction import merge_hits, pair_alerts, sort_alerts
from app.services.interaction_import import parse_ingredients, parse_interactions


def alerta(
    severity: str, source: str = "DDInter", probability=None
) -> InteractionAlert:
    return InteractionAlert(
        medications_a=["A"],
        medications_b=["B"],
        drug_a="a",
        drug_b="b",
        severity=severity,
        source=source,
        probability=probability,
    )


def ingrediente(registro: str, droga: str) -> MedicationIngredient:
    return MedicationIngredient(
        registration_number=registro, drug_id=droga, drug_name=droga
    )


def test_ordena_por_gravidade():
    ordem = sort_alerts([alerta("Menor"), alerta("Grave"), alerta("Moderada")])

    assert [a.severity for a in ordem] == ["Grave", "Moderada", "Menor"]


def test_base_curada_vem_antes_da_previsao_na_mesma_gravidade():
    ordem = sort_alerts([alerta("Grave", "Modelo", 0.9), alerta("Grave", "DDInter")])

    assert [a.source for a in ordem] == ["DDInter", "Modelo"]


def test_previsao_mais_provavel_vem_primeiro():
    ordem = sort_alerts(
        [alerta("Grave", "Modelo", 0.6), alerta("Grave", "Modelo", 0.9)]
    )

    assert [a.probability for a in ordem] == [0.9, 0.6]


def test_cruza_todos_os_principios_ativos_de_um_medicamento_composto():
    conhecidas = {
        ("X", "Z"): DrugInteraction(
            drug_a="X",
            drug_b="Z",
            name_a="X",
            name_b="Z",
            severity="Grave",
            source="DDInter",
            probability=None,
        )
    }
    composto = [ingrediente("1", "X"), ingrediente("1", "Y")]

    alertas = pair_alerts(
        "COMPOSTO", composto, "OUTRO", [ingrediente("2", "Z")], conhecidas
    )

    assert len(alertas) == 1
    assert (alertas[0].ingredient_a.drug_id, alertas[0].ingredient_b.drug_id) == (
        "X",
        "Z",
    )


def test_mesmo_principio_ativo_nao_gera_alerta():
    alertas = pair_alerts(
        "A", [ingrediente("1", "X")], "B", [ingrediente("2", "X")], {}
    )

    assert alertas == []


CSV_INTERACOES = """a,b,nome_a,nome_b,prob_nenhuma,prob_menor,prob_moderada,prob_grave,classe_modelo,classe_alerta,gravidade_ddinter,origem,gravidade
D1,D2,varfarina,acido acetilsalicilico,0.02,0.06,0.14,0.78,Grave,Grave,Grave,DDInter,Grave
D3,D4,fluoxetina,tramadol,0.02,0.01,0.28,0.7,Grave,Grave,,Modelo,Grave
"""


def test_guarda_a_chance_de_interacao_so_das_previstas():
    linhas = parse_interactions(csv.DictReader(io.StringIO(CSV_INTERACOES)))

    assert linhas[0]["source"] == "DDInter"
    assert linhas[0]["probability"] is None
    assert linhas[1]["source"] == "Modelo"
    # 1 - P(Nenhuma) = 1 - 0,02
    assert linhas[1]["probability"] == pytest.approx(0.98)


def test_le_registros_sem_repetir_e_com_nome_do_farmaco():
    csv_registros = "registro,produto,farmaco_id\n1,X,D1\n1,X,D1\n1,X,D2\n"

    linhas = parse_ingredients(
        csv.DictReader(io.StringIO(csv_registros)), {"D1": "varfarina"}
    )

    assert len(linhas) == 2
    assert linhas[0]["drug_name"] == "varfarina"
    assert linhas[1]["drug_name"] == "D2"


def test_agrupa_remedios_com_o_mesmo_farmaco_num_alerta_so():
    """CLONAZEPAM e RIVOTRIL têm clonazepam; cruzar os dois com o AGIIGRIP
    deve gerar um alerta só para clonazepam + dipirona."""
    conhecidas = {
        ("CLON", "DIPI"): DrugInteraction(
            drug_a="CLON",
            drug_b="DIPI",
            name_a="clonazepam",
            name_b="dipirona",
            severity="Moderada",
            source="Modelo",
            probability=0.66,
        )
    }
    clonazepam = [ingrediente("1", "CLON")]
    rivotril = [ingrediente("2", "CLON")]
    agiigrip = [ingrediente("3", "DIPI"), ingrediente("3", "CAFE")]

    hits = pair_alerts("CLONAZEPAM", clonazepam, "AGIIGRIP DUO", agiigrip, conhecidas)
    hits += pair_alerts("AGIIGRIP DUO", agiigrip, "RIVOTRIL", rivotril, conhecidas)
    alertas = merge_hits(hits)

    assert len(alertas) == 1
    assert alertas[0].drug_a == "CLON"
    assert alertas[0].medications_a == ["CLONAZEPAM", "RIVOTRIL"]
    assert alertas[0].medications_b == ["AGIIGRIP DUO"]
