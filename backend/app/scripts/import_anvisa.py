import argparse
import sys
from urllib.request import urlopen

from app.database.session import get_session_factory
from app.repositories.medication import MedicationRepository
from app.services.anvisa_import import ANVISA_CSV_URL, read_csv


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Importa os medicamentos dos dados abertos da Anvisa."
    )
    parser.add_argument(
        "origem",
        nargs="?",
        default=ANVISA_CSV_URL,
        help="caminho de um CSV local ou URL (padrão: dados abertos da Anvisa)",
    )
    args = parser.parse_args()

    print(f"Lendo medicamentos de {args.origem}")
    if args.origem.startswith(("http://", "https://")):
        with urlopen(args.origem, timeout=120) as response:
            rows = read_csv(response)
    else:
        with open(args.origem, "rb") as file:
            rows = read_csv(file)

    if not rows:
        sys.exit("Nenhum medicamento encontrado no arquivo.")

    with get_session_factory()() as db:
        created, updated = MedicationRepository(db).upsert_many(rows)
    print(f"Importação concluída: {created} novos e {updated} atualizados.")


if __name__ == "__main__":
    main()
