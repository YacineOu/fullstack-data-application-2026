
from fastapi import APIRouter, HTTPException, Path, Query, Response

from app.schemas.item import ItemCreate, ItemRead, ItemUpdate


# Router pour toutes les routes concernant les items
router = APIRouter(prefix="/items", tags=["items"])


# Fausse base de données en mémoire
FAKE_DB: dict[int, dict] = {}


def _next_id() -> int:
    # L'identifiant se déduit du stockage : plus de compteur global à remettre à zéro.
    return max(FAKE_DB, default=0) + 1


# GET /items : liste avec filtres et pagination
@router.get("", response_model=list[ItemRead])
def list_items(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    q: str | None = None,
    disponible: bool | None = None,
):
    items = list(FAKE_DB.values())

    if q is not None:
        items = [
            item for item in items
            if q.lower() in item["titre"].lower()
        ]

    if disponible is not None:
        items = [
            item for item in items
            if item["disponible"] == disponible
        ]

    return items[skip:skip + limit]


# GET /items/{item_id} : récupérer un item
@router.get("/{item_id}", response_model=ItemRead)
def get_item(item_id: int = Path(ge=1)):
    item = FAKE_DB.get(item_id)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} introuvable"
        )

    return item


# POST /items : créer un item
@router.post("", response_model=ItemRead, status_code=201)
def create_item(payload: ItemCreate):
    item_id = _next_id()
    item = {"id": item_id, **payload.model_dump()}
    FAKE_DB[item_id] = item

    return item


# PUT /items/{item_id} : remplacer un item
@router.put("/{item_id}", response_model=ItemRead)
def replace_item(item_id: int = Path(ge=1), *, payload: ItemCreate):
    if item_id not in FAKE_DB:
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} introuvable"
        )

    item = {"id": item_id, **payload.model_dump()}
    FAKE_DB[item_id] = item

    return item


# PATCH /items/{item_id} : modifier certains champs
@router.patch("/{item_id}", response_model=ItemRead)
def update_item(item_id: int = Path(ge=1), *, payload: ItemUpdate):
    item = FAKE_DB.get(item_id)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} introuvable"
        )

    data = payload.model_dump(exclude_unset=True)
    item.update(data)

    return item


# DELETE /items/{item_id} : supprimer un item
@router.delete(
    "/{item_id}",
    status_code=204,
    response_class=Response
)
def delete_item(item_id: int = Path(ge=1)):
    if item_id not in FAKE_DB:
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} introuvable"
        )

    del FAKE_DB[item_id]
