-- TP séance 3 — étape 2 : données de référence (les id générés doivent être 1, 2, 3...).

INSERT INTO users (email, password_hash, display_name) VALUES
    ('alice@esiee.fr', 'hash-factice-alice', 'Alice'),
    ('bob@esiee.fr',   'hash-factice-bob',   'Bob'),
    ('chloe@esiee.fr', 'hash-factice-chloe', 'Chloé');

INSERT INTO items (owner_id, titre, description, tarif_jour) VALUES
    (1, 'Vélo de ville',  'Cadre alu, panier avant', 8.50),
    (1, 'Perceuse',       'Avec jeu de mèches',      5.00),
    (2, 'Tente 2 places', NULL,                      12.00),
    (2, 'Appareil photo', 'Reflex + objectif 50mm',  20.00);

INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin, statut) VALUES
    (1, 2, '2026-09-01', '2026-09-05', 'terminee'),  -- Vélo de ville, emprunté par Bob
    (3, 1, '2026-09-10', '2026-09-12', 'active'),    -- Tente 2 places, empruntée par Alice
    (4, 3, '2026-09-15', '2026-09-20', 'active');    -- Appareil photo, emprunté par Chloé
