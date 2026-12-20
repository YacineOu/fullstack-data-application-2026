from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ReservationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: int = Field(ge=1)
    date_debut: date
    date_fin: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.date_fin <= self.date_debut:
            raise ValueError("date_fin doit être postérieure à date_debut")
        return self


class ReservationUpdate(BaseModel):
    """Corps de PATCH /reservations/{id} : seule l'annulation est possible."""

    model_config = ConfigDict(extra="forbid")

    statut: Literal["annulee"]


class ReservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    borrower_id: int
    date_debut: date
    date_fin: date
    statut: Literal["active", "annulee", "terminee"]


class ItemResume(BaseModel):
    """Le matériel d'une réservation, réduit à ce que l'historique affiche."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str


class ReservationHistoriqueRead(ReservationRead):
    """Feature historique : une réservation de l'emprunteur connecté, avec son matériel."""

    item: ItemResume
