"""Étape 1 : le hachage des mots de passe, sans base ni client HTTP."""
import hashlib
import secrets

from app.core.security import hash_password, verify_password


def test_deux_hachages_du_meme_mot_de_passe_sont_differents() -> None:
    assert hash_password("motdepasse-alice") != hash_password("motdepasse-alice")  # sel aléatoire


def test_le_bon_mot_de_passe_est_accepte_et_un_mauvais_refuse() -> None:
    condensat = hash_password("motdepasse-alice")

    assert verify_password("motdepasse-alice", condensat) is True
    assert verify_password("motdepasse-bob", condensat) is False


def test_le_condensat_est_auto_descriptif() -> None:
    algorithme, iterations, sel, condensat = hash_password("motdepasse-alice").split("$")

    assert algorithme == "pbkdf2_sha256"
    assert iterations == "600000"
    assert len(bytes.fromhex(sel)) == 16


def test_un_condensat_malforme_est_refuse_sans_erreur() -> None:
    # L'utilisateur de démonstration de la séance 4 a password_hash = 'x'.
    for malforme in ("x", "", "pbkdf2_sha256$abc$zz$zz", "md5$1$00$00"):
        assert verify_password("nimportequoi", malforme) is False


def test_un_condensat_produit_avec_un_autre_cout_reste_verifiable() -> None:
    sel = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", b"motdepasse-alice", sel, 1_000)
    ancien = f"pbkdf2_sha256$1000${sel.hex()}${dk.hex()}"

    assert verify_password("motdepasse-alice", ancien) is True
    assert verify_password("mauvais", ancien) is False
