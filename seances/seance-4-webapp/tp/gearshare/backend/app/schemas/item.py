from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.user import UserSummary


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    owner_id: int = Field(ge=1)  # TODO séance 5 : déduit de l'utilisateur connecté
    titre: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: Decimal = Field(gt=0, max_digits=8, decimal_places=2)
    disponible: bool = True


class ItemUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titre: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: Decimal | None = Field(default=None, gt=0, max_digits=8, decimal_places=2)
    disponible: bool | None = None

    @model_validator(mode="after")
    def refuser_null(self):
        # None signifie "champ non transmis" : un null explicite sur un champ obligatoire
        # violerait la contrainte NOT NULL (bug trouvé en séance 1).
        for champ in ("titre", "tarif_jour", "disponible"):
            if champ in self.model_fields_set and getattr(self, champ) is None:
                raise ValueError(f"{champ} ne peut pas être null")
        return self


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str
    description: str | None
    tarif_jour: Decimal
    disponible: bool
    owner: UserSummary
