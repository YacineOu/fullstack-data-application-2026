# tp-db — TP séance 3 (PostgreSQL)

```bash
docker compose up -d                                   # lance PostgreSQL 16 (healthcheck)
docker compose exec db psql -U gearshare -d gearshare  # se connecter
docker compose down -v                                 # repartir de zéro (rejoue sql/init/)
```

| Fichier | Étape |
|---|---|
| `docker-compose.yml` | 0 — service `db`, volume nommé `pgdata`, init en lecture seule, healthcheck |
| `sql/init/01-schema.sql` | 1 — `users`, `items`, `reservations`, contraintes nommées |
| `sql/init/02-seed.sql` | 2 — jeu de données de référence |
| `sql/etape2-casser.sql` | 2 — 5 violations volontaires + suppression de Bob (messages en commentaire) |
| `sql/requetes.sql` | 3 — les 8 requêtes, résultats en commentaire |
| `sql/etape4-isolation-A.sql`, `-B.sql` | 4 — isolation, deux sessions en parallèle |
| `sql/etape4-atomicite.sql` | 4 — atomicité |
| `sql/etape5-index.sql` + [`MESURES.md`](./MESURES.md) | 5 — volume, index, `EXPLAIN ANALYZE` |
| `sql/init/03-schema-v2.sql` | 6 — avis, tags, non-chevauchement, corrections du v1 |
| `sql/tests-contraintes.sql` | 6 — preuve que les règles sont protégées |
| [`REVIEW-schema.md`](./REVIEW-schema.md) | 6 — mécanisme par règle, grille de review, décision « supprimer un compte » |

## Étape 4 — ce que les transactions m'ont montré

**Isolation** (deux sessions psql) :

| Moment | Session A | Session B lit |
|---|---|---|
| A a modifié le tarif (99.00) sans valider | voit 99.00 | **8.50** |
| A a fait `ROLLBACK` | voit 8.50 | 8.50 |
| A a re-modifié sans valider | voit 99.00 | **8.50** |
| A a fait `COMMIT` | voit 99.00 | **99.00** |

Une modification n'est visible des autres sessions **qu'après `COMMIT`** : en `READ COMMITTED`
(le niveau par défaut de PostgreSQL), il n'y a pas de lecture « sale ».

**Atomicité** : dans une seule transaction, réservation valide → vélo indisponible → réservation
avec un emprunteur inexistant (erreur `reservations_borrower_fk`). Après l'erreur, toute autre
commande est refusée (`current transaction is aborted, commands ignored until end of transaction
block`), et `COMMIT` répond **`ROLLBACK`**. Résultat : **aucune** des modifications n'est
enregistrée (0 réservation en novembre, vélo toujours disponible). C'est exactement ce qu'on veut
pour une réservation : soit tout, soit rien.
