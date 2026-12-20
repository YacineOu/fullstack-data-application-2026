"""Exceptions métier. Elles ne connaissent pas HTTP : la traduction est faite dans main.py."""


class DomainError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class RessourceIntrouvable(DomainError):
    """La ressource demandée (ou référencée) n'existe pas."""


class ConflitMetier(DomainError):
    """L'opération viole une règle métier (créneau pris, déjà annulée...)."""


class AccesRefuse(DomainError):
    """L'utilisateur n'a pas le droit de faire cette opération (séance 5)."""


class EmailDejaUtilise(DomainError):
    """Un compte existe déjà avec cet email (séance 5)."""
