-- TP séance 3 — étape 4 : isolation, SESSION A (à lancer en même temps que la session B)
\echo '[A] t=0s  BEGIN, tarif du Velo de ville -> 99.00, relecture'
BEGIN;
UPDATE items SET tarif_jour = 99.00 WHERE id = 1;
SELECT 'A' AS session, tarif_jour FROM items WHERE id = 1;
SELECT pg_sleep(6);
\echo '[A] t=6s  ROLLBACK, relecture'
ROLLBACK;
SELECT 'A' AS session, tarif_jour FROM items WHERE id = 1;
SELECT pg_sleep(2);
\echo '[A] t=8s  BEGIN, tarif -> 99.00 a nouveau'
BEGIN;
UPDATE items SET tarif_jour = 99.00 WHERE id = 1;
SELECT 'A' AS session, tarif_jour FROM items WHERE id = 1;
SELECT pg_sleep(6);
\echo '[A] t=14s COMMIT, relecture'
COMMIT;
SELECT 'A' AS session, tarif_jour FROM items WHERE id = 1;
SELECT pg_sleep(6);
\echo '[A] t=20s remise du tarif a 8.50'
UPDATE items SET tarif_jour = 8.50 WHERE id = 1;
