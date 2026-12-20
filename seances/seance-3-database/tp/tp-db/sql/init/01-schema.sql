-- TP séance 3 — étape 1 : schéma GearShare (users, items, reservations)
-- Joué automatiquement au premier démarrage du conteneur (volume vide).

CREATE TABLE users (
    id            BIGSERIAL    NOT NULL,
    email         VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    display_name  VARCHAR(80)  NOT NULL,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now(),
    CONSTRAINT users_pk           PRIMARY KEY (id),
    CONSTRAINT users_email_unique UNIQUE (email)
);

CREATE TABLE items (
    id          BIGSERIAL     NOT NULL,
    owner_id    BIGINT        NOT NULL,
    titre       VARCHAR(120)  NOT NULL,
    description TEXT,
    tarif_jour  NUMERIC(8, 2) NOT NULL,          -- montant exact : jamais de FLOAT pour de l'argent
    disponible  BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ   NOT NULL DEFAULT now(),
    CONSTRAINT items_pk                  PRIMARY KEY (id),
    CONSTRAINT items_owner_fk            FOREIGN KEY (owner_id) REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT items_tarif_jour_positif  CHECK (tarif_jour > 0)
);

CREATE TABLE reservations (
    id          BIGSERIAL   NOT NULL,
    item_id     BIGINT      NOT NULL,
    borrower_id BIGINT      NOT NULL,
    date_debut  DATE        NOT NULL,
    date_fin    DATE        NOT NULL,
    statut      VARCHAR(20) NOT NULL DEFAULT 'active',
    CONSTRAINT reservations_pk               PRIMARY KEY (id),
    CONSTRAINT reservations_item_fk          FOREIGN KEY (item_id) REFERENCES items (id) ON DELETE CASCADE,
    -- Aucun ON DELETE précisé par le cahier des charges : comportement par défaut (NO ACTION).
    CONSTRAINT reservations_borrower_fk      FOREIGN KEY (borrower_id) REFERENCES users (id),
    CONSTRAINT reservations_statut_valide    CHECK (statut IN ('active', 'annulee', 'terminee')),
    CONSTRAINT reservations_dates_coherentes CHECK (date_fin > date_debut)
);
