import argparse
import sys
from pathlib import Path

from app.database.session import get_session_factory
from app.repositories.interaction import InteractionRepository
from app.services.interaction_import import read_folder

DEFAULT_FOLDER = Path("data/interacoes")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Importa as interações geradas pelo projeto de ML."
    )
    parser.add_argument(
        "pasta",
        nargs="?",
        default=DEFAULT_FOLDER,
        type=Path,
        help="pasta com interacoes.csv e registro_farmacos.csv",
    )
    args = parser.parse_args()

    print(f"Lendo interações de {args.pasta}")
    interactions, ingredients = read_folder(args.pasta)
    if not interactions or not ingredients:
        sys.exit("Arquivos de interação vazios.")

    with get_session_factory()() as db:
        InteractionRepository(db).replace_all(interactions, ingredients)
    print(
        f"Importação concluída: {len(interactions)} interações e "
        f"{len(ingredients)} princípios ativos de medicamentos."
    )


if __name__ == "__main__":
    main()
