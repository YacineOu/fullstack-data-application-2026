import logging

from fastapi import APIRouter, HTTPException, Path, Query

from app.schemas.reservation import ReservationCreate, ReservationRead, ReservationUpdate


router = APIRouter(prefix="/reservations", tags=["reservations"])

logger = logging.getLogger(__name__)

RESERVATIONS: dict[int, dict] = {}


def _next_id() -> int:
    # L'identifiant se déduit du stockage : plus de compteur global à remettre à zéro.
    return max(RESERVATIONS, default=0) + 1


def envoyer_notification_annulation(reservation_id: int) -> None:
    """Effet de bord : prévenir que la réservation est annulée.

    Simulé par un log en attendant un vrai service (e-mail...). C'est la dépendance
    externe que les tests remplacent par un Mock.
    """
    logger.info("Réservation %s annulée : notification envoyée", reservation_id)


@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(payload: ReservationCreate):
    reservation_id = _next_id()
    reservation = {
        "id": reservation_id,
        **payload.model_dump(),
        "statut": "active",
    }
    RESERVATIONS[reservation_id] = reservation

    return reservation


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    item_id: int | None = Query(default=None, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
):
    reservations = list(RESERVATIONS.values())

    if item_id is not None:
        reservations = [
            reservation for reservation in reservations
            if reservation["item_id"] == item_id
        ]

    return reservations[:limit]


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(reservation_id: int = Path(ge=1)):
    reservation = RESERVATIONS.get(reservation_id)

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail=f"Réservation {reservation_id} introuvable",
        )

    return reservation


def _annuler(reservation_id: int) -> dict:
    reservation = RESERVATIONS.get(reservation_id)

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail=f"Réservation {reservation_id} introuvable",
        )

    if reservation["statut"] == "annulee":
        raise HTTPException(
            status_code=409,
            detail=f"La réservation {reservation_id} est déjà annulée",
        )

    reservation["statut"] = "annulee"

    # Décision : l'annulation est acquise même si la notification échoue.
    try:
        envoyer_notification_annulation(reservation_id=reservation_id)
    except Exception:
        logger.warning("Notification d'annulation non envoyée (réservation %s)", reservation_id)

    return reservation


@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(payload: ReservationUpdate, reservation_id: int = Path(ge=1)):
    # Séance 4 : forme REST de l'annulation, utilisée par le frontend
    # (PATCH /reservations/{id} avec {"statut": "annulee"}).
    return _annuler(reservation_id)


@router.post(
    "/{reservation_id}/annuler",
    response_model=ReservationRead,
)
def cancel_reservation(reservation_id: int = Path(ge=1)):
    # Route de la séance 1, conservée pour ne pas casser les clients existants
    # (et les tests de la séance 2, qui doivent passer sans modification).
    return _annuler(reservation_id)
