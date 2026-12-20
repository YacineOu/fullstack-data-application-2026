from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, SmallInteger, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.reservation import Reservation
    from app.models.user import User


class Avis(Base):
    """Feature avis : l'avis laissé par l'emprunteur sur un prêt terminé."""

    __tablename__ = "avis"
    __table_args__ = (
        UniqueConstraint("reservation_id", name="avis_reservation_unique"),  # un avis par réservation
        CheckConstraint("note BETWEEN 1 AND 5", name="avis_note_bornee"),
        CheckConstraint(
            "commentaire IS NULL OR char_length(commentaire) <= 1000", name="avis_commentaire_longueur"
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    # CASCADE : un avis est supprimé avec sa réservation (décision de la fiche).
    reservation_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("reservations.id", ondelete="CASCADE", name="avis_reservation_fk"),
        nullable=False,
    )
    # RESTRICT : supprimer un compte ne doit pas effacer l'historique (décision de la séance 3).
    auteur_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="RESTRICT", name="avis_auteur_fk"),
        nullable=False, index=True,
    )
    note: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    commentaire: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    reservation: Mapped["Reservation"] = relationship(back_populates="avis")
    auteur: Mapped["User"] = relationship(back_populates="avis")
