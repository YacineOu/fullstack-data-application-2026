from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.templating import templates

router = APIRouter()


@router.get("/items", response_class=HTMLResponse)
def list_items_page(request: Request, q: str = "", disponible: bool = False) -> HTMLResponse:
    # Feature recherche : un formulaire GET (lecture seule), le filtre est fait par l'API.
    recherche = q.strip()
    items = api_client.list_items(q=recherche or None, disponible=disponible)
    return templates.TemplateResponse(
        request,
        "items/list.html",
        {"items": items, "recherche": {"q": recherche, "disponible": disponible}},
    )


# Déclarée AVANT /items/{item_id} : sinon FastAPI lirait "new" comme un item_id (422).
@router.get("/items/new", response_class=HTMLResponse)
def new_item_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "items/form.html", {"saisie": {}, "erreurs": []})


@router.post("/items")
def create_item(
    request: Request,
    token: Token,
    titre: Annotated[str, Form()],
    tarif_jour: Annotated[str, Form()],
    description: Annotated[str, Form()] = "",
    disponible: Annotated[bool, Form()] = False,  # case non cochée : le champ n'est pas envoyé
) -> Response:
    data = {
        "titre": titre,
        "description": description or None,  # champ vide = pas de description
        "tarif_jour": tarif_jour,             # transmis tel quel : c'est le backend qui valide
        "disponible": disponible,
    }
    try:
        item = api_client.create_item(token, data)  # le propriétaire = l'utilisateur du jeton
    except ApiError as exc:
        if exc.status_code != 422:
            raise  # 503, 500... : le gestionnaire global s'en charge
        return templates.TemplateResponse(
            request,
            "items/form.html",
            {"saisie": data | {"description": description}, "erreurs": exc.messages()},
            status_code=422,
        )
    return RedirectResponse(f"/items/{item['id']}?creation=ok", status_code=303)


def render_detail(
    request: Request,
    item_id: int,
    token: str | None,
    *,
    erreurs: list[str] | None = None,
    saisie: dict | None = None,
    erreurs_avis: dict | None = None,
    status_code: int = 200,
) -> HTMLResponse:
    item = api_client.get_item(item_id)
    reputation = api_client.get_reputation(item_id)  # publique, même sans jeton
    # Les réservations ne sont visibles qu'aux utilisateurs connectés (l'API exige un jeton).
    reservations = api_client.list_reservations(token, item_id) if token else None
    # Qui est connecté : sert seulement à choisir quels boutons afficher. Le backend décide.
    moi = api_client.me(token) if token else None
    deja_notees = {avis["reservation_id"] for avis in reputation["avis"]}
    return templates.TemplateResponse(
        request,
        "items/detail.html",
        {
            "item": item,
            "reservations": reservations,
            "reputation": reputation,
            "moi": moi,
            "deja_notees": deja_notees,
            "erreurs": erreurs or [],
            "saisie": saisie or {},
            "erreurs_avis": erreurs_avis or {},
        },
        status_code=status_code,
    )


@router.get("/items/{item_id}", response_class=HTMLResponse)
def item_detail_page(request: Request, item_id: int, token: Token) -> HTMLResponse:
    return render_detail(request, item_id, token)
