-- TP séance 3 — étape 3 : requêtes (résultats obtenus sur la base de 02-seed.sql)

-- 1. Items disponibles à moins de 10 €/jour, par tarif croissant.
SELECT titre, tarif_jour
FROM items
WHERE disponible AND tarif_jour < 10
ORDER BY tarif_jour;
-- Résultat :
--        titre     | tarif_jour 
--   ---------------+------------
--    Perceuse      |       5.00
--    Vélo de ville |       8.50
--   (2 rows)

-- 2. Items dont le titre contient « velo », insensible à la casse.
SELECT titre
FROM items
WHERE titre ILIKE '%velo%';
-- Résultat :
--    titre 
--   -------
--   (0 rows)
-- Piège : 0 ligne ! « Vélo » contient un é, et ILIKE ignore la casse mais PAS les accents
-- ('é' <> 'e'). Correction en 2bis (ou extension unaccent).

-- 2bis. Même recherche, insensible aux accents.
SELECT titre
FROM items
WHERE translate(lower(titre), 'àâäéèêëîïôöùûüç', 'aaaeeeeiioouuuc') LIKE '%velo%';
-- Résultat :
--        titre     
--   ---------------
--    Vélo de ville
--   (1 row)

-- 3. Chaque item avec le nom de son propriétaire.
SELECT i.titre, u.display_name AS proprietaire
FROM items i
JOIN users u ON u.id = i.owner_id
ORDER BY i.id;
-- Résultat :
--        titre      | proprietaire 
--   ----------------+--------------
--    Vélo de ville  | Alice
--    Perceuse       | Alice
--    Tente 2 places | Bob
--    Appareil photo | Bob
--   (4 rows)

-- 4. Nombre de réservations par item, y compris les items jamais réservés.
SELECT i.titre, COUNT(r.id) AS nb_reservations
FROM items i
LEFT JOIN reservations r ON r.item_id = i.id
GROUP BY i.id, i.titre
ORDER BY i.id;
-- Résultat :
--        titre      | nb_reservations 
--   ----------------+-----------------
--    Vélo de ville  |               1
--    Perceuse       |               0
--    Tente 2 places |               1
--    Appareil photo |               1
--   (4 rows)
-- LEFT JOIN pour garder la Perceuse, et COUNT(r.id) (pas COUNT(*), qui compterait 1 pour
-- la ligne NULL du LEFT JOIN).

-- 5. Par utilisateur ayant publié au moins un item : nb d'items et tarif moyen.
SELECT u.display_name, COUNT(i.id) AS nb_items, ROUND(AVG(i.tarif_jour), 2) AS tarif_moyen
FROM users u
JOIN items i ON i.owner_id = u.id
GROUP BY u.id, u.display_name
ORDER BY u.id;
-- Résultat :
--    display_name | nb_items | tarif_moyen 
--   --------------+----------+-------------
--    Alice        |        2 |        6.75
--    Bob          |        2 |       16.00
--   (2 rows)

-- 6. Réservations actives débutant après le 1er septembre 2026, avec matériel et emprunteur.
SELECT r.id, i.titre, u.display_name AS emprunteur, r.date_debut, r.date_fin
FROM reservations r
JOIN items i ON i.id = r.item_id
JOIN users u ON u.id = r.borrower_id
WHERE r.statut = 'active' AND r.date_debut > DATE '2026-09-01'
ORDER BY r.date_debut;
-- Résultat :
--    id |     titre      | emprunteur | date_debut |  date_fin  
--   ----+----------------+------------+------------+------------
--     2 | Tente 2 places | Alice      | 2026-09-10 | 2026-09-12
--     3 | Appareil photo | Chloé      | 2026-09-15 | 2026-09-20
--   (2 rows)

-- 7. Les 2 items les plus chers, en sautant le premier.
SELECT titre, tarif_jour
FROM items
ORDER BY tarif_jour DESC, id
LIMIT 2 OFFSET 1;
-- Résultat :
--        titre      | tarif_jour 
--   ----------------+------------
--    Tente 2 places |      12.00
--    Vélo de ville  |       8.50
--   (2 rows)

-- 8. Chiffre d'affaires potentiel de chaque réservation active (tarif × nombre de jours).
SELECT r.id, i.titre, r.date_fin - r.date_debut AS nb_jours,
       i.tarif_jour * (r.date_fin - r.date_debut) AS chiffre_affaires
FROM reservations r
JOIN items i ON i.id = r.item_id
WHERE r.statut = 'active'
ORDER BY r.id;
-- Résultat :
--    id |     titre      | nb_jours | chiffre_affaires 
--   ----+----------------+----------+------------------
--     2 | Tente 2 places |        2 |            24.00
--     3 | Appareil photo |        5 |           100.00
--   (2 rows)
-- date_fin - date_debut entre deux DATE donne un entier (nombre de jours).
