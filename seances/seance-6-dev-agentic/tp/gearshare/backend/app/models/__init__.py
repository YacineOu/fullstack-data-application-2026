"""Importe Base ET tous les modèles : sans ces imports, une table est invisible pour Alembic
(Base.metadata ne la connaît pas) et autogenerate proposerait de la supprimer."""

from app.models.avis import Avis
from app.models.base import Base
from app.models.item import Item
from app.models.reservation import Reservation
from app.models.user import User

__all__ = ["Avis", "Base", "Item", "Reservation", "User"]
