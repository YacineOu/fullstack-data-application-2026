"""Feature historique : GET /reservations/moi, les réservations de l'emprunteur connecté."""
from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Item, Reservation, User


def _reserver(db: Session, item: Item, user: User, debut: date, fin: date, statut: str) -> Reservation:
    reservation = Reservation(item_id=item.id, borrower_id=user.id, date_debut=debut, date_fin=fin, statut=statut)
    db.add(reservation)
    db.flush()
    return reservation


def test_ac_01_1_mes_reservations_contient_details_et_tri_decroissant(
    client_bob: TestClient, db: Session, item_velo: Item, bob: User
) -> None:
    ancienne = _reserver(db, item_velo, bob, date(2027, 1, 1), date(2027, 1, 3), "terminee")
    a_venir = _reserver(db, item_velo, bob, date(2027, 6, 1), date(2027, 6, 3), "active")
    annulee = _reserver(db, item_velo, bob, date(2027, 3, 1), date(2027, 3, 3), "annulee")

    response = client_bob.get("/reservations/moi")

    assert response.status_code == 200
    corps = response.json()
    assert [r["id"] for r in corps] == [a_venir.id, annulee.id, ancienne.id]  # début décroissant
    assert [r["statut"] for r in corps] == ["active", "annulee", "terminee"]
    assert corps[0]["item"] == {"id": item_velo.id, "titre": "Vélo de ville"}
    assert corps[0]["date_debut"] == "2027-06-01" and corps[0]["date_fin"] == "2027-06-03"


def test_ac_01_2_mes_reservations_ne_retourne_que_celles_de_l_emprunteur(
    client_carol: TestClient, reservation_bob: Reservation
) -> None:
    # Bob a une réservation ; Carol n'en a aucune : elle ne voit pas celle de Bob.
    response = client_carol.get("/reservations/moi")

    assert response.status_code == 200
    assert response.json() == []


def test_ac_01_3_historique_sans_reservation_retourne_liste_vide(client_bob: TestClient) -> None:
    response = client_bob.get("/reservations/moi")

    assert response.status_code == 200
    assert response.json() == []


def test_ac_01_4_historique_anonyme_refuse(client: TestClient, reservation_bob: Reservation) -> None:
    response = client.get("/reservations/moi")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_ac_01_5_historique_expose_item_id_et_titre(
    client_bob: TestClient, reservation_bob: Reservation, item_velo: Item
) -> None:
    # Le frontend construit le lien vers la fiche à partir de item.id : il doit mener au bon objet.
    item = client_bob.get("/reservations/moi").json()[0]["item"]

    assert client_bob.get(f"/items/{item['id']}").json()["titre"] == item_velo.titre
