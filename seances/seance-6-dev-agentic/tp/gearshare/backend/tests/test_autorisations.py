"""Étapes 4 à 6 : la matrice d'autorisation. Chaque ligne, trois tests : anonyme, propriétaire,
autre utilisateur.

| Action                              | Qui a le droit                                     |
|-------------------------------------|----------------------------------------------------|
| GET /items, GET /items/{id}         | Tout le monde                                      |
| POST /items                         | Authentifié ; propriétaire = l'utilisateur du jeton |
| PATCH, DELETE /items/{id}           | Le propriétaire                                    |
| GET /auth/me                        | Authentifié                                        |
| POST /reservations                  | Authentifié, sauf le propriétaire de l'item (ajouté) |
| GET /reservations, /reservations/id | Authentifié                                        |
| PATCH /reservations/{id} (annuler)  | L'emprunteur ou le propriétaire de l'item          |
| POST /reservations/{id}/cloturer    | Le propriétaire de l'item, réservation active     |
| POST /reservations/{id}/avis        | L'emprunteur, réservation terminée, un seul avis |
| GET /items/{id}/reputation          | Tout le monde                                      |
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Avis, Item, Reservation, User

NOUVEL_ITEM = {"titre": "Perceuse", "tarif_jour": 5}
CRENEAU = {"date_debut": "2027-10-01", "date_fin": "2027-10-03"}


# --- GET /items et GET /items/{id} : publics --------------------------------------------------

def test_liste_items_anonyme(client: TestClient, item_velo: Item) -> None:
    assert client.get("/items").status_code == 200
    assert client.get(f"/items/{item_velo.id}").status_code == 200


def test_liste_items_proprietaire(client_alice: TestClient, item_velo: Item) -> None:
    assert client_alice.get(f"/items/{item_velo.id}").status_code == 200


def test_liste_items_autre_utilisateur(client_bob: TestClient, item_velo: Item) -> None:
    assert client_bob.get(f"/items/{item_velo.id}").status_code == 200


# --- POST /items ------------------------------------------------------------------------------

def test_creer_item_anonyme_401(client: TestClient) -> None:
    response = client.post("/items", json=NOUVEL_ITEM)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_creer_item_alice_lui_appartient(client_alice: TestClient, alice: User) -> None:
    response = client_alice.post("/items", json=NOUVEL_ITEM)

    assert response.status_code == 201
    assert response.json()["owner"]["id"] == alice.id


def test_creer_item_bob_lui_appartient(client_bob: TestClient, bob: User) -> None:
    response = client_bob.post("/items", json=NOUVEL_ITEM)

    assert response.status_code == 201
    assert response.json()["owner"]["id"] == bob.id


def test_owner_id_dans_le_corps_ne_permet_pas_d_agir_au_nom_de_bob(
    client_alice: TestClient, db: Session, bob: User
) -> None:
    # L'identité vient du jeton, jamais du corps. Nos schémas refusent les champs inconnus
    # (extra="forbid", depuis la séance 1) : le champ owner_id est rejeté (422) et aucun item
    # n'est créé au nom de Bob.
    response = client_alice.post("/items", json=NOUVEL_ITEM | {"owner_id": bob.id})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "owner_id"]
    assert db.query(Item).filter(Item.owner_id == bob.id).count() == 0


# --- PATCH /items/{id} -------------------------------------------------------------------------

def test_modifier_item_anonyme_401(client: TestClient, item_velo: Item) -> None:
    assert client.patch(f"/items/{item_velo.id}", json={"tarif_jour": 9}).status_code == 401


def test_modifier_item_proprietaire_200(client_alice: TestClient, item_velo: Item) -> None:
    response = client_alice.patch(f"/items/{item_velo.id}", json={"tarif_jour": 9})

    assert response.status_code == 200
    assert response.json()["tarif_jour"] == "9.00"


def test_modifier_item_autre_utilisateur_403(client_bob: TestClient, item_velo: Item) -> None:
    assert client_bob.patch(f"/items/{item_velo.id}", json={"tarif_jour": 1}).status_code == 403


# --- DELETE /items/{id} ------------------------------------------------------------------------

def test_supprimer_item_anonyme_401(client: TestClient, item_velo: Item) -> None:
    assert client.delete(f"/items/{item_velo.id}").status_code == 401


def test_supprimer_item_proprietaire_204(client_alice: TestClient, item_velo: Item) -> None:
    assert client_alice.delete(f"/items/{item_velo.id}").status_code == 204
    assert client_alice.get(f"/items/{item_velo.id}").status_code == 404


def test_supprimer_item_autre_utilisateur_403(client_bob: TestClient, item_velo: Item) -> None:
    assert client_bob.delete(f"/items/{item_velo.id}").status_code == 403
    assert client_bob.get(f"/items/{item_velo.id}").status_code == 200  # toujours là


# --- GET /auth/me ------------------------------------------------------------------------------

def test_me_anonyme_401(client: TestClient) -> None:
    assert client.get("/auth/me").status_code == 401


def test_me_alice(client_alice: TestClient, alice: User) -> None:
    assert client_alice.get("/auth/me").json()["id"] == alice.id


def test_me_bob(client_bob: TestClient, bob: User) -> None:
    assert client_bob.get("/auth/me").json()["id"] == bob.id


# --- POST /reservations ------------------------------------------------------------------------

def test_reserver_anonyme_401(client: TestClient, item_velo: Item) -> None:
    assert client.post("/reservations", json={"item_id": item_velo.id} | CRENEAU).status_code == 401


def test_reserver_son_propre_item_403(client_alice: TestClient, item_velo: Item) -> None:
    response = client_alice.post("/reservations", json={"item_id": item_velo.id} | CRENEAU)

    assert response.status_code == 403


def test_reserver_autre_utilisateur_201_emprunteur_du_jeton(
    client_bob: TestClient, item_velo: Item, bob: User
) -> None:
    response = client_bob.post("/reservations", json={"item_id": item_velo.id} | CRENEAU)

    assert response.status_code == 201
    assert response.json()["borrower_id"] == bob.id


def test_borrower_id_dans_le_corps_est_refuse(
    client_bob: TestClient, item_velo: Item, alice: User
) -> None:
    response = client_bob.post(
        "/reservations", json={"item_id": item_velo.id, "borrower_id": alice.id} | CRENEAU
    )

    assert response.status_code == 422


# --- GET /reservations et GET /reservations/{id} -------------------------------------------------

def test_lister_reservations_anonyme_401(client: TestClient, reservation_bob: Reservation) -> None:
    assert client.get("/reservations").status_code == 401
    assert client.get(f"/reservations/{reservation_bob.id}").status_code == 401


def test_lister_reservations_proprietaire_200(
    client_alice: TestClient, reservation_bob: Reservation
) -> None:
    assert client_alice.get("/reservations").status_code == 200
    assert client_alice.get(f"/reservations/{reservation_bob.id}").status_code == 200


def test_lister_reservations_emprunteur_200(
    client_bob: TestClient, reservation_bob: Reservation
) -> None:
    assert client_bob.get("/reservations").status_code == 200
    assert client_bob.get(f"/reservations/{reservation_bob.id}").status_code == 200


# --- PATCH /reservations/{id} : annuler ----------------------------------------------------------

ANNULER = {"statut": "annulee"}


def test_annuler_anonyme_401(client: TestClient, reservation_bob: Reservation) -> None:
    assert client.patch(f"/reservations/{reservation_bob.id}", json=ANNULER).status_code == 401


def test_annuler_par_l_emprunteur_200(client_bob: TestClient, reservation_bob: Reservation) -> None:
    response = client_bob.patch(f"/reservations/{reservation_bob.id}", json=ANNULER)

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_annuler_par_le_proprietaire_de_l_item_200(
    client_alice: TestClient, reservation_bob: Reservation
) -> None:
    assert client_alice.patch(f"/reservations/{reservation_bob.id}", json=ANNULER).status_code == 200


def test_annuler_par_un_autre_utilisateur_403(
    client_carol: TestClient, reservation_bob: Reservation
) -> None:
    response = client_carol.patch(f"/reservations/{reservation_bob.id}", json=ANNULER)

    assert response.status_code == 403
    assert response.json()["detail"] == "Vous ne pouvez pas annuler cette réservation"


# --- Feature avis, étape 1 : POST /reservations/{id}/cloturer ------------------------------------


def test_ac_01_1_cloturer_reservation_active(
    client_alice: TestClient, reservation_bob: Reservation
) -> None:
    response = client_alice.post(f"/reservations/{reservation_bob.id}/cloturer")

    assert response.status_code == 200
    assert response.json()["statut"] == "terminee"


def test_ac_01_2_cloturer_anonyme_refuse(
    client: TestClient, client_alice: TestClient, reservation_bob: Reservation
) -> None:
    assert client.post(f"/reservations/{reservation_bob.id}/cloturer").status_code == 401

    assert client_alice.get(f"/reservations/{reservation_bob.id}").json()["statut"] == "active"


def test_ac_01_3_cloturer_autre_utilisateur_refuse(
    client_bob: TestClient, client_carol: TestClient, reservation_bob: Reservation
) -> None:
    # Ni l'emprunteur (Bob) ni un tiers (Carol) : seul le propriétaire du matériel clôture.
    for autre in (client_bob, client_carol):
        assert autre.post(f"/reservations/{reservation_bob.id}/cloturer").status_code == 403

    assert client_bob.get(f"/reservations/{reservation_bob.id}").json()["statut"] == "active"


def test_ac_01_4_cloturer_reservation_introuvable(client_alice: TestClient) -> None:
    assert client_alice.post("/reservations/999999/cloturer").status_code == 404


@pytest.mark.parametrize("statut", ["terminee", "annulee"])
def test_ac_01_5_cloturer_reservation_non_active_refuse(
    client_alice: TestClient, reservation_bob: Reservation, db: Session, statut: str
) -> None:
    reservation_bob.statut = statut
    db.flush()

    assert client_alice.post(f"/reservations/{reservation_bob.id}/cloturer").status_code == 409
    assert client_alice.get(f"/reservations/{reservation_bob.id}").json()["statut"] == statut


# --- Feature avis, étape 3 : POST /reservations/{id}/avis ---------------------------------------

AVIS = {"note": 4, "commentaire": "Vélo en parfait état"}


@pytest.fixture
def reservation_terminee(db: Session, reservation_bob: Reservation) -> Reservation:
    """Le prêt du vélo d'Alice à Bob, clôturé par Alice."""
    reservation_bob.statut = "terminee"
    db.flush()
    return reservation_bob


