from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import Storage


# --- POST /items -----------------------------------------------------------

def test_creer_item_valide_renvoie_201_et_l_item(client: TestClient) -> None:
    response = client.post("/items", json={"titre": "Vélo de ville", "tarif_jour": 8.5})

    assert response.status_code == 201
    corps = response.json()
    assert corps["id"] == 1
    assert corps["titre"] == "Vélo de ville"
    assert corps["disponible"] is True  # valeur par défaut


def test_item_cree_est_relisible(client: TestClient, item_velo: dict[str, Any]) -> None:
    response = client.get(f"/items/{item_velo['id']}")

    assert response.status_code == 200
    assert response.json() == item_velo


@pytest.mark.parametrize(
    ("payload", "champ_en_erreur"),
    [
        ({"titre": "ab", "tarif_jour": 8.5}, "titre"),                                   # trop court
        ({"titre": "x" * 121, "tarif_jour": 8.5}, "titre"),                              # trop long
        ({"titre": "Vélo de ville", "tarif_jour": 0}, "tarif_jour"),                      # nul
        ({"titre": "Vélo de ville", "tarif_jour": -3}, "tarif_jour"),                     # négatif
        ({"titre": "Vélo de ville"}, "tarif_jour"),                                       # manquant
        ({"titre": "Vélo de ville", "tarif_jour": 8.5, "couleur": "rouge"}, "couleur"),  # inconnu
    ],
)
def test_creation_item_invalide_renvoie_422(
    client: TestClient, payload: dict[str, Any], champ_en_erreur: str
) -> None:
    response = client.post("/items", json=payload)

    assert response.status_code == 422
    champs = [erreur["loc"][-1] for erreur in response.json()["detail"]]
    assert champ_en_erreur in champs


# --- GET /items/{item_id} --------------------------------------------------

def test_lire_item_absent_renvoie_404(client: TestClient) -> None:
    response = client.get("/items/999")

    assert response.status_code == 404


@pytest.mark.parametrize("item_id", ["abc", "0", "-1"])
def test_lire_item_avec_identifiant_invalide_renvoie_422(client: TestClient, item_id: str) -> None:
    response = client.get(f"/items/{item_id}")

    assert response.status_code == 422


# --- GET /items ------------------------------------------------------------

def test_lister_sans_item_renvoie_liste_vide(client: TestClient) -> None:
    response = client.get("/items")

    assert response.status_code == 200
    assert response.json() == []


def test_lister_renvoie_les_items_crees(client: TestClient, item_velo: dict[str, Any]) -> None:
    response = client.get("/items")

    assert response.status_code == 200
    assert response.json() == [item_velo]


def test_lister_avec_skip_saute_les_premiers(client: TestClient, storage: Storage) -> None:
    # Given : cinquante items, insérés sans passer par cinquante requêtes HTTP.
    for i in range(1, 51):
        storage.items[i] = {"id": i, "titre": f"Item {i}", "description": None,
                            "tarif_jour": 5.0, "disponible": True}

    response = client.get("/items", params={"skip": 40, "limit": 20})

    assert [item["id"] for item in response.json()] == list(range(41, 51))


def test_lister_limite_par_defaut_a_20(client: TestClient, storage: Storage) -> None:
    for i in range(1, 31):
        storage.items[i] = {"id": i, "titre": f"Item {i}", "description": None,
                            "tarif_jour": 5.0, "disponible": True}

    response = client.get("/items")

    assert len(response.json()) == 20


def test_lister_filtre_par_titre_sans_tenir_compte_de_la_casse(client: TestClient) -> None:
    client.post("/items", json={"titre": "Vélo de ville", "tarif_jour": 8.5})
    client.post("/items", json={"titre": "Perceuse", "tarif_jour": 4})

    response = client.get("/items", params={"q": "VÉLO"})

    assert [item["titre"] for item in response.json()] == ["Vélo de ville"]


def test_lister_filtre_par_disponibilite(client: TestClient) -> None:
    client.post("/items", json={"titre": "Vélo de ville", "tarif_jour": 8.5, "disponible": True})
    client.post("/items", json={"titre": "Perceuse", "tarif_jour": 4, "disponible": False})

    response = client.get("/items", params={"disponible": "false"})

    assert [item["titre"] for item in response.json()] == ["Perceuse"]


@pytest.mark.parametrize(
    "params",
    [{"limit": 500}, {"limit": 0}, {"skip": -1}, {"disponible": "peut-etre"}],
)
def test_lister_avec_parametre_invalide_renvoie_422(client: TestClient, params: dict[str, Any]) -> None:
    response = client.get("/items", params=params)

    assert response.status_code == 422


# --- PUT /items/{item_id} --------------------------------------------------

def test_remplacer_item_modifie_tous_les_champs(client: TestClient, item_velo: dict[str, Any]) -> None:
    nouveau = {"titre": "Vélo pliant", "description": None, "tarif_jour": 10, "disponible": False}

    response = client.put(f"/items/{item_velo['id']}", json=nouveau)

    assert response.status_code == 200
    assert response.json() == {"id": item_velo["id"], **nouveau}


def test_remplacer_item_absent_renvoie_404(client: TestClient) -> None:
    response = client.put("/items/999", json={"titre": "Vélo pliant", "tarif_jour": 10})

    assert response.status_code == 404


# --- PATCH /items/{item_id} ------------------------------------------------

def test_patch_un_seul_champ_laisse_les_autres_inchanges(
    client: TestClient, item_velo: dict[str, Any]
) -> None:
    response = client.patch(f"/items/{item_velo['id']}", json={"tarif_jour": 3})

    assert response.status_code == 200
    assert response.json() == {**item_velo, "tarif_jour": 3}


def test_patch_item_absent_renvoie_404(client: TestClient) -> None:
    response = client.patch("/items/999", json={"tarif_jour": 3})

    assert response.status_code == 404


@pytest.mark.parametrize(
    ("payload", "champ_en_erreur"),
    [
        ({"titre": None}, None),            # null explicite (bug corrigé en séance 1)
        ({"tarif_jour": None}, None),
        ({"titrre": "Vélo"}, "titrre"),     # faute de frappe : champ inconnu
        ({"tarif_jour": 0}, "tarif_jour"),
    ],
)
def test_patch_invalide_renvoie_422_et_ne_modifie_pas_l_item(
    client: TestClient, item_velo: dict[str, Any], payload: dict[str, Any], champ_en_erreur: str | None
) -> None:
    response = client.patch(f"/items/{item_velo['id']}", json=payload)

    assert response.status_code == 422
    if champ_en_erreur is not None:
        assert champ_en_erreur in [erreur["loc"][-1] for erreur in response.json()["detail"]]
    assert client.get(f"/items/{item_velo['id']}").json() == item_velo


def test_patch_peut_effacer_la_description(client: TestClient, item_velo: dict[str, Any]) -> None:
    response = client.patch(f"/items/{item_velo['id']}", json={"description": None})

    assert response.status_code == 200
    assert response.json()["description"] is None


# --- DELETE /items/{item_id} -----------------------------------------------

def test_supprimer_item_renvoie_204_puis_404(client: TestClient, item_velo: dict[str, Any]) -> None:
    response = client.delete(f"/items/{item_velo['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/items/{item_velo['id']}").status_code == 404


def test_supprimer_item_absent_renvoie_404(client: TestClient) -> None:
    response = client.delete("/items/999")

    assert response.status_code == 404
