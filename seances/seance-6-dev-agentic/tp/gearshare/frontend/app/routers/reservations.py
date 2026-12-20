from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.routers.items import render_detail
from app.templating import templates

router = APIRouter()


@router.get("/mes-reservations", response_class=HTMLResponse)
def mes_reservations_page(request: Request, token: Token) -> HTMLResponse:
    # Sans cookie, l'appel part sans jeton : le backend répond 401 et le gestionnaire global
    # renvoie vers la page de connexion (suivant=/mes-reservations).
    reservations = api_client.mes_reservations(token)
    return templates.TemplateResponse(
        request, "reservations/list.html", {"reservations": reservations}
    )


@router.post("/items/{item_id}/reservations")
def reserver(
    request: Request,
    item_id: int,
    token: Token,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    try:
        # Sans cookie, l'appel part sans jeton : le backend répond 401 et le gestionnaire global
        # renvoie vers la page de connexion. Le frontend n'a pas à le deviner.
        api_client.create_reservation(token, item_id, date_debut, date_fin)
    except ApiError as exc:
        # 422 : dates invalides ; 409 (séance 4) : créneau déjà pris ou matériel indisponible.
        if exc.status_code not in (409, 422):
            raise  # 404, 503... : le gestionnaire global s'en charge
        return render_detail(
            request,
            item_id,
            token,
            erreurs=exc.messages(),
            saisie={"date_debut": date_debut, "date_fin": date_fin},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?reservation=ok", status_code=303)


@router.post("/reservations/{reservation_id}")
def changer_statut(
    reservation_id: int,
    token: Token,
    statut: Annotated[str, Form()],
    item_id: Annotated[int, Form()],
) -> Response:
    # Un formulaire HTML ne sait envoyer que GET ou POST : le frontend reçoit un POST et
    # appelle PATCH /reservations/{id} sur l'API. Le statut est transmis tel quel :
    # c'est le backend qui décide s'il est acceptable.
    try:
        api_client.change_reservation_status(token, reservation_id, statut)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return RedirectResponse(f"/items/{item_id}?annulation=deja", status_code=303)
    return RedirectResponse(f"/items/{item_id}?annulation=ok", status_code=303)


# --- Feature avis -------------------------------------------------------------


@router.post("/reservations/{reservation_id}/cloturer")
def cloturer(reservation_id: int, token: Token, item_id: Annotated[int, Form()]) -> Response:
    # Le frontend ne vérifie pas qui est le propriétaire : il transmet, le backend décide.
    try:
        api_client.cloturer_reservation(token, reservation_id)
    except ApiError as exc:
        if exc.status_code != 409:
            raise  # 401, 403, 404... : le gestionnaire global s'en charge
        return RedirectResponse(f"/items/{item_id}?cloture=deja", status_code=303)
    return RedirectResponse(f"/items/{item_id}?cloture=ok", status_code=303)


@router.post("/reservations/{reservation_id}/avis")
def publier_avis(
    request: Request,
    reservation_id: int,
    token: Token,
    item_id: Annotated[int, Form()],
    note: Annotated[str, Form()],
    commentaire: Annotated[str, Form()] = "",
) -> Response:
    try:
        api_client.publier_avis(token, reservation_id, note, commentaire or None)
    except ApiError as exc:
        # 409 : prêt non terminé ou avis déjà laissé ; 422 : note ou commentaire invalide.
        if exc.status_code == 409:
            return RedirectResponse(f"/items/{item_id}?avis=refuse", status_code=303)
        if exc.status_code != 422:
            raise
        return render_detail(
            request,
            item_id,
            token,
            erreurs_avis={reservation_id: exc.messages()},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?avis=ok", status_code=303)
