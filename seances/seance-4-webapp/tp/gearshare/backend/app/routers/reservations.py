from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.api.deps import get_reservation_service
from app.models.reservation import Reservation
from app.schemas.reservation import ReservationCreate, ReservationRead, ReservationUpdate
from app.services.reservation import ReservationService

router = APIRouter(prefix="/reservations", tags=["reservations"])

ReservationServiceDep = Annotated[ReservationService, Depends(get_reservation_service)]
ReservationId = Annotated[int, Path(ge=1)]


@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(payload: ReservationCreate, service: ReservationServiceDep) -> Reservation:
    return service.creer(payload)


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    service: ReservationServiceDep,
    item_id: int | None = Query(default=None, ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[Reservation]:
    return service.lister(item_id=item_id, skip=skip, limit=limit)


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(reservation_id: ReservationId, service: ReservationServiceDep) -> Reservation:
    return service.obtenir(reservation_id)


@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(
    reservation_id: ReservationId, payload: ReservationUpdate, service: ReservationServiceDep
) -> Reservation:
    # Seule transition possible : statut -> "annulee" (le schéma refuse toute autre valeur).
    return service.annuler(reservation_id)
