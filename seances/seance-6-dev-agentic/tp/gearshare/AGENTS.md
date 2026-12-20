# GearShare — instructions pour les agents

Plateforme de prêt de matériel entre particuliers : on publie un objet, d'autres le réservent.

## Stack et arborescence

- `backend/` : FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, PostgreSQL 16, PyJWT.
  - `app/routers/` : routes HTTP, minces (lire la requête, appeler un service, renvoyer).
  - `app/services/` : logique métier et règles d'autorisation ; lèvent des exceptions métier.
  - `app/repositories/` : accès à la base (`flush`, jamais `commit`).
  - `app/models/` (tables), `app/schemas/` (entrées/sorties), `app/core/` (config, sécurité,
    exceptions), `app/api/deps.py` (session, `CurrentUser`, services).
  - `alembic/versions/` : migrations. `tests/` : pytest.
- `frontend/` : FastAPI + Jinja2 qui appelle l'API via `app/api_client.py`. Il ne décide rien,
  ne vérifie jamais le jeton et ne reçoit pas `JWT_SECRET`.
- `docs/` : templates, fiches et plans des features (`docs/features/<nom>/`).

## Commandes (depuis ce dossier)

- Démarrer : `docker compose up -d --build` (le service `migrate` applique `alembic upgrade head`).
- Tests : `docker compose run --rm backend pytest` (base `gearshare_test`, jamais la base de dev).
- Créer une migration : `docker compose run --rm migrate alembic revision --autogenerate -m "<message>"`,
  puis la relire avant de l'appliquer.
- Appliquer / annuler : `docker compose run --rm migrate alembic upgrade head` / `downgrade -1`.
- Base : `docker compose exec db psql -U gearshare -d gearshare`.

## Conventions

- La logique métier vit dans les services, jamais dans les routers ni le frontend.
- La validation des entrées est dans les schémas Pydantic (`extra="forbid"` sur les entrées).
- Codes HTTP : `201` création, `204` suppression, `401` non authentifié (avec
  `WWW-Authenticate: Bearer`), `403` pas le droit, `404` absent, `409` conflit métier, `422` entrée
  invalide. Les exceptions métier sont traduites par `STATUS_PAR_EXCEPTION` dans `app/main.py`.
- Une règle qui peut l'être est aussi garantie en base (`UNIQUE`, `CHECK`, clé étrangère), avec
  une contrainte nommée.
- Tests : un test par critère d'acceptation, nommé `test_ac_<story>_<critère>_<description>`
  (ex. `test_ac_02_3_avis_en_double_refuse`). Fixtures dans `tests/conftest.py` (`alice`, `bob`,
  `client_alice`, `client_bob`...).
- Messages, noms métier et commentaires en français.

## Interdits

- Aucun secret dans le code ni dans un fichier commité : le `.env` n'est jamais commité.
- Ne jamais modifier une migration déjà appliquée : en écrire une nouvelle.
- Ne jamais lire l'identité dans le corps d'une requête : elle vient du jeton (`CurrentUser`).
- Ne pas modifier de fichier hors de l'étape du plan en cours.
