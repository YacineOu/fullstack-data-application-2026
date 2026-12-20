from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.api.deps import CurrentUser, get_current_user, get_reservation_service
from app.models.reservation import Reservation
from app.schemas.reservation import (
    ReservationCreate,
    ReservationHistoriqueRead,
    ReservationRead,
    ReservationUpdate,
)
from app.services.reservation import ReservationService

# Toutes les routes /reservations exigent un utilisateur authentifié.
router = APIRouter(
    prefix="/reservations", tags=["reservations"], dependencies=[Depends(get_current_user)]
)

ReservationServiceDep = Annotated[ReservationService, Depends(get_reservation_service)]
ReservationId = Annotated[int, Path(ge=1)]


@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(
    payload: ReservationCreate, current_user: CurrentUser, service: ReservationServiceDep
) -> Reservation:
    return service.creer(payload, borrower_id=current_user.id)  # l'emprunteur vient du jeton


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    service: ReservationServiceDep,
    item_id: int | None = Query(default=None, ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[Reservation]:
    return service.lister(item_id=item_id, skip=skip, limit=limit)


# Déclarée AVANT /{reservation_id} : sinon "moi" serait lu comme un identifiant (422).
@router.get("/moi", response_model=list[ReservationHistoriqueRead])
def mes_reservations(current_user: CurrentUser, service: ReservationServiceDep) -> list[Reservation]:
    # Feature historique : l'emprunteur vient du jeton, jamais d'un paramètre de la requête.
    return service.historique(borrower_id=current_user.id)


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(reservation_id: ReservationId, service: ReservationServiceDep) -> Reservation:
    return service.obtenir(reservation_id)


@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(
    reservation_id: ReservationId,
    payload: ReservationUpdate,
    current_user: CurrentUser,
    service: ReservationServiceDep,
) -> Reservation:
    # Seule transition possible : statut -> "annulee" (le schéma refuse toute autre valeur).
    return service.annuler(reservation_id, current_user_id=current_user.id)


@router.post("/{reservation_id}/cloturer", response_model=ReservationRead)
def cloturer_reservation(
    reservation_id: ReservationId, current_user: CurrentUser, service: ReservationServiceDep
) -> Reservation:
    # Feature avis : seul le propriétaire du matériel clôture, et seulement un prêt actif.
    return service.cloturer(reservation_id, current_user_id=current_user.id)
