"""Feature avis, étape 2 : les invariants des avis sont garantis par la base elle-même."""
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Avis, Reservation, User


def test_avis_contrainte_unique_en_base(db: Session, reservation_bob: Reservation, bob: User) -> None:
    db.add(Avis(reservation_id=reservation_bob.id, auteur_id=bob.id, note=4))
    db.flush()

    # Un SAVEPOINT : l'erreur attendue n'annule que lui, pas la transaction du test.
    with pytest.raises(IntegrityError, match="avis_reservation_unique"), db.begin_nested():
        db.add(Avis(reservation_id=reservation_bob.id, auteur_id=bob.id, note=5))
        db.flush()


@pytest.mark.parametrize("note", [0, 6])
def test_avis_contrainte_note_en_base(
    db: Session, reservation_bob: Reservation, bob: User, note: int
) -> None:
    with pytest.raises(IntegrityError, match="avis_note_bornee"), db.begin_nested():
        db.add(Avis(reservation_id=reservation_bob.id, auteur_id=bob.id, note=note))
        db.flush()
