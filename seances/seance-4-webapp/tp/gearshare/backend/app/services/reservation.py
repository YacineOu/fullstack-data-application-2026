from app.core.exceptions import ConflitMetier, RessourceIntrouvable
from app.models.reservation import Reservation
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.user import UserRepository
from app.schemas.reservation import ReservationCreate


class ReservationService:
    """Toutes les règles métier des réservations vivent ici, et nulle part ailleurs."""

    def __init__(
        self, reservations: ReservationRepository, items: ItemRepository, users: UserRepository
    ) -> None:
        self.reservations = reservations
        self.items = items
        self.users = users

    def lister(self, *, item_id: int | None, skip: int, limit: int) -> list[Reservation]:
        return self.reservations.find_all(item_id=item_id, skip=skip, limit=limit)

    def obtenir(self, reservation_id: int) -> Reservation:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise RessourceIntrouvable(f"Réservation {reservation_id} introuvable")
        return reservation

    def creer(self, data: ReservationCreate) -> Reservation:
        item = self.items.get(data.item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {data.item_id} introuvable")
        if self.users.get(data.borrower_id) is None:
            raise RessourceIntrouvable(f"Utilisateur {data.borrower_id} introuvable")
        if not item.disponible:
            raise ConflitMetier("Ce matériel n'est pas disponible")
        if self.reservations.find_chevauchements(data.item_id, data.date_debut, data.date_fin):
            raise ConflitMetier("Ce créneau est déjà réservé")
        return self.reservations.add(
            Reservation(
                item_id=data.item_id,
                borrower_id=data.borrower_id,
                date_debut=data.date_debut,
                date_fin=data.date_fin,
                statut="active",
            )
        )

    def annuler(self, reservation_id: int) -> Reservation:
        reservation = self.obtenir(reservation_id)
        if reservation.statut != "active":
            raise ConflitMetier(f"La réservation {reservation_id} n'est pas active ({reservation.statut})")
        reservation.statut = "annulee"
        self.reservations.save(reservation)
        return reservation
