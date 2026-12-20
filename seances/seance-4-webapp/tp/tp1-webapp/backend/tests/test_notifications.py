from typing import Any
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.routers import reservations


def test_annulation_envoie_une_notification(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, reservation_active: dict[str, Any]
) -> None:
    notifier = Mock()
    monkeypatch.setattr(reservations, "envoyer_notification_annulation", notifier)

    response = client.post(f"/reservations/{reservation_active['id']}/annuler")

    assert response.status_code == 200
    notifier.assert_called_once_with(reservation_id=reservation_active["id"])


def test_annulation_reussit_meme_si_la_notification_echoue(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, reservation_active: dict[str, Any]
) -> None:
    # Décision : l'annulation est acquise même si le service de notification est en panne.
    notifier = Mock(side_effect=ConnectionError("serveur mail injoignable"))
    monkeypatch.setattr(reservations, "envoyer_notification_annulation", notifier)

    response = client.post(f"/reservations/{reservation_active['id']}/annuler")

    assert response.status_code == 200
    assert client.get(f"/reservations/{reservation_active['id']}").json()["statut"] == "annulee"


def test_double_annulation_n_envoie_pas_de_seconde_notification(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, reservation_active: dict[str, Any]
) -> None:
    notifier = Mock()
    monkeypatch.setattr(reservations, "envoyer_notification_annulation", notifier)
    client.post(f"/reservations/{reservation_active['id']}/annuler")

    response = client.post(f"/reservations/{reservation_active['id']}/annuler")

    assert response.status_code == 409
    notifier.assert_called_once()
