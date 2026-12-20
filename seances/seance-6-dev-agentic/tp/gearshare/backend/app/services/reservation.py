from app.core.exceptions import AccesRefuse, ConflitMetier, RessourceIntrouvable
from app.models.reservation import Reservation
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.schemas.reservation import ReservationCreate


class ReservationService:
    """Toutes les règles métier des réservations vivent ici, et nulle part ailleurs."""

    def __init__(self, reservations: ReservationRepository, items: ItemRepository) -> None:
        self.reservations = reservations
        self.items = items

    def lister(self, *, item_id: int | None, skip: int, limit: int) -> list[Reservation]:
        return self.reservations.find_all(item_id=item_id, skip=skip, limit=limit)

    def historique(self, *, borrower_id: int) -> list[Reservation]:
        """Feature historique : uniquement les réservations de l'utilisateur du jeton."""
        return self.reservations.find_by_borrower(borrower_id)

    def obtenir(self, reservation_id: int) -> Reservation:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise RessourceIntrouvable(f"Réservation {reservation_id} introuvable")
        return reservation

    def creer(self, data: ReservationCreate, *, borrower_id: int) -> Reservation:
        # Séance 5 : l'emprunteur vient du jeton (borrower_id fourni par la route).
        item = self.items.get(data.item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {data.item_id} introuvable")
        if item.owner_id == borrower_id:
            # Règle du cours (séance 5, §7) : réserver est permis à tout utilisateur authentifié,
            # sauf au propriétaire du matériel.
            raise AccesRefuse("Vous ne pouvez pas réserver votre propre matériel")
        if not item.disponible:
            raise ConflitMetier("Ce matériel n'est pas disponible")
        if self.reservations.find_chevauchements(data.item_id, data.date_debut, data.date_fin):
            raise ConflitMetier("Ce créneau est déjà réservé")
        return self.reservations.add(
            Reservation(
                item_id=data.item_id,
                borrower_id=borrower_id,
                date_debut=data.date_debut,
                date_fin=data.date_fin,
                statut="active",
            )
        )

    def annuler(self, reservation_id: int, *, current_user_id: int) -> Reservation:
        reservation = self.obtenir(reservation_id)  # 404 avant 403
        # Annuler est permis à l'emprunteur et au propriétaire du matériel.
        if current_user_id not in (reservation.borrower_id, reservation.item.owner_id):
            raise AccesRefuse("Vous ne pouvez pas annuler cette réservation")
        if reservation.statut != "active":
            raise ConflitMetier(f"La réservation {reservation_id} n'est pas active ({reservation.statut})")
        reservation.statut = "annulee"
        self.reservations.save(reservation)
        return reservation

    def cloturer(self, reservation_id: int, *, current_user_id: int) -> Reservation:
        """Feature avis, étape 1 : le prêteur déclare le prêt terminé."""
        reservation = self.obtenir(reservation_id)  # 404 avant 403
        if reservation.item.owner_id != current_user_id:
            raise AccesRefuse("Seul le propriétaire du matériel peut clôturer ce prêt")
        if reservation.statut != "active":
            raise ConflitMetier(f"La réservation {reservation_id} n'est pas active ({reservation.statut})")
        reservation.statut = "terminee"
        self.reservations.save(reservation)
        return reservation
