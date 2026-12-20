# Appliquer les migrations au démarrage : notre choix

## Les quatre questions

**1. Au deuxième `docker compose up`, la base est déjà à jour.**
`alembic upgrade head` compare la révision enregistrée dans `alembic_version` à la dernière
migration : il n'y a rien à faire, la commande se termine en une seconde avec le code 0. Avec un
service `migrate`, celui-ci passe à `Exited (0)` et le backend démarre normalement. Avec un
`entrypoint.sh`, c'est pareil, mais la vérification est refaite à chaque redémarrage du backend.

**2. Une migration échoue.**
Service `migrate` : il passe à `Exited (1)` dans `docker compose ps -a`, l'erreur Alembic est dans
`docker compose logs migrate`, et **le backend ne démarre pas** (`depends_on` avec
`condition: service_completed_successfully`). L'API n'est jamais servie sur un schéma incohérent.
`entrypoint.sh` : avec `set -e`, le conteneur backend s'arrête aussi, mais l'erreur est mélangée aux
logs de l'API, et une `restart policy` le relancerait en boucle.

**3. Trois instances du backend démarrent en même temps sur une base non migrée.**
`entrypoint.sh` : les trois lancent `alembic upgrade head` en même temps. Elles se marchent dessus
(deux `CREATE TABLE` identiques, l'une échoue ; ou une instance sert des requêtes pendant qu'une
autre migre). Service `migrate` : la migration est faite **une seule fois** par un conteneur
dédié, et les instances ne démarrent qu'une fois qu'il a réussi.

**4. Le backend tourne en `--reload`.**
Service `migrate` : aucun impact. `--reload` ne redémarre que le processus `uvicorn` du backend, la
migration a déjà eu lieu dans un autre conteneur. Pour appliquer une nouvelle migration en cours
de développement : `docker compose run --rm migrate` (ou relancer `docker compose up`).
`entrypoint.sh` : `--reload` ne relance pas le script, seulement `uvicorn`, donc la migration ne
se rejoue qu'au redémarrage du conteneur.

## Notre choix : le service `migrate`

Les responsabilités sont séparées : la migration se lance, échoue et se lit dans les logs
indépendamment de l'API. Le backend ne démarre **jamais** sur une base mal migrée. Le
comportement reste correct si l'on passe un jour à plusieurs instances. Le coût est faible : un
service de plus dans `docker-compose.yml`, construit à partir de la même image que le backend.

Vérification depuis zéro : `docker compose down -v` puis `docker compose up --build`. Ordre observé
dans les logs : `db` healthy → `migrate` (`Running upgrade -> 8e246575f90a, schema initial`) puis
`Exited (0)` → `backend` (`Application startup complete`) → `frontend`.
