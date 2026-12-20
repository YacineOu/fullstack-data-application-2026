-- TP séance 3 — étape 4 : isolation, SESSION B (à lancer en même temps que la session A)
SELECT pg_sleep(3);
\echo '[B] t=3s  A a modifie le tarif SANS valider : que voit B ?'
SELECT 'B' AS session, tarif_jour FROM items WHERE id = 1;
SELECT pg_sleep(4);
\echo '[B] t=7s  A a annule (ROLLBACK) : que voit B ?'
SELECT 'B' AS session, tarif_jour FROM items WHERE id = 1;
SELECT pg_sleep(4);
\echo '[B] t=11s A a re-modifie SANS valider : que voit B ?'
SELECT 'B' AS session, tarif_jour FROM items WHERE id = 1;
SELECT pg_sleep(6);
\echo '[B] t=17s A a valide (COMMIT) : que voit B ?'
SELECT 'B' AS session, tarif_jour FROM items WHERE id = 1;
