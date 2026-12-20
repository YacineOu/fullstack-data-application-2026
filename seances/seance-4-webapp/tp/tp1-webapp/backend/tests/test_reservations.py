from typing import Any

import pytest
from fastapi.testclient import TestClient


# --- POST /reservations ----------------------------------------------------

def test_creer_reservation_valide_renvoie_201_statut_active(
    client: TestClient, item_velo: dict[str, Any]
) -> None:
    response = client.post("/reservations", json={
        "item_id": item_velo["id"], "date_debut": "2027-09-01", "date_fin": "2027-09-05",
    })

    assert response.status_code == 201
    assert response.json()["statut"] == "active"


def test_reservation_creee_est_relisible(client: TestClient, reservation_active: dict[str, Any]) -> None:
    response = client.get(f"/reservations/{reservation_active['id']}")

    assert response.status_code == 200
    assert response.json() == reservation_active


@pytest.mark.parametrize(
    ("date_debut", "date_fin"),
    [("2027-09-05", "2027-09-01"), ("2027-09-05", "2027-09-05")],  # inversées, égales
)
def test_creer_reservation_avec_dates_invalides_renvoie_422(
    client: TestClient, date_debut: str, date_fin: str
) -> None:
    response = client.post("/reservations", json={
        "item_id": 1, "date_debut": date_debut, "date_fin": date_fin,
    })

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("payload", "champ_en_erreur"),
    [
        ({"item_id": 0, "date_debut": "2027-09-01", "date_fin": "2027-09-05"}, "item_id"),
        ({"item_id": 1, "date_debut": "pas-une-date", "date_fin": "2027-09-05"}, "date_debut"),
        ({"item_id": 1, "date_debut": "2027-09-01"}, "date_fin"),
        ({"item_id": 1, "date_debut": "2027-09-01", "date_fin": "2027-09-05", "statut": "annulee"}, "statut"),
    ],
)
def test_creer_reservation_avec_champ_invalide_renvoie_422(
    client: TestClient, payload: dict[str, Any], champ_en_erreur: str
) -> None:
    response = client.post("/reservations", json=payload)

    assert response.status_code == 422
    assert champ_en_erreur in [erreur["loc"][-1] for erreur in response.json()["detail"]]


# --- GET /reservations -----------------------------------------------------

def test_lister_reservations_renvoie_les_reservations(
    client: TestClient, reservation_active: dict[str, Any]
) -> None:
    response = client.get("/reservations")

    assert response.status_code == 200
    assert response.json() == [reservation_active]


def test_lister_reservations_filtre_par_item(client: TestClient) -> None:
    for item_id in (1, 2, 2):
        client.post("/reservations", json={
            "item_id": item_id, "date_debut": "2027-09-01", "date_fin": "2027-09-05",
        })

    response = client.get("/reservations", params={"item_id": 2})

    assert [r["item_id"] for r in response.json()] == [2, 2]


def test_lister_reservations_respecte_limit(client: TestClient) -> None:
    for _ in range(5):
        client.post("/reservations", json={
            "item_id": 1, "date_debut": "2027-09-01", "date_fin": "2027-09-05",
        })

    response = client.get("/reservations", params={"limit": 3})

    assert len(response.json()) == 3


@pytest.mark.parametrize("params", [{"limit": 500}, {"limit": 0}, {"item_id": 0}])
def test_lister_reservations_avec_parametre_invalide_renvoie_422(
    client: TestClient, params: dict[str, Any]
) -> None:
    response = client.get("/reservations", params=params)

    assert response.status_code == 422


# --- GET /reservations/{reservation_id} ------------------------------------

def test_lire_reservation_absente_renvoie_404(client: TestClient) -> None:
    response = client.get("/reservations/999")

    assert response.status_code == 404


def test_lire_reservation_avec_identifiant_invalide_renvoie_422(client: TestClient) -> None:
    response = client.get("/reservations/0")

    assert response.status_code == 422


# --- POST /reservations/{reservation_id}/annuler ---------------------------

def test_annuler_reservation_active_renvoie_200_statut_annulee(
    client: TestClient, reservation_active: dict[str, Any]
) -> None:
    response = client.post(f"/reservations/{reservation_active['id']}/annuler")

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"
    assert client.get(f"/reservations/{reservation_active['id']}").json()["statut"] == "annulee"


def test_annuler_une_reservation_deja_annulee_renvoie_409(
    client: TestClient, reservation_active: dict[str, Any]
) -> None:
    # Given : la réservation a déjà été annulée.
    client.post(f"/reservations/{reservation_active['id']}/annuler")

    # When : on demande une seconde annulation.
    response = client.post(f"/reservations/{reservation_active['id']}/annuler")

    # Then : l'API refuse avec un conflit, et la réservation reste annulée.
    assert response.status_code == 409
    assert client.get(f"/reservations/{reservation_active['id']}").json()["statut"] == "annulee"


def test_annuler_reservation_absente_renvoie_404(client: TestClient) -> None:
    response = client.post("/reservations/999/annuler")

    assert response.status_code == 404