def _nb_avis(db: Session) -> int:
    return db.query(Avis).count()


def test_ac_02_1_publier_avis_reservation_terminee(
    client_bob: TestClient, reservation_terminee: Reservation, db: Session
) -> None:
    response = client_bob.post(f"/reservations/{reservation_terminee.id}/avis", json=AVIS)

    assert response.status_code == 201
    corps = response.json()
    assert corps["note"] == 4
    assert corps["commentaire"] == "Vélo en parfait état"
    assert corps["auteur"]["display_name"] == "Bob"  # l'auteur vient du jeton
    assert _nb_avis(db) == 1


def test_ac_02_2_publier_avis_anonyme_refuse(
    client: TestClient, reservation_terminee: Reservation, db: Session
) -> None:
    assert client.post(f"/reservations/{reservation_terminee.id}/avis", json=AVIS).status_code == 401
    assert _nb_avis(db) == 0


def test_ac_02_3_publier_avis_autre_utilisateur_refuse(
    client_alice: TestClient, client_carol: TestClient, reservation_terminee: Reservation, db: Session
) -> None:
    # Ni le prêteur (Alice) ni un tiers (Carol) : seul l'emprunteur laisse un avis.
    for autre in (client_alice, client_carol):
        assert autre.post(f"/reservations/{reservation_terminee.id}/avis", json=AVIS).status_code == 403
    assert _nb_avis(db) == 0


