-- Finance Super App — SQL Server schema
-- Optional: the FastAPI app auto-creates these tables on startup via SQLAlchemy.
-- Use this script if you prefer to provision the schema manually / via a DBA pipeline.

IF DB_ID('financedb') IS NULL
BEGIN
    CREATE DATABASE financedb;
END
GO

USE financedb;
GO

IF OBJECT_ID('dbo.users', 'U') IS NULL
CREATE TABLE dbo.users (
    id              VARCHAR(36)     NOT NULL PRIMARY KEY,
    email           VARCHAR(255)    NOT NULL UNIQUE,
    full_name       VARCHAR(255)    NOT NULL,
    hashed_password VARCHAR(255)    NOT NULL,
    is_active       BIT             NOT NULL DEFAULT 1,
    created_at      DATETIME2       NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

IF OBJECT_ID('dbo.family_members', 'U') IS NULL
CREATE TABLE dbo.family_members (
    id                  VARCHAR(36)   NOT NULL PRIMARY KEY,
    user_id             VARCHAR(36)   NOT NULL REFERENCES dbo.users(id) ON DELETE CASCADE,
    name                VARCHAR(255)  NOT NULL,
    relationship_type   VARCHAR(16)   NOT NULL DEFAULT 'other',
    created_at          DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT uq_family_member_name_per_user UNIQUE (user_id, name)
);
GO

IF OBJECT_ID('dbo.assets', 'U') IS NULL
CREATE TABLE dbo.assets (
    id          VARCHAR(36)   NOT NULL PRIMARY KEY,
    symbol      VARCHAR(64)   NOT NULL,
    name        VARCHAR(255)  NOT NULL,
    asset_type  VARCHAR(16)   NOT NULL DEFAULT 'stock',
    currency    VARCHAR(8)    NOT NULL DEFAULT 'USD',
    exchange    VARCHAR(64)   NULL,
    created_at  DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT uq_symbol_type UNIQUE (symbol, asset_type)
);
CREATE INDEX ix_assets_symbol ON dbo.assets(symbol);
GO

IF OBJECT_ID('dbo.holdings', 'U') IS NULL
CREATE TABLE dbo.holdings (
    id                VARCHAR(36)   NOT NULL PRIMARY KEY,
    family_member_id  VARCHAR(36)   NOT NULL REFERENCES dbo.family_members(id) ON DELETE CASCADE,
    asset_id          VARCHAR(36)   NOT NULL REFERENCES dbo.assets(id),
    quantity          FLOAT         NOT NULL DEFAULT 0,
    avg_cost          FLOAT         NULL,
    account_name      VARCHAR(255)  NULL,
    notes             VARCHAR(MAX)  NULL,
    created_at        DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME(),
    updated_at        DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

IF OBJECT_ID('dbo.price_cache', 'U') IS NULL
CREATE TABLE dbo.price_cache (
    id              VARCHAR(36)  NOT NULL PRIMARY KEY,
    asset_id        VARCHAR(36)  NOT NULL UNIQUE REFERENCES dbo.assets(id) ON DELETE CASCADE,
    price           FLOAT        NOT NULL DEFAULT 0,
    currency        VARCHAR(8)   NOT NULL DEFAULT 'USD',
    day_change_pct  FLOAT        NULL,
    updated_at      DATETIME2    NOT NULL DEFAULT SYSUTCDATETIME()
);
GO
