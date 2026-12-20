"""Feature recherche : GET /items?q=...&disponible=true filtre le catalogue public."""
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Item, User


@pytest.fixture
def catalogue(db: Session, alice: User) -> dict[str, Item]:
    items = {
        "velo": Item(owner_id=alice.id, titre="Vélo de ville", tarif_jour=Decimal("8.50")),
        "velo_course": Item(owner_id=alice.id, titre="VÉLO de course", tarif_jour=Decimal("12"), disponible=False),
        "perceuse": Item(owner_id=alice.id, titre="Perceuse", tarif_jour=Decimal("5")),
    }
    db.add_all(items.values())
    db.flush()
    return items


def _titres(response) -> set[str]:
    assert response.status_code == 200
    return {item["titre"] for item in response.json()}


def test_ac_01_1_recherche_titre_insensible_casse(client: TestClient, catalogue: dict[str, Item]) -> None:
    assert _titres(client.get("/items", params={"q": "vélo"})) == {"Vélo de ville", "VÉLO de course"}


def test_ac_01_2_recherche_disponibles_seul(client: TestClient, catalogue: dict[str, Item]) -> None:
    assert _titres(client.get("/items", params={"disponible": True})) == {"Vélo de ville", "Perceuse"}


def test_ac_01_2_recherche_disponibles_et_texte_combines(
    client: TestClient, catalogue: dict[str, Item]
) -> None:
    assert _titres(client.get("/items", params={"q": "vélo", "disponible": True})) == {"Vélo de ville"}


def test_ac_01_5_recherche_sans_filtre_liste_limitee_100(
    client: TestClient, db: Session, alice: User
) -> None:
    # Revue : avec plus de 100 objets, la liste demandée par le frontend (limit=100) en renvoie 100.
    db.add_all(Item(owner_id=alice.id, titre=f"Objet {n}", tarif_jour=Decimal("1")) for n in range(105))
    db.flush()

    response = client.get("/items", params={"limit": 100})

    assert response.status_code == 200
    assert len(response.json()) == 100
    assert client.get("/items", params={"limit": 101}).status_code == 422


def test_ac_01_6_recherche_publique_sans_connexion(
    client: TestClient, client_bob: TestClient, catalogue: dict[str, Item]
) -> None:
    params = {"q": "vélo", "disponible": True}
    anonyme = client.get("/items", params=params)

    assert anonyme.status_code == 200
    assert anonyme.json() == client_bob.get("/items", params=params).json()  # mêmes résultats
