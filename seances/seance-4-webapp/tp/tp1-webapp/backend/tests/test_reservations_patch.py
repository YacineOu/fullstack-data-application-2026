from typing import Any

import pytest
from fastapi.testclient import TestClient


def test_patch_statut_annulee_annule_la_reservation(
    client: TestClient, reservation_active: dict[str, Any]
) -> None:
    response = client.patch(f"/reservations/{reservation_active['id']}", json={"statut": "annulee"})

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_patch_sur_une_reservation_deja_annulee_renvoie_409(
    client: TestClient, reservation_active: dict[str, Any]
) -> None:
    client.patch(f"/reservations/{reservation_active['id']}", json={"statut": "annulee"})

    response = client.patch(f"/reservations/{reservation_active['id']}", json={"statut": "annulee"})

    assert response.status_code == 409


def test_patch_sur_une_reservation_absente_renvoie_404(client: TestClient) -> None:
    response = client.patch("/reservations/999", json={"statut": "annulee"})

    assert response.status_code == 404


@pytest.mark.parametrize("payload", [{"statut": "active"}, {"statut": "terminee"}, {}, {"statut": "annulee", "x": 1}])
def test_patch_avec_un_corps_invalide_renvoie_422(
    client: TestClient, reservation_active: dict[str, Any], payload: dict[str, Any]
) -> None:
    response = client.patch(f"/reservations/{reservation_active['id']}", json=payload)

    assert response.status_code == 422
