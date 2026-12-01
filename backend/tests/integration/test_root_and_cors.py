from fastapi import status

ORIGEM_DO_FRONTEND = "http://localhost:5173"


def test_raiz_responde(client):
    response = client.get("/")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"message": "API do HomeFarm funcionando!"}


def test_cors_libera_a_origem_do_frontend(client):
    response = client.options(
        "/estoque",
        headers={
            "Origin": ORIGEM_DO_FRONTEND,
            "Access-Control-Request-Method": "PUT",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["access-control-allow-origin"] == ORIGEM_DO_FRONTEND


def test_cors_nao_libera_origem_desconhecida(client):
    response = client.get("/estoque", headers={"Origin": "http://outro-site.com"})

    assert "access-control-allow-origin" not in response.headers
