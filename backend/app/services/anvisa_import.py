import csv
from collections.abc import Iterable
from datetime import date
from io import TextIOWrapper
from typing import BinaryIO

ANVISA_CSV_URL = "https://dados.anvisa.gov.br/dados/DADOS_ABERTOS_MEDICAMENTOS.csv"
ACTIVE_STATUS = "Ativo"


def parse_registration_expiry(value: str) -> date | None:
    """Converte o vencimento do registro no formato MMAAAA (ex.: 122029)."""
    value = (value or "").strip()
    if len(value) != 6 or not value.isdigit():
        return None
    month, year = int(value[:2]), int(value[2:])
    if not 1 <= month <= 12:
        return None
    return date(year, month, 1)


def clean(value: str | None) -> str | None:
    value = (value or "").strip()
    return value or None


def parse_rows(rows: Iterable[dict[str, str]]) -> list[dict]:
    """Seleciona os medicamentos do CSV, com um registro por número.

    Quando o mesmo número aparece mais de uma vez, a linha com situação
    "Ativo" tem preferência.
    """
    medications: dict[str, dict] = {}
    for row in rows:
        if clean(row.get("TIPO_PRODUTO")) != "MEDICAMENTO":
            continue
        registration = clean(row.get("NUMERO_REGISTRO_PRODUTO"))
        name = clean(row.get("NOME_PRODUTO"))
        if not registration or not name:
            continue

        current = medications.get(registration)
        status = clean(row.get("SITUACAO_REGISTRO")) or "Desconhecida"
        if current and current["registration_status"] == ACTIVE_STATUS:
            continue

        medications[registration] = {
            "registration_number": registration,
            "name": name,
            "active_ingredient": clean(row.get("PRINCIPIO_ATIVO")),
            "regulatory_category": clean(row.get("CATEGORIA_REGULATORIA")),
            "therapeutic_class": clean(row.get("CLASSE_TERAPEUTICA")),
            "company": clean(row.get("EMPRESA_DETENTORA_REGISTRO")),
            "registration_status": status,
            "registration_expiry": parse_registration_expiry(
                row.get("DATA_VENCIMENTO_REGISTRO", "")
            ),
        }
    return list(medications.values())


def read_csv(stream: BinaryIO) -> list[dict]:
    text = TextIOWrapper(stream, encoding="latin-1", newline="")
    return parse_rows(csv.DictReader(text, delimiter=";"))
