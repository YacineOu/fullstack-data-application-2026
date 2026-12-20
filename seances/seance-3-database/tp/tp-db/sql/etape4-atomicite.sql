-- TP séance 3 — étape 4 : atomicité. Une seule transaction, avec une erreur au milieu.

BEGIN;
-- 1. réservation valide du Vélo de ville par Chloé, du 1er au 4 novembre 2026
INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin) VALUES (1, 3, '2026-11-01', '2026-11-04');
-- 2. le vélo devient indisponible
UPDATE items SET disponible = FALSE WHERE id = 1;
-- 3. réservation qui échoue volontairement (emprunteur inexistant)
INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin) VALUES (1, 999, '2026-11-10', '2026-11-12');
-- (une autre commande entre l'erreur et la validation)
SELECT titre, disponible FROM items WHERE id = 1;
-- 4. validation
COMMIT;

-- Vérifications
SELECT count(*) AS reservations_novembre FROM reservations WHERE date_debut = '2026-11-01';
SELECT titre, disponible FROM items WHERE id = 1;
