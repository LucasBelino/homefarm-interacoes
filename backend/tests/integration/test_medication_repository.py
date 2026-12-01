from app.models.medication import Medication
from app.repositories.medication import MedicationRepository


def test_upsert_insere_novos_e_atualiza_existentes(db_session):
    repository = MedicationRepository(db_session)
    linhas = [
        {
            "registration_number": "100470472",
            "name": "SINVASTATINA",
            "active_ingredient": "sinvastatina",
            "regulatory_category": "Genérico",
            "therapeutic_class": "ANTILIPEMICOS",
            "company": "SANDOZ",
            "registration_status": "Inativo",
            "registration_expiry": None,
        },
        {
            "registration_number": "555",
            "name": "NOVO MEDICAMENTO",
            "active_ingredient": None,
            "regulatory_category": None,
            "therapeutic_class": None,
            "company": None,
            "registration_status": "Ativo",
            "registration_expiry": None,
        },
    ]

    criados, atualizados = repository.upsert_many(linhas)

    assert (criados, atualizados) == (1, 1)
    db_session.expire_all()
    assert db_session.get(Medication, "100470472").registration_status == "Inativo"
    assert db_session.get(Medication, "555").name == "NOVO MEDICAMENTO"
