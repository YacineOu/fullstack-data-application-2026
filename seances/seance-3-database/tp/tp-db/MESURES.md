# Mesures — étape 5 (index et EXPLAIN ANALYZE)

Mesures faites sur mon PC : PostgreSQL 16.11 dans Docker (`postgres:16`, collation `en_US.utf8`),
table `items` avec **200 004 lignes** (4 du jeu de données + 200 000 générées par `generate_series`).
Script : [`sql/etape5-index.sql`](./sql/etape5-index.sql).

## Recherche d'un titre exact

`SELECT * FROM items WHERE titre = 'Item de test 123456';`

| | Plan | Lignes examinées | Temps d'exécution |
|---|---|---|---|
| Sans index | `Seq Scan on items` | 200 004 (200 003 écartées par le filtre) | **20,998 ms** |
| Avec `CREATE INDEX items_titre_idx ON items (titre)` | `Index Scan using items_titre_idx` | 1 | **0,160 ms** |

L'index rend la recherche environ **130 fois plus rapide**. Sans index, PostgreSQL lit toute la table
pour en garder une ligne. Avec l'index (un B-tree trié sur `titre`), il descend directement à la bonne
valeur. Le coût estimé passe de 4 562 à 8,44.

## (a) Titre qui se termine par `123456`

`SELECT * FROM items WHERE titre LIKE '%123456';`

| Plan | Temps |
|---|---|
| `Seq Scan on items` (l'index existe mais n'est **pas** utilisé) | **39,818 ms** |

**Pourquoi l'index ne sert à rien :** un B-tree est trié par le **début** de la chaîne, comme un
dictionnaire. Avec un joker en tête (`%123456`), le début est inconnu : il n'y a aucun point d'entrée
dans l'arbre, donc PostgreSQL doit tout parcourir. Il faudrait un autre type d'index (trigrammes,
extension `pg_trgm`) pour ce genre de recherche.

**Bonus — joker en fin** (`LIKE 'Item de test 12345%'`) : `Seq Scan` aussi (**29,370 ms**), alors que
le début est connu. La cause est la collation : en `en_US.utf8`, l'ordre du B-tree suit les règles
linguistiques, que `LIKE` ne peut pas exploiter. Avec un index dédié
`CREATE INDEX items_titre_pattern_idx ON items (titre text_pattern_ops)`, on obtient un
`Index Scan using items_titre_pattern_idx` en **0,098 ms** (300 fois plus rapide).

## (b) Index sur une colonne booléenne

`CREATE INDEX items_disponible_idx ON items (disponible);`

Répartition : les 200 004 lignes sont à `disponible = TRUE`, aucune à `FALSE`.

| Requête | Lignes renvoyées | Plan | Temps |
|---|---|---|---|
| `WHERE disponible = TRUE` | 200 004 (100 %) | `Seq Scan` : l'index est **ignoré** | **32,651 ms** |
| `WHERE disponible = FALSE` | 0 | `Index Scan using items_disponible_idx` | **0,080 ms** |

**Explication :** l'optimiseur choisit le plan en fonction de la **sélectivité**. Pour renvoyer
toute la table, passer par l'index ajouterait des allers-retours inutiles : lire la table
séquentiellement coûte moins cher. Pour une valeur rare (ici absente), l'index trouve tout de suite
les lignes. Un index sur une colonne à deux valeurs n'est donc utile que si la valeur cherchée est
rare. Sinon, il ralentit les écritures pour rien. (Un **index partiel**
`CREATE INDEX ... WHERE disponible = FALSE` serait plus petit pour ce cas.)

## Ce que je retiens

- Un index accélère énormément une recherche **sélective** sur une valeur ou un préfixe exploitable.
- Il ne sert à rien pour un `LIKE` avec un joker en tête, ni pour une valeur qui concerne presque
  toutes les lignes : c'est `EXPLAIN ANALYZE` qui le dit, pas l'intuition.
- Chaque index a un coût (espace disque, `INSERT` et `UPDATE` plus lents) : on indexe ce qu'on
  filtre ou joint souvent, comme les clés étrangères (fait dans `03-schema-v2.sql`).
