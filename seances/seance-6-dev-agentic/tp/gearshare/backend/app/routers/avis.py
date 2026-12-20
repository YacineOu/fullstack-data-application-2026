from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.api.deps import CurrentUser, get_avis_service
from app.models.avis import Avis
from app.schemas.avis import AvisCreate, AvisRead, ReputationRead
from app.services.avis import AvisService

router = APIRouter(tags=["avis"])

AvisServiceDep = Annotated[AvisService, Depends(get_avis_service)]


@router.post("/reservations/{reservation_id}/avis", response_model=AvisRead, status_code=201)
def publier_avis(
    reservation_id: Annotated[int, Path(ge=1)],
    payload: AvisCreate,
    current_user: CurrentUser,
    service: AvisServiceDep,
) -> Avis:
    return service.publier(reservation_id, payload, current_user_id=current_user.id)


@router.get("/items/{item_id}/reputation", response_model=ReputationRead)
def reputation_item(item_id: Annotated[int, Path(ge=1)], service: AvisServiceDep) -> ReputationRead:
    # Publique : pas de CurrentUser, un visiteur non connecté voit la réputation.
    return service.reputation(item_id)
