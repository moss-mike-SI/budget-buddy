-- Budget Buddy database schema (PostgreSQL 16)
--
-- The API also creates these tables automatically on startup (SQLAlchemy
-- create_all), so running this file is optional. Use it to set up a database
-- by hand or to review the data model:
--   psql "$DATABASE_URL" -f backend/db/schema.sql
--
-- Money columns are NUMERIC(12,2), never floating point (NF5).
-- Enum labels are stored as the uppercase member names used by the ORM.

CREATE TYPE transaction_type AS ENUM ('INCOME', 'EXPENSE');
CREATE TYPE category AS ENUM ('FOOD', 'HOUSING', 'TRANSPORTATION', 'ENTERTAINMENT', 'UTILITIES', 'INCOME');

CREATE TABLE revoked_tokens (
	jti VARCHAR(64) NOT NULL,
	revoked_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (jti)
);

CREATE TABLE users (
	id SERIAL NOT NULL,
	email VARCHAR(255) NOT NULL,
	password_hash VARCHAR(255) NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_users_email ON users (email);

CREATE TABLE budgets (
	id SERIAL NOT NULL,
	user_id INTEGER NOT NULL,
	month VARCHAR(7) NOT NULL,
	category category NOT NULL,
	amount NUMERIC(12, 2) NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_budget UNIQUE (user_id, month, category),
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX ix_budgets_month ON budgets (month);

CREATE INDEX ix_budgets_user_id ON budgets (user_id);

CREATE TABLE transactions (
	id SERIAL NOT NULL,
	user_id INTEGER NOT NULL,
	type transaction_type NOT NULL,
	category category NOT NULL,
	amount NUMERIC(12, 2) NOT NULL,
	description VARCHAR(255) NOT NULL,
	date DATE NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX ix_transactions_date ON transactions (date);

CREATE INDEX ix_transactions_user_id ON transactions (user_id);
