-- TP séance 3 — étape 2 : essayer délibérément de casser la base.
-- Chaque instruction DOIT échouer. Le message obtenu est noté en commentaire.

\echo '--- 1. email deja utilise'
INSERT INTO users (email, password_hash, display_name) VALUES ('alice@esiee.fr', 'x', 'Alice bis');

\echo '--- 2. proprietaire inexistant'
INSERT INTO items (owner_id, titre, tarif_jour) VALUES (999, 'Item orphelin', 5.00);

\echo '--- 3. tarif negatif'
INSERT INTO items (owner_id, titre, tarif_jour) VALUES (1, 'Item gratuit', -3.00);

\echo '--- 4. fin avant debut'
INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin) VALUES (1, 3, '2026-10-05', '2026-10-01');

\echo '--- 5. statut inconnu'
INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin, statut) VALUES (1, 3, '2026-10-01', '2026-10-05', 'en_attente_peut_etre');

\echo '--- 6. supprimer Bob (FK borrower sans ON DELETE)'
SELECT count(*) AS items_de_bob FROM items WHERE owner_id = 2;
DELETE FROM users WHERE id = 2;
SELECT count(*) AS items_de_bob_apres FROM items WHERE owner_id = 2;
SELECT count(*) AS reservations_apres FROM reservations;

\echo '--- 7. meme chose avec ON DELETE CASCADE sur borrower_id'
ALTER TABLE reservations DROP CONSTRAINT reservations_borrower_fk;
ALTER TABLE reservations ADD CONSTRAINT reservations_borrower_fk
    FOREIGN KEY (borrower_id) REFERENCES users (id) ON DELETE CASCADE;
DELETE FROM users WHERE id = 2;
SELECT count(*) AS items_de_bob_apres_cascade FROM items WHERE owner_id = 2;
SELECT * FROM reservations;

-- ============================================================================
-- Résultats obtenus (PostgreSQL 16)
-- ----------------------------------------------------------------------------
-- 1. ERROR: duplicate key value violates unique constraint "users_email_unique"
--    DETAIL: Key (email)=(alice@esiee.fr) already exists.
-- 2. ERROR: insert or update on table "items" violates foreign key constraint "items_owner_fk"
--    DETAIL: Key (owner_id)=(999) is not present in table "users".
-- 3. ERROR: new row for relation "items" violates check constraint "items_tarif_jour_positif"
-- 4. ERROR: new row for relation "reservations" violates check constraint "reservations_dates_coherentes"
-- 5. ERROR: new row for relation "reservations" violates check constraint "reservations_statut_valide"
--
--    Noms à intercepter en Python (séance 4) pour renvoyer un 409/422 propre au lieu d'un 500 :
--    users_email_unique, items_owner_fk, items_tarif_jour_positif,
--    reservations_dates_coherentes, reservations_statut_valide, reservations_borrower_fk.
--
-- 6. Bob possède 2 items. DELETE refusé :
--    ERROR: update or delete on table "users" violates foreign key constraint
--           "reservations_borrower_fk" on table "reservations"
--    DETAIL: Key (id)=(2) is still referenced from table "reservations".
--    Bob a emprunté le Vélo d'Alice (réservation 1) : la FK sans ON DELETE bloque.
--    La suppression est annulée EN ENTIER : Bob a toujours ses 2 items, les 3 réservations
--    existent toujours (une instruction est atomique, même avec ON DELETE CASCADE sur items).
--
-- 7. Avec ON DELETE CASCADE sur borrower_id, DELETE 1 réussit et efface 2 items + 3 réservations :
--    - réservation 1 (Vélo d'Alice, emprunté par Bob) : perdue par ALICE (historique de prêt
--      de son vélo), via reservations_borrower_fk (Bob était l'emprunteur) ;
--    - réservation 2 (Tente de Bob, empruntée par Alice) : perdue par ALICE (son emprunt),
--      via items_owner_fk (la tente disparaît) puis reservations_item_fk ;
--    - réservation 3 (Appareil photo de Bob, emprunté par Chloé) : perdue par CHLOÉ,
--      via items_owner_fk puis reservations_item_fk.
--    Supprimer UN compte a effacé l'historique de DEUX autres utilisateurs.
--
-- Remarque : les INSERT refusés consomment quand même une valeur de séquence (les id 4, 5, 6
-- apparaissent dans les messages) : une séquence ne garantit pas des id sans trou.
-- ============================================================================
