import os
from datetime import date
from typing import Any

import httpx


class ApiError(Exception):
    """Erreur renvoyée par le backend, ou backend injoignable."""

    def __init__(self, status_code: int, detail: Any) -> None:
        super().__init__(f"{status_code}: {detail}")
        self.status_code = status_code
        self.detail = detail

    def messages(self) -> list[str]:
        """Transforme le `detail` de l'API en messages affichables.

        - erreur métier (404, 409...) : `detail` est une chaîne ;
        - erreur de validation (422) : `detail` est une liste d'erreurs, une par champ,
          chacune avec `loc` (dont le dernier élément est le nom du champ) et `msg`.
        """
        if isinstance(self.detail, str):
            return [self.detail]
        if isinstance(self.detail, list):
            messages = []
            for erreur in self.detail:
                loc = erreur.get("loc") or []
                champ = loc[-1] if loc else None
                msg = str(erreur.get("msg", "Valeur invalide")).removeprefix("Value error, ")
                # loc == ["body"] : erreur sur l'ensemble du formulaire (ex. dates incohérentes)
                if champ is None or champ == "body":
                    messages.append(msg)
                else:
                    messages.append(f"{champ} : {msg}")
            return messages
        return ["Une erreur est survenue."]


class ApiClient:
    """Porte d'entrée unique du frontend vers l'API du backend."""

    def __init__(self, base_url: str, timeout: float = 10) -> None:
        self._http = httpx.Client(base_url=base_url, timeout=timeout)

    def _send(self, method: str, url: str, *, token: str | None = None, **kwargs: Any) -> Any:
        # Le jeton est passé à CHAQUE appel, jamais rangé dans l'instance : api_client est
        # partagé par toutes les requêtes de tous les utilisateurs.
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        try:
            response = self._http.request(method, url, headers=headers, **kwargs)
        except httpx.RequestError as exc:
            raise ApiError(503, "Le service est momentanément indisponible.") from exc
        if response.is_error:
            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = response.text
            raise ApiError(response.status_code, detail)
        return response.json() if response.content else None

    # --- authentification --------------------------------------------------

    def login(self, email: str, password: str) -> dict[str, Any]:
        # formulaire OAuth2 : data= (encodé comme un formulaire), pas json=
        return self._send("POST", "/auth/login", data={"username": email, "password": password})

    def register(self, email: str, password: str, display_name: str) -> dict[str, Any]:
        return self._send(
            "POST",
            "/auth/register",
            json={"email": email, "password": password, "display_name": display_name},
        )

    def me(self, token: str | None) -> dict[str, Any]:
        return self._send("GET", "/auth/me", token=token)

    # --- items -------------------------------------------------------------

    def list_items(
        self, limit: int = 100, *, q: str | None = None, disponible: bool | None = None
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": limit}
        if q:
            params["q"] = q  # feature recherche : le filtre est fait par le backend
        if disponible:
            params["disponible"] = True
        return self._send("GET", "/items", params=params)

    def get_item(self, item_id: int) -> dict[str, Any]:
        return self._send("GET", f"/items/{item_id}")

    def create_item(self, token: str | None, data: dict[str, Any]) -> dict[str, Any]:
        return self._send("POST", "/items", token=token, json=data)

    # --- reservations ------------------------------------------------------

    def list_reservations(self, token: str | None, item_id: int) -> list[dict[str, Any]]:
        return self._send(
            "GET", "/reservations", token=token, params={"item_id": item_id, "limit": 100}
        )

    def mes_reservations(self, token: str | None) -> list[dict[str, Any]]:
        # Feature historique : le backend filtre sur l'utilisateur du jeton.
        return self._send("GET", "/reservations/moi", token=token)

    def create_reservation(
        self, token: str | None, item_id: int, date_debut: date, date_fin: date
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            "/reservations",
            token=token,
            json={"item_id": item_id, "date_debut": date_debut.isoformat(), "date_fin": date_fin.isoformat()},
        )

    def change_reservation_status(
        self, token: str | None, reservation_id: int, statut: str
    ) -> dict[str, Any]:
        # Annuler = PATCH /reservations/{id} avec {"statut": "annulee"}.
        return self._send(
            "PATCH", f"/reservations/{reservation_id}", token=token, json={"statut": statut}
        )

    # --- avis (feature avis) -----------------------------------------------

    def cloturer_reservation(self, token: str | None, reservation_id: int) -> dict[str, Any]:
        return self._send("POST", f"/reservations/{reservation_id}/cloturer", token=token)

    def publier_avis(
        self, token: str | None, reservation_id: int, note: str, commentaire: str | None
    ) -> dict[str, Any]:
        # note transmise telle quelle : c'est le backend qui valide (entier de 1 à 5).
        return self._send(
            "POST",
            f"/reservations/{reservation_id}/avis",
            token=token,
            json={"note": note, "commentaire": commentaire},
        )

    def get_reputation(self, item_id: int) -> dict[str, Any]:
        return self._send("GET", f"/items/{item_id}/reputation")


api_client = ApiClient(base_url=os.environ["API_BASE_URL"])