@pytest.mark.parametrize("statut", ["active", "annulee"])
def test_ac_02_4_publier_avis_reservation_active_ou_annulee_refuse(
    client_bob: TestClient, reservation_bob: Reservation, db: Session, statut: str
) -> None:
    reservation_bob.statut = statut
    db.flush()

    assert client_bob.post(f"/reservations/{reservation_bob.id}/avis", json=AVIS).status_code == 409
    assert _nb_avis(db) == 0


def test_ac_02_5_publier_deuxieme_avis_refuse(
    client_bob: TestClient, reservation_terminee: Reservation, db: Session
) -> None:
    client_bob.post(f"/reservations/{reservation_terminee.id}/avis", json=AVIS)

    response = client_bob.post(
        f"/reservations/{reservation_terminee.id}/avis", json={"note": 1, "commentaire": "Finalement non"}
    )

    assert response.status_code == 409
    assert _nb_avis(db) == 1
    assert db.query(Avis).one().note == 4  # l'avis initial est inchangé


@pytest.mark.parametrize(
    "corps",
    [{"note": 0}, {"note": 6}, {"note": 3.5}, {"note": 4, "commentaire": "x" * 1001}, {}],
    ids=["note-0", "note-6", "note-decimale", "commentaire-trop-long", "sans-note"],
)
def test_ac_02_6_note_invalide_ou_commentaire_trop_long_refuse(
    client_bob: TestClient, reservation_terminee: Reservation, db: Session, corps: dict
) -> None:
    assert client_bob.post(f"/reservations/{reservation_terminee.id}/avis", json=corps).status_code == 422
    assert _nb_avis(db) == 0


