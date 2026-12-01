import csv
import io
from datetime import date

import pytest

from app.services.anvisa_import import (
    parse_registration_expiry,
    parse_rows,
    read_csv,
)

CABECALHO = (
    "TIPO_PRODUTO;NOME_PRODUTO;DATA_FINALIZACAO_PROCESSO;CATEGORIA_REGULATORIA;"
    "NUMERO_REGISTRO_PRODUTO;DATA_VENCIMENTO_REGISTRO;NUMERO_PROCESSO;"
    "CLASSE_TERAPEUTICA;EMPRESA_DETENTORA_REGISTRO;SITUACAO_REGISTRO;"
    "PRINCIPIO_ATIVO"
)
SINVASTATINA = (
    '"MEDICAMENTO";"SINVASTATINA";"21/12/2009";"Genérico";100470472;"122029";'
    '"25351785832200816";"ANTILIPEMICOS";"61286647000116 - SANDOZ DO BRASIL '
    'INDÚSTRIA FARMACÊUTICA LTDA";"Ativo";"sinvastatina"'
)
SINUPRET_SEM_CLASSE = (
    '"MEDICAMENTO";"SINUPRET";"02/10/2023";"Fitoterápico";123420002;"102033";'
    '"25351657131202147";;"19585186000116 - BIONORICA DO BRASIL";"Ativo";'
    '"verbena officinalis l"'
)


def linhas(*registros: str) -> list[dict[str, str]]:
    texto = "\n".join([CABECALHO, *registros])
    return list(csv.DictReader(io.StringIO(texto), delimiter=";"))


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        ("122029", date(2029, 12, 1)),
        ("042006", date(2006, 4, 1)),
        ("", None),
        ("132029", None),
        ("abc", None),
    ],
)
def test_converte_vencimento_do_registro(valor, esperado):
    assert parse_registration_expiry(valor) == esperado


def test_converte_linha_do_csv_em_medicamento():
    [medicamento] = parse_rows(linhas(SINVASTATINA))

    assert medicamento["registration_number"] == "100470472"
    assert medicamento["name"] == "SINVASTATINA"
    assert medicamento["active_ingredient"] == "sinvastatina"
    assert medicamento["registration_status"] == "Ativo"
    assert medicamento["registration_expiry"] == date(2029, 12, 1)


def test_campo_vazio_vira_none():
    [medicamento] = parse_rows(linhas(SINUPRET_SEM_CLASSE))

    assert medicamento["therapeutic_class"] is None


def test_ignora_produtos_que_nao_sao_medicamento():
    outro_tipo = SINVASTATINA.replace('"MEDICAMENTO"', '"PRODUTO BIOLÓGICO"')

    assert parse_rows(linhas(outro_tipo)) == []


def test_registro_repetido_prefere_a_linha_ativa():
    inativo = SINVASTATINA.replace('"Ativo"', '"Inativo"')

    medicamentos = parse_rows(linhas(SINVASTATINA, inativo))

    assert len(medicamentos) == 1
    assert medicamentos[0]["registration_status"] == "Ativo"


def test_le_csv_em_latin1():
    conteudo = f"{CABECALHO}\n{SINVASTATINA}".encode("latin-1")

    [medicamento] = read_csv(io.BytesIO(conteudo))

    assert "INDÚSTRIA FARMACÊUTICA" in medicamento["company"]
