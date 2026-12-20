from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.routers.items import DEMO_USER_ID, render_detail

router = APIRouter()


@router.post("/items/{item_id}/reservations")
def reserver(
    request: Request,
    item_id: int,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    try:
        # TODO séance 5 : l'emprunteur sera l'utilisateur connecté.
        api_client.create_reservation(item_id, DEMO_USER_ID, date_debut, date_fin)
    except ApiError as exc:
        # 422 : dates invalides ; 409 (séance 4) : créneau déjà pris ou matériel indisponible.
        if exc.status_code not in (409, 422):
            raise  # 404, 503... : le gestionnaire global s'en charge
        return render_detail(
            request,
            item_id,
            erreurs=exc.messages(),
            saisie={"date_debut": date_debut, "date_fin": date_fin},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?reservation=ok", status_code=303)


@router.post("/reservations/{reservation_id}")
def changer_statut(
    reservation_id: int,
    statut: Annotated[str, Form()],
    item_id: Annotated[int, Form()],
) -> Response:
    # Un formulaire HTML ne sait envoyer que GET ou POST : le frontend reçoit un POST et
    # appelle PATCH /reservations/{id} sur l'API. Le statut est transmis tel quel :
    # c'est le backend qui décide s'il est acceptable.
    try:
        api_client.change_reservation_status(reservation_id, statut)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return RedirectResponse(f"/items/{item_id}?annulation=deja", status_code=303)
    return RedirectResponse(f"/items/{item_id}?annulation=ok", status_code=303)
