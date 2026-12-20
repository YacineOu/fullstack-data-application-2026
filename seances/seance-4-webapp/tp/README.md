# TP — Séance 4 : mon rendu

Énoncés : [TP 1 — frontend](./tp1-frontend.md) · [TP 2 — backend sur PostgreSQL](./tp2-backend-db.md)

---

## TP 1 — Brancher un frontend sur l'API

Projet : [`tp1-webapp/`](./tp1-webapp/) — `backend/` (l'API des séances 1-2) + `frontend/`
(FastAPI + Jinja2), lancés par un seul `docker compose up --build`.

> Organisation du dépôt : ce dépôt garde un dossier par séance. Le backend de la séance 2
> (`seance-2-tests/tp/projet-demo`) a donc été **copié** dans `tp1-webapp/backend/` plutôt que
> déplacé avec `git mv`, pour que le rendu de la séance 2 reste intact.

### Étape 0 — Dépôt réorganisé, tests de la séance 2 inchangés

Un seul ajout au backend : `PATCH /reservations/{id}` avec `{"statut": "annulee"}`, la forme REST
de l'annulation attendue par le frontend (cours 1 §2.3 : pas de verbe dans l'URL). L'ancienne route
`POST /reservations/{id}/annuler` est conservée, donc les **64 tests de la séance 2 passent sans
modification**, plus 7 nouveaux tests pour `PATCH` (`tests/test_reservations_patch.py`).

`docker compose ps` (2 services), `/health`, puis les tests du backend dans son conteneur : **71 passed** (64 de la séance 2 + 7 pour `PATCH`).

![Étape 0 : services lancés et 71 tests verts](./captures/tp1-etape0-tests.png)

### Étapes 1 et 2 — Squelette du frontend et client d'API

- `frontend/requirements.txt` : `fastapi`, `uvicorn`, `jinja2`, `httpx`, `python-multipart`
  (versions fixées), pas de SQLAlchemy ni de driver PostgreSQL.
