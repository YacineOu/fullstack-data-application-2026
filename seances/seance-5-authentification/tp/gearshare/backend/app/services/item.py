from app.core.exceptions import AccesRefuse, RessourceIntrouvable
from app.models.item import Item
from app.repositories.item import ItemRepository
from app.schemas.item import ItemCreate, ItemUpdate


class ItemService:
    """Règles métier des items. Ne connaît pas HTTP : lève des exceptions métier."""

    def __init__(self, items: ItemRepository) -> None:
        self.items = items

    def lister(self, *, skip: int, limit: int, q: str | None, disponible: bool | None) -> list[Item]:
        return self.items.find_all(skip=skip, limit=limit, q=q, disponible=disponible)

    def obtenir(self, item_id: int) -> Item:
        item = self.items.get(item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        return item

    def creer(self, data: ItemCreate, *, owner_id: int) -> Item:
        # Séance 5 : le propriétaire vient du jeton (owner_id fourni par la route), jamais du corps.
        return self.items.add(Item(**data.model_dump(), owner_id=owner_id))

    def _verifier_proprietaire(self, item: Item, current_user_id: int) -> None:
        if item.owner_id != current_user_id:
            raise AccesRefuse("Vous n'êtes pas le propriétaire de ce matériel")

    def modifier(self, item_id: int, data: ItemUpdate, *, current_user_id: int) -> Item:
        item = self.obtenir(item_id)
        self._verifier_proprietaire(item, current_user_id)
        for champ, valeur in data.model_dump(exclude_unset=True).items():
            setattr(item, champ, valeur)
        self.items.save(item)
        return item

    def supprimer(self, item_id: int, *, current_user_id: int) -> None:
        item = self.obtenir(item_id)  # 404 avant 403
        self._verifier_proprietaire(item, current_user_id)
        self.items.delete(item)
