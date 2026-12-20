from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserSummary


class AvisCreate(BaseModel):
    """Corps de POST /reservations/{id}/avis. Ni l'auteur ni la réservation : ils viennent du
    jeton et de l'URL."""

    model_config = ConfigDict(extra="forbid")

    note: int = Field(ge=1, le=5)
    commentaire: str | None = Field(default=None, max_length=1000)


class AvisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reservation_id: int
    note: int
    commentaire: str | None
    created_at: datetime
    auteur: UserSummary  # nom affiché de l'auteur, jamais son email


class ReputationRead(BaseModel):
    """Réputation publique d'une annonce, calculée à la consultation (décision de la fiche)."""

    moyenne: float | None  # None tant qu'il n'y a aucun avis
    nombre: int
    avis: list[AvisRead]
