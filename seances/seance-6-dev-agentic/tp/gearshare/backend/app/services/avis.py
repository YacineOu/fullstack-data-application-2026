from app.core.exceptions import AccesRefuse, ConflitMetier, RessourceIntrouvable
from app.models.avis import Avis
from app.repositories.avis import AvisRepository
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.schemas.avis import AvisCreate, ReputationRead


class AvisService:
    """Feature avis : toutes les règles de publication des avis vivent ici."""

    def __init__(
        self, avis: AvisRepository, reservations: ReservationRepository, items: ItemRepository
    ) -> None:
        self.avis = avis
        self.reservations = reservations
        self.items = items

    def publier(self, reservation_id: int, data: AvisCreate, *, current_user_id: int) -> Avis:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:  # 404 avant 403
            raise RessourceIntrouvable(f"Réservation {reservation_id} introuvable")
        if reservation.borrower_id != current_user_id:
            raise AccesRefuse("Seul l'emprunteur peut laisser un avis sur ce prêt")
        if reservation.statut != "terminee":
            raise ConflitMetier("Un avis ne peut être laissé que sur un prêt terminé")
        if self.avis.get_by_reservation(reservation_id) is not None:
            raise ConflitMetier("Un avis a déjà été laissé pour ce prêt")
        return self.avis.add(
            Avis(
                reservation_id=reservation_id,
                auteur_id=current_user_id,  # l'auteur vient du jeton
                note=data.note,
                commentaire=data.commentaire,
            )
        )

    def reputation(self, item_id: int) -> ReputationRead:
        if self.items.get(item_id) is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        moyenne, nombre = self.avis.stats_by_item(item_id)
        return ReputationRead(moyenne=moyenne, nombre=nombre, avis=self.avis.find_by_item(item_id))
