-- TP séance 3 — étape 6 : prouver que le schéma v2 protège les règles métier.
-- Base : 01-schema + 02-seed + 03-schema-v2. Les instructions marquées DOIT ÉCHOUER échouent toutes.

\echo '--- Donnees valides de depart : un avis sur la reservation 1 (terminee), deux tags'
INSERT INTO avis (reservation_id, note, commentaire) VALUES (1, 5, 'Vélo impeccable');
INSERT INTO tags (libelle) VALUES ('velo'), ('sport');
INSERT INTO item_tags (item_id, tag_id) VALUES (1, 1), (1, 2);

\echo '--- 1. DOIT ECHOUER : note a 6'
INSERT INTO avis (reservation_id, note) VALUES (2, 6);

\echo '--- 2. DOIT ECHOUER : deuxieme avis sur la meme reservation'
INSERT INTO avis (reservation_id, note) VALUES (1, 3);

\echo '--- 3. DOIT ECHOUER : deux tags de meme libelle'
INSERT INTO tags (libelle) VALUES ('velo');

\echo '--- 4. DOIT ECHOUER : avis sur une reservation inexistante'
INSERT INTO avis (reservation_id, note) VALUES (999, 4);

\echo '--- 5. DOIT ECHOUER : tag avec majuscules'
INSERT INTO tags (libelle) VALUES ('Velo');

\echo '--- 6. DOIT ECHOUER : le meme tag deux fois sur le meme materiel'
INSERT INTO item_tags (item_id, tag_id) VALUES (1, 1);

\echo '--- 7. DOIT ECHOUER : reservation active qui chevauche une autre (Tente, 10-12 sept.)'
INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin) VALUES (3, 3, '2026-09-11', '2026-09-14');

\echo '--- 8. DOIT ECHOUER : supprimer Bob (il a du materiel et des emprunts)'
DELETE FROM users WHERE id = 2;

\echo '--- 9. DOIT REUSSIR : reservation qui commence le jour du retour (intervalle [debut, fin) )'
INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin) VALUES (3, 3, '2026-09-12', '2026-09-14');

\echo '--- 10. DOIT REUSSIR : apres annulation, le creneau se libere'
UPDATE reservations SET statut = 'annulee' WHERE id = 2;
INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin) VALUES (3, 1, '2026-09-10', '2026-09-12');
