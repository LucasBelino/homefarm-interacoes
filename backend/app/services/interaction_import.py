"""Leitura das tabelas geradas pelo projeto de ML "Interação Medicamentosa".

Arquivos esperados na pasta de origem (copiados de `output/` daquele projeto):
    interacoes.csv         pares com interação conhecida (DDInter) ou prevista (Modelo)
    registro_farmacos.csv  registro Anvisa -> fármaco padronizado

O HomeFarm não treina nem executa o modelo: ele só consulta o resultado,
que foi calculado offline pelo projeto de ML.
"""

import csv
from collections.abc import Iterable
from pathlib import Path

PROBABILITY_COLUMN = {
    "Menor": "prob_menor",
    "Moderada": "prob_moderada",
    "Grave": "prob_grave",
}


def parse_interactions(rows: Iterable[dict[str, str]]) -> list[dict]:
    interactions = []
    for row in rows:
        severity = row["gravidade"]
        source = row["origem"]
        probability = None
        if source == "Modelo" and severity in PROBABILITY_COLUMN:
            probability = float(row[PROBABILITY_COLUMN[severity]])
        interactions.append(
            {
                "drug_a": row["a"],
                "drug_b": row["b"],
                "name_a": row["nome_a"],
                "name_b": row["nome_b"],
                "severity": severity,
                "source": source,
                "probability": probability,
            }
        )
    return interactions


def parse_ingredients(
    rows: Iterable[dict[str, str]], names: dict[str, str]
) -> list[dict]:
    seen = set()
    ingredients = []
    for row in rows:
        key = (row["registro"], row["farmaco_id"])
        if key in seen:
            continue
        seen.add(key)
        ingredients.append(
            {
                "registration_number": row["registro"],
                "drug_id": row["farmaco_id"],
                "drug_name": names.get(row["farmaco_id"], row["farmaco_id"]),
            }
        )
    return ingredients


def read_folder(folder: Path) -> tuple[list[dict], list[dict]]:
    with open(folder / "interacoes.csv", encoding="utf-8", newline="") as file:
        interactions = parse_interactions(csv.DictReader(file))
    names = {}
    for item in interactions:
        names[item["drug_a"]] = item["name_a"]
        names[item["drug_b"]] = item["name_b"]
    with open(folder / "registro_farmacos.csv", encoding="utf-8", newline="") as file:
        ingredients = parse_ingredients(csv.DictReader(file), names)
    return interactions, ingredients
