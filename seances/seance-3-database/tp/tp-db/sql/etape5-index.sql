-- TP séance 3 — étape 5 : volume, index et EXPLAIN ANALYZE

\echo '=== Generation de 200 000 items (Alice, tarif aleatoire entre 1 et 51)'
INSERT INTO items (owner_id, titre, tarif_jour)
SELECT 1, 'Item de test ' || n, round((1 + random() * 50)::numeric, 2)
FROM generate_series(1, 200000) AS n;
ANALYZE items;

\echo '=== 1. Titre exact, SANS index'
EXPLAIN ANALYZE SELECT * FROM items WHERE titre = 'Item de test 123456';

CREATE INDEX items_titre_idx ON items (titre);
ANALYZE items;

\echo '=== 2. Titre exact, AVEC index sur titre'
EXPLAIN ANALYZE SELECT * FROM items WHERE titre = 'Item de test 123456';

\echo '=== (a) Titre qui SE TERMINE par 123456 (joker en tete)'
EXPLAIN ANALYZE SELECT * FROM items WHERE titre LIKE '%123456';

\echo '=== Bonus : titre qui COMMENCE par Item de test 12345 (joker en fin)'
EXPLAIN ANALYZE SELECT * FROM items WHERE titre LIKE 'Item de test 12345%';

CREATE INDEX items_disponible_idx ON items (disponible);
ANALYZE items;

\echo '=== (b) Combien de lignes par valeur de disponible ?'
SELECT disponible, count(*) FROM items GROUP BY disponible ORDER BY disponible;

\echo '=== (b) disponible = TRUE, avec index sur disponible'
EXPLAIN ANALYZE SELECT * FROM items WHERE disponible = TRUE;

\echo '=== (b) disponible = FALSE, avec le meme index'
EXPLAIN ANALYZE SELECT * FROM items WHERE disponible = FALSE;

\echo '=== Bonus (suite) : index text_pattern_ops, compatible avec LIKE prefixe en collation en_US'
CREATE INDEX items_titre_pattern_idx ON items (titre text_pattern_ops);
ANALYZE items;
EXPLAIN ANALYZE SELECT * FROM items WHERE titre LIKE 'Item de test 12345%';
