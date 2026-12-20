from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.reservation import Reservation


class ReservationRepository:
    """Sait chercher et écrire des réservations. Aucune règle métier, aucun commit()."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, reservation_id: int) -> Reservation | None:
        return self.db.get(Reservation, reservation_id)

    def find_all(self, *, item_id: int | None = None, skip: int = 0, limit: int = 20) -> list[Reservation]:
        stmt = select(Reservation).order_by(Reservation.id)
        if item_id is not None:
            stmt = stmt.where(Reservation.item_id == item_id)
        return list(self.db.scalars(stmt.offset(skip).limit(limit)))

    def find_by_borrower(self, borrower_id: int) -> list[Reservation]:
        """Toutes les réservations d'un emprunteur, de la plus récente à la plus ancienne."""
        stmt = (
            select(Reservation)
            .where(Reservation.borrower_id == borrower_id)
            .options(selectinload(Reservation.item))  # le titre du matériel, sans N+1
            .order_by(Reservation.date_debut.desc(), Reservation.id.desc())
        )
        return list(self.db.scalars(stmt))

    def find_chevauchements(self, item_id: int, debut: date, fin: date) -> list[Reservation]:
        # Deux créneaux [d1, f1) et [d2, f2) ne se chevauchent PAS si l'un finit avant que
        # l'autre commence : f1 <= d2 ou f2 <= d1. Le conflit est la négation :
        # d1 < f2 ET f1 > d2. Couvre le chevauchement au début, à la fin et l'englobant.
        # Inégalités strictes : deux réservations jointives (fin = début) ne sont PAS en conflit.
        stmt = select(Reservation).where(
            Reservation.item_id == item_id,
            Reservation.statut == "active",
            Reservation.date_debut < fin,
            Reservation.date_fin > debut,
        )
        return list(self.db.scalars(stmt))

    def add(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.flush()
        self.db.refresh(reservation)
        return reservation

    def save(self, obj) -> None:
        """Envoie les modifications en attente et relit l'objet (valeurs normalisées par la base,
        ex. Numeric(8, 2)). Pas de commit : c'est get_db qui valide."""
        self.db.flush()
        self.db.refresh(obj)
