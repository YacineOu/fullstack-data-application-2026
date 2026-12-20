from pydantic import BaseModel, ConfigDict


class UserSummary(BaseModel):
    """Représentation publique minimale d'un utilisateur, incluse dans d'autres ressources.

    Jamais d'email ni de password_hash ici.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str
