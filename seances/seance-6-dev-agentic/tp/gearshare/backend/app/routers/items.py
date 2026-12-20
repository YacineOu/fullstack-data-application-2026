from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response

from app.api.deps import CurrentUser, get_item_service
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemRead, ItemUpdate
from app.services.item import ItemService

router = APIRouter(prefix="/items", tags=["items"])

ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]
ItemId = Annotated[int, Path(ge=1)]


@router.get("", response_model=list[ItemRead])
def list_items(
    service: ItemServiceDep,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    q: str | None = None,
    disponible: bool | None = None,
) -> list[Item]:
    return service.lister(skip=skip, limit=limit, q=q, disponible=disponible)


@router.get("/{item_id}", response_model=ItemRead)
def get_item(item_id: ItemId, service: ItemServiceDep) -> Item:
    return service.obtenir(item_id)


@router.post("", response_model=ItemRead, status_code=201)
def create_item(payload: ItemCreate, current_user: CurrentUser, service: ItemServiceDep) -> Item:
    return service.creer(payload, owner_id=current_user.id)  # le propriétaire vient du jeton


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(
    item_id: ItemId, payload: ItemUpdate, current_user: CurrentUser, service: ItemServiceDep
) -> Item:
    return service.modifier(item_id, payload, current_user_id=current_user.id)


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete_item(item_id: ItemId, current_user: CurrentUser, service: ItemServiceDep) -> None:
    service.supprimer(item_id, current_user_id=current_user.id)
