"""Étapes 2 à 4 : inscription, connexion, /auth/me et le 401 unique."""
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token
from app.models import User

ALICE = {"email": "alice@esiee.fr", "password": "motdepasse-alice", "display_name": "Alice"}


# --- POST /auth/register -------------------------------------------------------------------

def test_inscription_valide_renvoie_201_sans_mot_de_passe(client: TestClient, db: Session) -> None:
    response = client.post("/auth/register", json=ALICE)

    assert response.status_code == 201
    corps = response.json()
    assert corps["email"] == "alice@esiee.fr"
    assert "password" not in corps and "password_hash" not in corps
    stocke = db.get(User, corps["id"]).password_hash
    assert stocke.startswith("pbkdf2_sha256$600000$") and "motdepasse-alice" not in stocke


def test_inscription_avec_un_email_deja_pris_renvoie_409(client: TestClient) -> None:
    client.post("/auth/register", json=ALICE)

    response = client.post("/auth/register", json=ALICE)

    assert response.status_code == 409


@pytest.mark.parametrize(
    "modification",
    [{"email": "pas-un-email"}, {"password": "abcd"}, {"password": "x" * 200}],
    ids=["email-invalide", "mot-de-passe-4-car", "mot-de-passe-200-car"],
)
def test_inscription_invalide_renvoie_422(client: TestClient, modification: dict) -> None:
    response = client.post("/auth/register", json=ALICE | modification)

    assert response.status_code == 422


# --- POST /auth/login ----------------------------------------------------------------------

def test_connexion_valide_renvoie_un_jeton(client: TestClient) -> None:
    client.post("/auth/register", json=ALICE)

    response = client.post("/auth/login", data={"username": ALICE["email"], "password": ALICE["password"]})

    assert response.status_code == 200
    corps = response.json()
    assert corps["token_type"] == "bearer"
    assert corps["expires_in"] == settings.jwt_expire_minutes * 60
    payload = jwt.decode(corps["access_token"], settings.jwt_secret, algorithms=["HS256"])
    assert set(payload) == {"sub", "iat", "exp"}  # rien d'autre dans le payload


@pytest.mark.parametrize(
    ("email", "password"),
    [("alice@esiee.fr", "mauvais-mot-de-passe"), ("inconnu@esiee.fr", "motdepasse-alice")],
    ids=["mauvais-mot-de-passe", "email-inexistant"],
)
def test_echec_de_connexion_meme_401_meme_corps(client: TestClient, email: str, password: str) -> None:
    client.post("/auth/register", json=ALICE)

    response = client.post("/auth/login", data={"username": email, "password": password})

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == {"detail": "Email ou mot de passe incorrect"}


def test_le_compte_de_demonstration_au_condensat_x_ne_fait_pas_d_erreur_500(
    client: TestClient, alice: User
) -> None:
    response = client.post("/auth/login", data={"username": "alice@esiee.fr", "password": "x"})

    assert response.status_code == 401


# --- GET /auth/me et le 401 unique ----------------------------------------------------------

def test_me_renvoie_l_utilisateur_connecte(client_alice: TestClient, alice: User) -> None:
    response = client_alice.get("/auth/me")

    assert response.status_code == 200
    assert response.json() == {"id": alice.id, "email": "alice@esiee.fr", "display_name": "Alice"}


def _jeton_expire(user_id: int) -> str:
    passe = datetime.now(timezone.utc) - timedelta(hours=2)
    payload = {"sub": str(user_id), "iat": passe, "exp": passe + timedelta(minutes=1)}
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def _jeton_autre_secret(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=5)}
    return jwt.encode(payload, "secret", algorithm="HS256")


@pytest.mark.parametrize(
    "fabriquer_entete",
    [
        lambda user: {},                                                   # pas de jeton
        lambda user: {"Authorization": "Bearer nimportequoi"},            # jeton malformé
        lambda user: {"Authorization": f"Bearer {_jeton_expire(user.id)}"},  # jeton expiré
        lambda user: {"Authorization": f"Bearer {_jeton_autre_secret(user.id)}"},  # mauvaise signature
        lambda user: {"Authorization": f"Bearer {create_access_token(999_999)}"},  # utilisateur disparu
    ],
    ids=["sans-jeton", "malforme", "expire", "autre-secret", "utilisateur-inexistant"],
)
def test_me_renvoie_le_meme_401_quelle_que_soit_la_cause(
    client: TestClient, alice: User, fabriquer_entete
) -> None:
    response = client.get("/auth/me", headers=fabriquer_entete(alice))

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == {"detail": "Identifiants invalides"}
