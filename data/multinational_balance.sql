-- =============================================================================
-- multinational_balance.sql
-- Schema migrations for data/multinational_balance.sqlite3
-- Meridian Table Foods (fictitious) - FY2025 close and consolidation benchmark v1
--
-- Engine : SQLite >= 3.37 (STRICT tables). Applied by benchmark/migrate.py
--          (Python 3.15, standard-library sqlite3), in ascending version order.
-- Format : each migration has an "up" block and a "down" block, opened by
--            -- migrate:up   <version> <name>
--            -- migrate:down <version> <name>
--          Applied versions are recorded in schema_migrations with a SHA-256
--          checksum of the "up" block; editing an applied migration is refused.
-- Rules  : every numeric column is REAL (no INTEGER columns); identifiers,
--          ISO dates (YYYY-MM-DD), ISO 4217 currencies and Y/N flags are TEXT.
--          Ledger amounts: debit positive, credit negative.
-- =============================================================================

-- migrate:up 0001 create_reference_tables
CREATE TABLE data_entities (
  entity_id           TEXT PRIMARY KEY,
  entity_name         TEXT NOT NULL,
  country_code        TEXT NOT NULL,
  functional_currency TEXT NOT NULL,
  parent_entity_id    TEXT REFERENCES data_entities(entity_id),
  ownership_pct       REAL NOT NULL CHECK (ownership_pct > 0 AND ownership_pct <= 1),
  formation_date      TEXT NOT NULL
) STRICT;

CREATE TABLE data_chart_of_accounts (
  account_id      TEXT PRIMARY KEY,
  account_name    TEXT NOT NULL UNIQUE,
  account_type    TEXT NOT NULL CHECK (account_type IN ('ASSET','LIABILITY','EQUITY','REVENUE','EXPENSE')),
  statement       TEXT NOT NULL CHECK (statement IN ('BS','IS')),
  is_intercompany TEXT NOT NULL CHECK (is_intercompany IN ('Y','N'))
) STRICT;

-- migrate:down 0001 create_reference_tables
DROP TABLE data_chart_of_accounts;
DROP TABLE data_entities;

-- migrate:up 0002 create_ledger_tables
CREATE TABLE data_trial_balances (
  entity_id  TEXT NOT NULL REFERENCES data_entities(entity_id),
  period_end TEXT NOT NULL,
  tb_stage   TEXT NOT NULL CHECK (tb_stage IN ('POST_CLOSING','PRE_CLOSING')),
  account_id TEXT NOT NULL REFERENCES data_chart_of_accounts(account_id),
  currency   TEXT NOT NULL,
  amount_lc  REAL NOT NULL,
  PRIMARY KEY (entity_id, period_end, account_id)
) STRICT;

CREATE TABLE data_fx_rates (
  currency     TEXT NOT NULL,
  rate_type    TEXT NOT NULL CHECK (rate_type IN ('CLOSING','AVERAGE','SPOT')),
  rate_date    TEXT NOT NULL,
  period_start TEXT,
  usd_per_unit REAL NOT NULL CHECK (usd_per_unit > 0),
  PRIMARY KEY (currency, rate_type, rate_date),
  CHECK ((rate_type = 'AVERAGE') = (period_start IS NOT NULL))
) STRICT;

CREATE TABLE data_opening_translated_equity (
  entity_id  TEXT NOT NULL REFERENCES data_entities(entity_id),
  as_of      TEXT NOT NULL,
  component  TEXT NOT NULL CHECK (component IN ('SHARE_CAPITAL','RETAINED_EARNINGS','CTA')),
  amount_usd REAL NOT NULL,
  PRIMARY KEY (entity_id, as_of, component)
) STRICT;

-- migrate:down 0002 create_ledger_tables
DROP TABLE data_opening_translated_equity;
DROP TABLE data_fx_rates;
DROP TABLE data_trial_balances;

-- migrate:up 0003 create_subledger_tables
CREATE TABLE data_equity_events (
  event_id               TEXT PRIMARY KEY,
  entity_id              TEXT NOT NULL REFERENCES data_entities(entity_id),
  event_type             TEXT NOT NULL CHECK (event_type IN ('DIVIDEND','CAPITAL_CONTRIBUTION')),
  event_date             TEXT NOT NULL,
  counterparty_entity_id TEXT REFERENCES data_entities(entity_id),
  currency               TEXT NOT NULL,
  amount                 REAL NOT NULL CHECK (amount > 0)
) STRICT;

CREATE TABLE data_intercompany_balances (
  as_of                 TEXT NOT NULL,
  creditor_entity_id    TEXT NOT NULL REFERENCES data_entities(entity_id),
  debtor_entity_id      TEXT NOT NULL REFERENCES data_entities(entity_id),
  instrument            TEXT NOT NULL CHECK (instrument IN ('LOAN','TRADE')),
  denomination_currency TEXT NOT NULL,
  amount                REAL NOT NULL CHECK (amount >= 0),
  maturity_date         TEXT,
  PRIMARY KEY (as_of, creditor_entity_id, debtor_entity_id, instrument)
) STRICT;

CREATE TABLE data_intercompany_transactions (
  transaction_id        TEXT PRIMARY KEY,
  period_start          TEXT NOT NULL,
  period_end            TEXT NOT NULL,
  seller_entity_id      TEXT NOT NULL REFERENCES data_entities(entity_id),
  buyer_entity_id       TEXT NOT NULL REFERENCES data_entities(entity_id),
  transaction_type      TEXT NOT NULL CHECK (transaction_type IN ('SALE_OF_GOODS','INTEREST')),
  denomination_currency TEXT NOT NULL,
  amount                REAL NOT NULL CHECK (amount > 0)
) STRICT;

CREATE TABLE data_ppe_rollforward_lc (
  entity_id    TEXT NOT NULL REFERENCES data_entities(entity_id),
  period_start TEXT NOT NULL,
  period_end   TEXT NOT NULL,
  component    TEXT NOT NULL CHECK (component IN ('GROSS','ACCUMULATED_DEPRECIATION')),
  movement     TEXT NOT NULL CHECK (movement IN ('OPENING','ADDITIONS','DEPRECIATION','DISPOSALS','CLOSING')),
  currency     TEXT NOT NULL,
  amount_lc    REAL NOT NULL,
  PRIMARY KEY (entity_id, period_end, component, movement)
) STRICT;

-- migrate:down 0003 create_subledger_tables
DROP TABLE data_ppe_rollforward_lc;
DROP TABLE data_intercompany_transactions;
DROP TABLE data_intercompany_balances;
DROP TABLE data_equity_events;

-- migrate:up 0004 create_control_views
CREATE VIEW v_trial_balance_totals AS
SELECT entity_id,
       period_end,
       tb_stage,
       COUNT(*)       AS line_count,
       SUM(amount_lc) AS total_lc
FROM data_trial_balances
GROUP BY entity_id, period_end, tb_stage;

-- migrate:down 0004 create_control_views
DROP VIEW v_trial_balance_totals;
