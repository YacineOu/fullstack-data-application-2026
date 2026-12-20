from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Convention de nommage : toutes les contraintes ont un nom stable et lisible, comme le schéma
# de la séance 3 (sinon PostgreSQL invente "users_email_key", "items_owner_id_fkey"...).
# Ces noms sont ceux que l'API pourra intercepter (ex. email déjà utilisé -> 409, séance 5).
NAMING_CONVENTION = {
    "pk": "%(table_name)s_pk",
    "uq": "%(table_name)s_%(column_0_name)s_unique",
    "fk": "%(table_name)s_%(column_0_name)s_fk",
    "ix": "ix_%(table_name)s_%(column_0_name)s",
    "ck": "%(constraint_name)s",  # les CHECK sont déjà nommés explicitement dans les modèles
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)