def test_ac_02_7_publier_avis_reservation_introuvable(client_bob: TestClient) -> None:
    assert client_bob.post("/reservations/999999/avis", json=AVIS).status_code == 404


# --- Feature avis, étape 4 : GET /items/{id}/reputation (publique) ------------------------------


def test_ac_03_1_consulter_reputation_avec_avis(
    client: TestClient, db: Session, item_velo: Item, reservation_terminee: Reservation, carol: User
) -> None:
    autre_pret = Reservation(
        item_id=item_velo.id, borrower_id=carol.id,
        date_debut=date(2027, 10, 1), date_fin=date(2027, 10, 3), statut="terminee",
    )
    db.add(autre_pret)
    db.flush()
    db.add_all([
        Avis(reservation_id=reservation_terminee.id, auteur_id=reservation_terminee.borrower_id,
             note=4, commentaire="Vélo en parfait état"),
        Avis(reservation_id=autre_pret.id, auteur_id=carol.id, note=5),
    ])
    db.flush()

    response = client.get(f"/items/{item_velo.id}/reputation")  # sans jeton : publique

    assert response.status_code == 200
    corps = response.json()
    assert corps["moyenne"] == 4.5
    assert corps["nombre"] == 2
    assert {(a["note"], a["auteur"]["display_name"]) for a in corps["avis"]} == {(4, "Bob"), (5, "Carol")}
    assert all("created_at" in a and "commentaire" in a for a in corps["avis"])
    assert all("email" not in a["auteur"] for a in corps["avis"])


def test_ac_03_2_consulter_reputation_sans_avis(client: TestClient, item_velo: Item) -> None:
    response = client.get(f"/items/{item_velo.id}/reputation")

    assert response.status_code == 200
    assert response.json() == {"moyenne": None, "nombre": 0, "avis": []}


def test_ac_03_3_consulter_reputation_annonce_introuvable(client: TestClient) -> None:
    assert client.get("/items/999999/reputation").status_code == 404
