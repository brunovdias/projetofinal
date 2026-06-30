-- =========================================
-- Onboarding App - Database Schema
-- =========================================

CREATE TABLE users (
    id_user         SERIAL PRIMARY KEY,
    username        VARCHAR(100) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    is_admin        BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE pedido_onboarding (
    id_pedido       SERIAL PRIMARY KEY,
    data_entrada    DATE NOT NULL DEFAULT CURRENT_DATE,
    estado_processo VARCHAR(50) NOT NULL DEFAULT 'pending',
        -- e.g. 'initialization', 'accounts_created', 'completed'
    prioridade      VARCHAR(20) NOT NULL DEFAULT 'normal'
        -- e.g. 'low', 'normal', 'high'
);

CREATE TABLE colaborador (
    id_colaborador  SERIAL PRIMARY KEY,
    nome            VARCHAR(150) NOT NULL,
    funcao          VARCHAR(100) NOT NULL,
    ativo           BOOLEAN NOT NULL DEFAULT TRUE,
    id_pedido       INTEGER NOT NULL UNIQUE
                        REFERENCES pedido_onboarding(id_pedido)
                        ON DELETE CASCADE
);

CREATE TABLE material_software (
    id_serie        SERIAL PRIMARY KEY,
    categoria       VARCHAR(100) NOT NULL,   -- 'hardware' / 'software'
    descricao       TEXT NOT NULL,
    estado_stock    VARCHAR(50) NOT NULL DEFAULT 'pending',
        -- e.g. 'completed', 'ongoing', 'pending'
    id_pedido       INTEGER NOT NULL
                        REFERENCES pedido_onboarding(id_pedido)
                        ON DELETE CASCADE
);

CREATE TABLE conta_sistema (
    id_conta        SERIAL PRIMARY KEY,
    plataforma      VARCHAR(100) NOT NULL,   -- 'VPN', 'EMAIL', 'Microsoft Account', etc.
    username        VARCHAR(150) NOT NULL,
    data_criacao    DATE,
    id_pedido       INTEGER NOT NULL
                        REFERENCES pedido_onboarding(id_pedido)
                        ON DELETE CASCADE
);

-- Indexes for the FK lookups the app will do constantly
CREATE INDEX idx_colaborador_pedido ON colaborador(id_pedido);
CREATE INDEX idx_material_pedido    ON material_software(id_pedido);
CREATE INDEX idx_conta_pedido       ON conta_sistema(id_pedido);