- `API_BASE_URL=http://backend:8000` dans `environment:` ; `app/api_client.py` est le **seul**
  module qui appelle le backend (classe `ApiClient`, timeout de 10 s, `ApiError.messages()` qui
  gère un `detail` chaîne ou liste d'erreurs `422`).
- Expérience `localhost` : dans le conteneur du frontend, `localhost` désigne le frontend lui-même,
  d'où l'`ApiError` `503`.

Feuille de style servie (`HTTP 200`), liste des items lue par `api_client` depuis le conteneur du frontend, `ApiError 503` avec `API_BASE_URL=http://localhost:8000`, et `HTTP 404` pour `/items/9999`.

![Étapes 1 à 3 : style, client d API, expérience localhost, 404](./captures/tp1-etapes1-3-client-api.png)

### Étape 3 — Liste et détail

Liste des objets. L'item intitulé `<b>Test XSS</b>` s'affiche **en texte** (balises visibles, pas en gras) : Jinja2 échappe le HTML automatiquement.

![Liste des objets, titre XSS échappé](./captures/tp1-e3-liste-xss.png)

Item inexistant (`/items/9999`) : page d'erreur propre, code `404`.

![Page 404](./captures/tp1-e3-404.png)

### Étape 4 — Formulaire de création

Création valide : redirection (Post/Redirect/Get) vers la page de l'objet, avec un message de succès. Recharger la page ne recrée pas l'objet.

![Objet créé](./captures/tp1-e4-creation.png)

Tarif à `0`, attribut `min` retiré dans les outils du navigateur : c'est le **backend** qui refuse (`422`). Le message est rattaché au champ et la saisie est conservée.

![Erreur 422 sur le tarif](./captures/tp1-e4-erreur-tarif.png)

Titre de 2 caractères (`minlength` retiré) : `422` du backend, message rattaché au champ `titre`.

![Erreur 422 sur le titre](./captures/tp1-e4-erreur-titre.png)

### Étape 5 — Réserver et annuler

Réservation créée : elle apparaît sur la page de l'objet, avec un bouton « Annuler ».

![Réservation créée](./captures/tp1-e5-reservation.png)

Dates incohérentes : le `422` du backend (`model_validator`) est affiché dans le formulaire de réservation, et les dates saisies sont conservées.

![Erreur sur les dates](./captures/tp1-e5-dates-invalides.png)

Annulation : le formulaire envoie un `POST` au frontend, qui appelle `PATCH /reservations/{id}` avec `{"statut": "annulee"}`.

![Réservation annulée](./captures/tp1-e5-annulation.png)

Deuxième annulation de la même réservation (page restée ouverte) : le `409` du backend devient un message clair, pas une page d'erreur.

![Réservation déjà annulée](./captures/tp1-e5-deja-annulee.png)

### Étape 6 — Les limites

Backend arrêté (`docker compose stop backend`) : le frontend reste joignable et affiche une page
« service indisponible » (`503`), grâce au `httpx.RequestError` traduit en `ApiError(503)`.

![Backend arrêté : page 503](./captures/tp1-e6-backend-arrete.png)

Backend relancé : **la liste est vide**. Les items et réservations vivaient dans des dictionnaires
en mémoire, perdus à chaque redémarrage du processus.

![Liste vide après redémarrage du backend](./captures/tp1-e6-liste-vide.png)

**Les deux limites du stockage en mémoire :**

1. **Aucune persistance** : un redémarrage (ou un `--reload` après une modification du code)
   efface toutes les données.
2. **Aucune cohérence entre ressources** : une réservation peut viser un item inexistant
   (`POST /reservations` avec `item_id: 999` → `201`), et deux réservations actives peuvent
   se chevaucher sur le même item. Rien ne relie les deux dictionnaires.

**« Si deux réservations ne doivent pas se chevaucher, où mettre cette règle ? »** Pas dans le
frontend : un autre client (`curl`, une appli mobile) appellerait l'API directement et
contournerait la règle. Elle va **dans le backend**, et la garantie la plus forte est la base de
données. C'est l'objet du TP 2.

---

## TP 2 — Brancher le backend sur PostgreSQL

Projet : [`gearshare/`](./gearshare/) — `backend/` en couches (`models`, `schemas`,
`repositories`, `services`, `routers`), Alembic, `frontend/` du TP 1 adapté, `docker-compose.yml`
à quatre services (`db`, `migrate`, `backend`, `frontend`).

```bash
cd gearshare
cp .env.example .env
docker compose up --build      # base migrée automatiquement, API :8000, frontend :8080
```

Livrables : [`docs/choix-migrations.md`](./gearshare/docs/choix-migrations.md) ·
[`docs/review-couches.md`](./gearshare/docs/review-couches.md) ·
[`docs/review-migrations.md`](./gearshare/docs/review-migrations.md) ·
[`docs/cas-tests-chevauchement.md`](./gearshare/docs/cas-tests-chevauchement.md)

### Étapes 0, 1, 3 et 6 — Configuration, migrations, démarrage depuis zéro

`.env` ignoré par Git, `.env.example` commité ; migrations appliquées par le service `migrate`
(choix justifié dans `docs/choix-migrations.md`).

`.env` ignoré par Git (seul `.env.example` est suivi) ; un seul `docker compose up` depuis une
base vide : `db` healthy → `migrate` applique la migration puis `Exited (0)` → `backend` et
`frontend` démarrent ; la table `alembic_version` contient la révision `8e246575f90a`.

![Étapes 0, 1 et 6 : .env ignoré, ordre de démarrage, migration appliquée](./captures/tp2-etapes0-6-demarrage.png)

Tables créées par la migration (aucun `CREATE TABLE` écrit à la main), contraintes nommées et
`ON DELETE` conformes à la séance 3, puis aller-retour `alembic downgrade base` / `upgrade head`.

![Étape 3 : tables, \d items et aller-retour de migration](./captures/tp2-etape3-schema-cycle.png)

### Étape 4 — La verticale `items` : les données sont en base et survivent

Création, lecture et `404` via l'API ; l'item est **vraiment en base** (`SELECT` dans `psql`) et
**survit** à un `docker compose restart`. Point de contrôle : un `owner_id` inexistant donne un
`404` propre (vérifié par le service), et rien n'est écrit (`count` inchangé, rollback de `get_db`).
Sans ce contrôle dans le service, la clé étrangère levait une `IntegrityError` (500) : voir
[`docs/review-migrations.md`](./gearshare/docs/review-migrations.md).

![Étape 4 : CRUD items sur PostgreSQL, persistance après redémarrage](./captures/tp2-etape4-items-persistance.png)

### Étape 5 — Le N+1 : 22 requêtes → 2

`ItemRead` expose maintenant `owner: UserSummary` (`id`, `display_name`). Avec 21 items appartenant
à 21 propriétaires différents, `GET /items` faisait **22 requêtes** (1 pour les items + 1 par
propriétaire, déclenchée par la sérialisation `response_model`). Avec `selectinload(Item.owner)`
dans le repository : **2 requêtes**, dont un seul `SELECT ... FROM users WHERE users.id IN (...)`.

![Étape 5 : N+1, 22 requêtes avant, 2 après](./captures/tp2-etape5-n-plus-1.png)

### Étape 7 — La verticale `reservations` : cas de chevauchement

Règle de conflit (dans `ReservationRepository.find_chevauchements`) : `date_debut < fin ET date_fin > debut`
sur les réservations **actives** du même item. Elle couvre les chevauchements partiels **et
l'englobant** ; les créneaux jointifs (rendu le 15, repris le 15) ne sont pas en conflit.
Toutes les règles sont dans le service et sont traduites en `404`/`409` par le gestionnaire
d'exceptions global. Détail des cas : [`docs/cas-tests-chevauchement.md`](./gearshare/docs/cas-tests-chevauchement.md).

![Étape 7 : 8 cas de chevauchement et règles du service](./captures/tp2-etape7-chevauchements.png)

### Le frontend sur la vraie base (étapes 6.4 et 7.5)

La liste lit désormais PostgreSQL et affiche le propriétaire de chaque objet (`owner` ajouté à
l'étape 5). Les tarifs sont des `Numeric(8, 2)`, sérialisés `"8.50"`.

![Frontend sur la vraie base : colonne propriétaire](./captures/tp2-frontend-liste-proprietaires.png)

Le formulaire de réservation affiche aussi les `409` du backend : ici, un créneau du 3 au 4 mars
alors que le vélo est déjà réservé du 1er au 5. Changements imposés au frontend par le nouveau
contrat (`owner_id`, `borrower_id` provisoires, gestion du `409`) : section 5 de
[`docs/review-migrations.md`](./gearshare/docs/review-migrations.md).

![Frontend : conflit de réservation 409 affiché dans le formulaire](./captures/tp2-frontend-conflit-409.png)
