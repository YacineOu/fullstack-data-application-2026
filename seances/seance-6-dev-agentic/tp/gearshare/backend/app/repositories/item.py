from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.item import Item


class ItemRepository:
    """Sait chercher et écrire des items. Aucune règle métier, aucun commit()."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def find_all(
        self, *, skip: int = 0, limit: int = 20, q: str | None = None, disponible: bool | None = None
    ) -> list[Item]:
        # selectinload : les propriétaires de toute la page sont chargés en UNE requête
        # supplémentaire (WHERE users.id IN (...)) au lieu d'une requête par item (N+1).
        stmt = select(Item).options(selectinload(Item.owner)).order_by(Item.id)
        if q is not None:
            stmt = stmt.where(Item.titre.ilike(f"%{q}%"))  # paramètre lié, pas de SQL concaténé
        if disponible is not None:
            stmt = stmt.where(Item.disponible == disponible)
        return list(self.db.scalars(stmt.offset(skip).limit(limit)))

    def add(self, item: Item) -> Item:
        self.db.add(item)
        self.db.flush()        # obtient l'id ; le commit est fait par get_db
        self.db.refresh(item)
        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
        self.db.flush()

    def save(self, obj) -> None:
        """Envoie les modifications en attente et relit l'objet (valeurs normalisées par la base,
        ex. Numeric(8, 2)). Pas de commit : c'est get_db qui valide."""
        self.db.flush()
        self.db.refresh(obj)
