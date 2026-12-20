"""La règle de propriété vit dans le service : on la teste aussi là, sans HTTP."""
import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import AccesRefuse
from app.models import Item, Reservation, User
from app.repositories.avis import AvisRepository
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.schemas.avis import AvisCreate
from app.services.avis import AvisService
from app.services.item import ItemService
from app.services.reservation import ReservationService


@pytest.fixture
def item_service(db: Session) -> ItemService:
    return ItemService(ItemRepository(db))


@pytest.fixture
def reservation_service(db: Session) -> ReservationService:
    return ReservationService(ReservationRepository(db), ItemRepository(db))


def test_supprimer_l_item_d_un_autre_leve_acces_refuse(
    item_service: ItemService, item_velo: Item, bob: User, db: Session
) -> None:
    with pytest.raises(AccesRefuse):
        item_service.supprimer(item_velo.id, current_user_id=bob.id)

    assert db.get(Item, item_velo.id) is not None


def test_le_proprietaire_peut_supprimer_son_item(
    item_service: ItemService, item_velo: Item, alice: User, db: Session
) -> None:
    item_service.supprimer(item_velo.id, current_user_id=alice.id)

    assert db.get(Item, item_velo.id) is None


def test_annuler_la_reservation_d_un_autre_leve_acces_refuse(
    reservation_service: ReservationService, reservation_bob: Reservation, carol: User
) -> None:
    with pytest.raises(AccesRefuse):
        reservation_service.annuler(reservation_bob.id, current_user_id=carol.id)


def test_cloturer_la_reservation_d_un_autre_leve_acces_refuse(
    reservation_service: ReservationService, reservation_bob: Reservation, bob: User
) -> None:
    # Feature avis, étape 1 : même l'emprunteur ne peut pas clôturer, seul le propriétaire.
    with pytest.raises(AccesRefuse):
        reservation_service.cloturer(reservation_bob.id, current_user_id=bob.id)

    assert reservation_bob.statut == "active"


def test_publier_un_avis_sur_le_pret_d_un_autre_leve_acces_refuse(
    db: Session, reservation_bob: Reservation, alice: User
) -> None:
    # Feature avis, étape 3 : même le prêteur ne peut pas noter son propre prêt.
    reservation_bob.statut = "terminee"
    db.flush()
    service = AvisService(AvisRepository(db), ReservationRepository(db), ItemRepository(db))

    with pytest.raises(AccesRefuse):
        service.publier(reservation_bob.id, AvisCreate(note=5), current_user_id=alice.id)
