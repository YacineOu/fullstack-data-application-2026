-- TP séance 3 — étape 6 : schéma v2 (avis, tags, non-chevauchement) + corrections issues de la review.
-- Joué après 01-schema.sql et 02-seed.sql au premier démarrage.

-- btree_gist : permet de combiner "=" sur un BIGINT et "&&" sur un intervalle dans une
-- contrainte EXCLUDE (sans elle, PostgreSQL refuse "item_id WITH =" dans un index GiST).
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- ---------------------------------------------------------------------------
-- Corrections du schéma v1 (voir REVIEW-schema.md)
-- ---------------------------------------------------------------------------

-- PostgreSQL n'indexe PAS automatiquement les clés étrangères.
CREATE INDEX items_owner_id_idx           ON items (owner_id);
CREATE INDEX reservations_item_id_idx     ON reservations (item_id);
CREATE INDEX reservations_borrower_id_idx ON reservations (borrower_id);

-- ON DELETE explicites et cohérents avec la décision de l'étape 2 : supprimer un compte ne doit
-- jamais effacer l'historique des AUTRES utilisateurs. Un compte qui a du matériel ou des
-- emprunts ne peut donc pas être supprimé physiquement (il sera désactivé/anonymisé par l'API).
ALTER TABLE items DROP CONSTRAINT items_owner_fk;
ALTER TABLE items ADD CONSTRAINT items_owner_fk
    FOREIGN KEY (owner_id) REFERENCES users (id) ON DELETE RESTRICT;

ALTER TABLE reservations DROP CONSTRAINT reservations_borrower_fk;
ALTER TABLE reservations ADD CONSTRAINT reservations_borrower_fk
    FOREIGN KEY (borrower_id) REFERENCES users (id) ON DELETE RESTRICT;

-- ---------------------------------------------------------------------------
-- Règles 1 et 2 : avis (note 1..5, commentaire optionnel, un seul avis par réservation)
-- ---------------------------------------------------------------------------
CREATE TABLE avis (
    id             BIGSERIAL   NOT NULL,
    reservation_id BIGINT      NOT NULL,
    note           SMALLINT    NOT NULL,
    commentaire    TEXT,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT avis_pk                 PRIMARY KEY (id),
    CONSTRAINT avis_reservation_fk     FOREIGN KEY (reservation_id) REFERENCES reservations (id) ON DELETE CASCADE,
    CONSTRAINT avis_reservation_unique UNIQUE (reservation_id),   -- un seul avis par réservation (crée aussi l'index de la FK)
    CONSTRAINT avis_note_bornee        CHECK (note BETWEEN 1 AND 5)
);
-- L'auteur de l'avis n'est pas stocké : c'est l'emprunteur de la réservation (reservations.borrower_id).
-- "Seulement après une réservation terminee" porte sur une autre table : un CHECK ne peut pas
-- le vérifier. Règle gérée dans la couche service de l'API (voir REVIEW-schema.md).

-- ---------------------------------------------------------------------------
-- Règle 3 : tags (plusieurs par matériel, libellé unique en minuscules)
-- ---------------------------------------------------------------------------
CREATE TABLE tags (
    id      BIGSERIAL   NOT NULL,
    libelle VARCHAR(50) NOT NULL,
    CONSTRAINT tags_pk                PRIMARY KEY (id),
    CONSTRAINT tags_libelle_unique    UNIQUE (libelle),
    CONSTRAINT tags_libelle_minuscule CHECK (libelle = lower(libelle)),   -- sinon 'Velo' et 'velo' coexisteraient
    CONSTRAINT tags_libelle_non_vide  CHECK (length(btrim(libelle)) > 0)
);

CREATE TABLE item_tags (
    item_id BIGINT NOT NULL,
    tag_id  BIGINT NOT NULL,
    CONSTRAINT item_tags_pk      PRIMARY KEY (item_id, tag_id),   -- un tag au plus une fois par matériel
    CONSTRAINT item_tags_item_fk FOREIGN KEY (item_id) REFERENCES items (id) ON DELETE CASCADE,
    CONSTRAINT item_tags_tag_fk  FOREIGN KEY (tag_id)  REFERENCES tags (id)  ON DELETE CASCADE
);
-- La clé primaire (item_id, tag_id) sert d'index pour item_id, mais pas pour tag_id seul.
CREATE INDEX item_tags_tag_id_idx ON item_tags (tag_id);

-- ---------------------------------------------------------------------------
-- Règle 4 : pas deux réservations ACTIVES qui se chevauchent sur le même matériel
-- ---------------------------------------------------------------------------
-- Intervalle [date_debut, date_fin) : la date de fin est exclue, donc un matériel rendu le 5
-- peut être réemprunté le 5. Les réservations annulées ou terminées ne bloquent rien.
ALTER TABLE reservations ADD CONSTRAINT reservations_pas_de_chevauchement
    EXCLUDE USING gist (
        item_id WITH =,
        daterange(date_debut, date_fin, '[)') WITH &&
    ) WHERE (statut = 'active');
