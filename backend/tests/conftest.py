from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.medication import Medication

MEDICAMENTOS = [
    {
        "registration_number": "100470472",
        "name": "SINVASTATINA",
        "active_ingredient": "sinvastatina",
        "regulatory_category": "Genérico",
        "therapeutic_class": "ANTILIPEMICOS",
        "company": "61286647000116 - SANDOZ DO BRASIL INDÚSTRIA FARMACÊUTICA LTDA",
        "registration_status": "Ativo",
    },
    {
        "registration_number": "121430006",
        "name": "SINEX AP",
        "active_ingredient": "cloridrato de oximetazolina",
        "regulatory_category": "Similar",
        "therapeutic_class": "DESCONGESTIONANTES NASAIS TOPICOS",
        "company": "67712562000139 - PROCTER & GAMBLE HIGIENE E COSMÉTICOS LTDA",
        "registration_status": "Inativo",
    },
    {
        "registration_number": "123420002",
        "name": "SINUPRET",
        "active_ingredient": "verbena officinalis l, gentiana lutea l.",
        "regulatory_category": "Fitoterápico",
        "therapeutic_class": None,
        "company": "19585186000116 - BIONORICA DO BRASIL LTDA",
        "registration_status": "Ativo",
    },
]


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    """Banco SQLite em memória, criado uma vez para toda a suíte."""
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(engine: Engine) -> Iterator[Session]:
    """Sessão com os medicamentos de exemplo; as tabelas são limpas ao final."""
    session = Session(engine)
    session.add_all(Medication(**dados) for dados in MEDICAMENTOS)
    session.commit()
    yield session
    session.close()
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    """Cliente HTTP de teste usando a sessão de banco do teste."""
    app.dependency_overrides[get_db] = lambda: db_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
