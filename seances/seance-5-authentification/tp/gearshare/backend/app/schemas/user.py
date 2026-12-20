from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserSummary(BaseModel):
    """Représentation publique minimale d'un utilisateur, incluse dans d'autres ressources.

    Jamais d'email ni de password_hash ici.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=12, max_length=128)  # longueur plutôt que composition (OWASP)
    display_name: str = Field(min_length=2, max_length=80)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    display_name: str
    # pas de password_hash ici


class TokenRead(BaseModel):
    access_token: str
    token_type: str
    expires_in: int  # durée de validité, en secondes
