from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.avis import Avis
from app.models.reservation import Reservation


class AvisRepository:
    """Sait chercher et écrire des avis. Aucune règle métier, aucun commit()."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_reservation(self, reservation_id: int) -> Avis | None:
        return self.db.scalar(select(Avis).where(Avis.reservation_id == reservation_id))

    def find_by_item(self, item_id: int) -> list[Avis]:
        stmt = (
            select(Avis)
            .join(Reservation, Avis.reservation_id == Reservation.id)
            .where(Reservation.item_id == item_id)
            .options(selectinload(Avis.auteur))  # pas de N+1 sur le nom de l'auteur
            .order_by(Avis.created_at.desc(), Avis.id.desc())
        )
        return list(self.db.scalars(stmt))

    def stats_by_item(self, item_id: int) -> tuple[float | None, int]:
        """Moyenne et nombre d'avis d'une annonce, calculés par la base."""
        stmt = (
            select(func.avg(Avis.note), func.count(Avis.id))
            .join(Reservation, Avis.reservation_id == Reservation.id)
            .where(Reservation.item_id == item_id)
        )
        moyenne, nombre = self.db.execute(stmt).one()
        return (round(float(moyenne), 2) if moyenne is not None else None), nombre

    def add(self, avis: Avis) -> Avis:
        self.db.add(avis)
        self.db.flush()
        self.db.refresh(avis)
        return avis
