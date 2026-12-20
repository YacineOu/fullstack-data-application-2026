# Cas de tests — chevauchement de réservations

**Règle** (`ReservationRepository.find_chevauchements`) : un créneau demandé `[debut, fin)` est en
conflit avec une réservation **active** du même item `[d, f)` si `d < fin ET f > debut`.

Raisonnement : il n'y a **pas** de conflit si l'un finit avant que l'autre commence
(`f <= debut` ou `fin <= d`). La négation donne les deux comparaisons. Elle couvre les trois cas de
conflit, **y compris l'englobant**, qu'une condition du type « le début demandé tombe dans un
créneau existant » raterait.

**Décision sur les créneaux jointifs : pas de conflit.** Un matériel rendu le 15 peut être
réemprunté le 15 (inégalités strictes, comme l'intervalle `[)` de la séance 3).

Créneau existant pour tous les cas : réservation active de l'item 1, **du 10 au 15 mars 2027**.

| # | Cas | Créneau demandé | Code attendu | Résultat obtenu |
|---|---|---|---|---|
| 1 | Avant | 01 → 05 mars | `201` | `201` |
| 2 | Après | 20 → 25 mars | `201` | `201` |
| 3 | Chevauchement partiel au début | 08 → 12 mars | `409` | `409` « Ce créneau est déjà réservé » |
| 4 | Chevauchement partiel à la fin | 13 → 18 mars | `409` | `409` « Ce créneau est déjà réservé » |
| 5 | Englobant | 05 → 20 mars | `409` | `409` « Ce créneau est déjà réservé » |
| 6 | Englobé (bonus) | 11 → 13 mars | `409` | `409` « Ce créneau est déjà réservé » |
| 7 | Jointif : commence le jour de la fin existante | 15 → 17 mars | `201` | `201` |
| 8 | Jointif : finit le jour du début existant | 07 → 10 mars | `201` | `201` |

Autres règles vérifiées :

| Cas | Code attendu | Résultat obtenu |
|---|---|---|
| Item inexistant (`item_id` 999) | `404` | `404` « Item 999 introuvable » |
| Item indisponible | `409` | `409` « Ce matériel n'est pas disponible » |
| Annuler une réservation active | `200` | `200`, `statut: annulee` |
| Annuler une réservation déjà annulée | `409` | `409` « La réservation 1 n'est pas active (annulee) » |
| `PATCH` avec `{"statut": "active"}` | `422` | `422` (le schéma n'accepte que `annulee`) |
| Réservation annulée : le créneau se libère | `201` | `201` (seules les réservations `active` sont comparées) |

Rejoués avec `curl` sur `http://localhost:8000` (script `_claude/tp4-2-etape7.bat`).
