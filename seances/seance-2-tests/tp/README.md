# TP — Séance 2 : tester l'API de la séance 1 (2h)

## Ce que vous allez faire

Ce TP consiste à écrire les tests de l'API que vous avez developpé en séance 1 : le CRUD `items` et
la ressource `reservations`.

## Objectifs du TP

À la fin de ce TP, vous devez savoir :

- installer et lancer pytest dans le projet de la séance 1, dans son conteneur ;
- tester une API FastAPI avec `TestClient`, sans démarrer de serveur ;
- écrire des fixtures : un client partagé, un stockage remis à zéro, un item déjà créé ;
- automatiser, en tests de contrat, toutes les vérifications faites à la main en séance 1 ;


---

## Mon rendu

Projet : [`projet-demo/`](./projet-demo/) — mon API de la séance 1 (CRUD `items` + `reservations`),
copiée ici, avec sa suite de tests dans `tests/`.

### Étape 0 — pytest dans le conteneur

- `requirements.txt` : `pytest`, `pytest-cov`, `httpx` ; `pytest.ini` : `pythonpath = .`, `testpaths = tests`.
- `Dockerfile` copie `tests/` et `pytest.ini` ; `docker-compose.yml` les monte en volume (plus un
  nom de projet `gearshare-seance2` pour ne pas écraser le conteneur de la séance 1).
- Commande : `docker compose run --rm api pytest --cov=app --cov-report=term-missing`

### Étape 1 — Isoler l'état : plus de compteur global, fixtures

- Les deux `_next_id` globaux sont remplacés par `max(stockage, default=0) + 1` : vider le
  dictionnaire suffit à repartir de zéro.
- `tests/conftest.py` : `Storage` (référence les vrais dictionnaires, `reset_all()`), fixtures
  `storage` → `client` → `item_velo` → `reservation_active`.

### Étapes 2 à 5 — Les tests (64 tests)

| Fichier | Ce qui est testé |
|---|---|
| `test_health.py` | `/health` |
| `test_items.py` | CRUD complet : nominal, `404` sur chaque route, `422` paramétrés (création, `PATCH`, query `limit`/`skip`/`disponible`, `/items/abc`), filtres `q` et `disponible`, pagination, `DELETE` → `204` puis `404` |
| `test_reservations.py` | création `201` relisible, dates invalides `422`, champs invalides `422`, filtre `item_id`, `limit`, `404`, annulation `200`, `409`, `404` |
| `test_schemas.py` | tests unitaires des schémas Pydantic sans HTTP (dates, `ItemUpdate`) |
| `test_notifications.py` | `Mock` + `monkeypatch` sur `envoyer_notification_annulation` (appelée une fois, annulation acquise même si la notification échoue, pas de 2ᵉ notification sur un `409`) |

Résultat dans le conteneur (tests + couverture) :

<img width="1712" height="804" alt="image" src="https://github.com/user-attachments/assets/17ce8d7b-6107-49a9-b57c-8483167e7ad9" />


### Étape 6 — Couverture

100 % des lignes de `app/` exécutées (objectif du cours : 70–80 %). Mais la couverture ne prouve
pas que les tests vérifient quelque chose : c'est l'objet de l'étape suivante.

### Étape 7 — Tests de mutation

Détail des 5 mutations et de ce qu'elles m'ont appris : [`MUTATIONS.md`](./projet-demo/MUTATIONS.md).

Exemple : suppression du contrôle `409` dans l'annulation → la suite devient rouge :

<img width="1061" height="100" alt="image" src="https://github.com/user-attachments/assets/8db3d50e-5bfc-4d10-af95-adfdb08ac536" />

