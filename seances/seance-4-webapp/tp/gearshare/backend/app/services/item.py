from app.core.exceptions import RessourceIntrouvable
from app.models.item import Item
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository
from app.schemas.item import ItemCreate, ItemUpdate


class ItemService:
    """Règles métier des items. Ne connaît pas HTTP : lève des exceptions métier."""

    def __init__(self, items: ItemRepository, users: UserRepository) -> None:
        self.items = items
        self.users = users

    def lister(self, *, skip: int, limit: int, q: str | None, disponible: bool | None) -> list[Item]:
        return self.items.find_all(skip=skip, limit=limit, q=q, disponible=disponible)

    def obtenir(self, item_id: int) -> Item:
        item = self.items.get(item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        return item

    def creer(self, data: ItemCreate) -> Item:
        # Sans ce contrôle, la clé étrangère lèverait une IntegrityError : une 500.
        if self.users.get(data.owner_id) is None:
            raise RessourceIntrouvable(f"Utilisateur {data.owner_id} introuvable")
        return self.items.add(Item(**data.model_dump()))

    def modifier(self, item_id: int, data: ItemUpdate) -> Item:
        item = self.obtenir(item_id)
        for champ, valeur in data.model_dump(exclude_unset=True).items():
            setattr(item, champ, valeur)
        self.items.save(item)
        return item

    def supprimer(self, item_id: int) -> None:
        self.items.delete(self.obtenir(item_id))
