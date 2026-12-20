# Review du schéma — TP séance 3

Schéma relu : `sql/init/01-schema.sql` (v1, cahier des charges de l'étape 1) et
`sql/init/03-schema-v2.sql` (v2 : avis, tags, non-chevauchement, corrections).
Chaque ligne a été vérifiée en lisant le DDL **et** en exécutant `sql/tests-contraintes.sql`.

## Mécanisme retenu pour chaque règle (étape 6.2)

| Règle | Mécanisme | Garanti par la base ? |
|---|---|---|
| 1. Note entière de 1 à 5, commentaire optionnel | `SMALLINT NOT NULL` + `CHECK (note BETWEEN 1 AND 5)`, `commentaire TEXT` nullable | Oui |
| 1. Avis seulement après une réservation `terminee`, par l'emprunteur | L'auteur n'est pas stocké : c'est `reservations.borrower_id`. Le statut `terminee` est dans une **autre table** : un `CHECK` ne peut pas le lire | **Non** : vérifié dans la couche service de l'API (trigger possible, mais logique métier → service, cours §9.3) |
| 2. Un avis lié à exactement une réservation, une réservation au plus un avis | `reservation_id NOT NULL` + `REFERENCES reservations` + `UNIQUE (reservation_id)` | Oui |
| 3. Plusieurs tags par matériel, plusieurs matériels par tag | Table de liaison `item_tags` (clé primaire composite) | Oui |
| 3. Libellé de tag unique, en minuscules | `UNIQUE (libelle)` + `CHECK (libelle = lower(libelle))` | Oui |
| 4. Pas deux réservations actives qui se chevauchent sur un matériel | Contrainte d'exclusion `EXCLUDE USING gist (item_id WITH =, daterange(date_debut, date_fin, '[)') WITH &&) WHERE (statut = 'active')` + extension `btree_gist` | Oui |

## Grille de review

| Point de contrôle | OK / KO | Ce que j'ai corrigé |
|---|---|---|
| Chaque table a une clé primaire | OK | `users_pk`, `items_pk`, `reservations_pk`, `avis_pk`, `tags_pk`, `item_tags_pk`. |
| Les clés étrangères sont déclarées avec `REFERENCES` | OK | 6 clés étrangères, toutes nommées (`*_fk`). Test 4 : avis sur la réservation 999 → `avis_reservation_fk`. |
| Les `ON DELETE` sont explicites et cohérents avec le métier | **KO en v1 → corrigé en v2** | En v1, `items_owner_fk` était en `CASCADE` et `reservations_borrower_fk` sans `ON DELETE`. L'étape 2 a montré que la cascade efface l'historique **d'autres** utilisateurs. v2 : les deux passent en `ON DELETE RESTRICT` explicite (test 8 : supprimer Bob → refusé par `items_owner_fk`). `CASCADE` gardé là où il est logique : réservation → avis, item → réservations, item/tag → `item_tags`. |
| La règle « un seul avis par réservation » est garantie par une contrainte `UNIQUE` | OK | `avis_reservation_unique` (test 2). |
| La note est bornée par un `CHECK (note BETWEEN 1 AND 5)` | OK | `avis_note_bornee` (test 1 : note 6 refusée). |
| La table de liaison item/tag a une clé primaire composite | OK | `item_tags_pk PRIMARY KEY (item_id, tag_id)` (test 6 : même tag deux fois → refusé). |
| Le libellé de tag est `UNIQUE` | OK | `tags_libelle_unique` (test 3). `UNIQUE` seul laisserait passer `Velo` et `velo` : ajout de `tags_libelle_minuscule` (test 5). |
| Les contraintes sont nommées | OK | Toutes, v1 comprise : ce sont ces noms que l'API interceptera en séance 4 pour renvoyer un `409` au lieu d'un `500`. |
| Des index existent sur les clés étrangères | **KO en v1 → corrigé en v2** | PostgreSQL n'indexe pas les FK automatiquement. Ajout de `items_owner_id_idx`, `reservations_item_id_idx`, `reservations_borrower_id_idx`, `item_tags_tag_id_idx`. `avis.reservation_id` est couvert par l'index de son `UNIQUE`, `item_tags.item_id` par la clé primaire composite (première colonne). |
| Le non-chevauchement est réellement garanti (contrainte) ou explicitement laissé à l'applicatif | OK | Garanti par la contrainte d'exclusion `reservations_pas_de_chevauchement` (test 7 refusé). Choix `[)` : un matériel rendu le 12 peut être réemprunté le 12 (test 9 accepté). Une réservation annulée libère le créneau (test 10 accepté). Un contrôle applicatif seul ne suffirait pas : deux requêtes simultanées pourraient toutes deux voir le créneau libre. |
| Aucun type flottant pour un montant, aucun `TIMESTAMP` sans fuseau | OK | `tarif_jour NUMERIC(8, 2)` ; tous les horodatages en `TIMESTAMPTZ`. |

## Question de l'étape 2 — supprimer un compte

Avec `ON DELETE CASCADE`, supprimer Bob a effacé ses 2 items **et les 3 réservations de la base**,
dont l'emprunt de la tente par Alice, celui de l'appareil photo par Chloé, et le prêt du vélo
d'Alice à Bob. **Décision pour GearShare :** supprimer un compte ne doit jamais effacer l'historique
des autres. La base refuse donc la suppression physique d'un utilisateur qui a du matériel ou des
emprunts (`ON DELETE RESTRICT`). La suppression de compte côté API sera une **désactivation avec
anonymisation** (email et nom remplacés), qui conserve les prêts, les emprunts et les avis.
