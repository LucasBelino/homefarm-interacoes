from sqlalchemy import Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class MedicationIngredient(Base):
    """Princípio ativo padronizado de cada medicamento da Anvisa.

    Vem da tabela `registro_farmacos.csv` gerada pelo projeto de ML
    (Interação Medicamentosa): o mesmo fármaco recebe o mesmo `drug_id`
    em todos os produtos, independente do sal ou do nome comercial.
    """

    __tablename__ = "medication_ingredients"

    registration_number: Mapped[str] = mapped_column(String(20), primary_key=True)
    drug_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    drug_name: Mapped[str] = mapped_column(String(120))


class DrugInteraction(Base):
    """Interação entre dois fármacos, conhecida ou prevista pelo modelo de ML.

    `source` = "DDInter" quando a interação está na base curada e "Modelo"
    quando foi prevista; nesse caso `probability` é a chance de existir
    interação estimada pelo modelo, ou seja, 1 - P(Nenhuma).
    Os pares são guardados com drug_a < drug_b.
    """

    __tablename__ = "drug_interactions"
    __table_args__ = (
        UniqueConstraint("drug_a", "drug_b", name="uq_drug_interaction_pair"),
        Index("ix_drug_interactions_drug_b", "drug_b"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    drug_a: Mapped[str] = mapped_column(String(30))
    drug_b: Mapped[str] = mapped_column(String(30))
    name_a: Mapped[str] = mapped_column(String(120))
    name_b: Mapped[str] = mapped_column(String(120))
    severity: Mapped[str] = mapped_column(String(20))
    source: Mapped[str] = mapped_column(String(20))
    probability: Mapped[float | None]
