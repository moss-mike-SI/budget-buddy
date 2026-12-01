-- Budget Buddy sample data: one demo account with three months of activity.
--   Login: demo@budgetbuddy.app / Demo1234
--   September 2026: all categories within budget
--   October 2026:   over the entertainment budget
--   November 2026:  over the food budget
--
-- Load after schema.sql (or after the API has created the tables):
--   psql "$DATABASE_URL" -f backend/db/sample_data.sql
-- Generated from backend/app/sample_data.py; `python -m app.seed` loads the same data.

BEGIN;

DELETE FROM users WHERE email = 'demo@budgetbuddy.app';  -- cascades to budgets and transactions

INSERT INTO users (email, password_hash, created_at)
VALUES ('demo@budgetbuddy.app', '$2b$12$CBa7CZiGSfGXmbtZHbFlAuXx9KuEb3ZoAss.JLDmsvSKIMxYm2q6W', NOW());

INSERT INTO budgets (user_id, month, category, amount) VALUES
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-09', 'FOOD', 400.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-09', 'HOUSING', 1200.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-09', 'TRANSPORTATION', 150.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-09', 'ENTERTAINMENT', 100.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-09', 'UTILITIES', 180.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-10', 'FOOD', 400.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-10', 'HOUSING', 1200.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-10', 'TRANSPORTATION', 150.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-10', 'ENTERTAINMENT', 100.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-10', 'UTILITIES', 180.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-11', 'FOOD', 400.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-11', 'HOUSING', 1200.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-11', 'TRANSPORTATION', 150.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-11', 'ENTERTAINMENT', 100.00),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), '2026-11', 'UTILITIES', 180.00);

INSERT INTO transactions (user_id, type, category, amount, description, date, created_at) VALUES
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'INCOME', 'INCOME', 2800.00, 'Paycheck', '2026-09-01', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'HOUSING', 1200.00, 'Rent', '2026-09-01', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 86.42, 'Groceries', '2026-09-04', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'TRANSPORTATION', 45.10, 'Gas', '2026-09-06', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'UTILITIES', 92.37, 'Electric bill', '2026-09-10', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 23.45, 'Lunch', '2026-09-12', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'ENTERTAINMENT', 15.99, 'Streaming subscription', '2026-09-15', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'INCOME', 'INCOME', 2800.00, 'Paycheck', '2026-09-15', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 112.80, 'Groceries', '2026-09-19', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'UTILITIES', 65.00, 'Internet', '2026-09-21', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'TRANSPORTATION', 38.75, 'Gas', '2026-09-24', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'ENTERTAINMENT', 42.00, 'Movie night', '2026-09-27', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'INCOME', 'INCOME', 2800.00, 'Paycheck', '2026-10-01', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'HOUSING', 1200.00, 'Rent', '2026-10-01', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 94.18, 'Groceries', '2026-10-03', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'ENTERTAINMENT', 89.00, 'Concert tickets', '2026-10-08', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'UTILITIES', 88.12, 'Electric bill', '2026-10-10', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'TRANSPORTATION', 52.30, 'Gas', '2026-10-11', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'INCOME', 'INCOME', 2800.00, 'Paycheck', '2026-10-15', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'ENTERTAINMENT', 15.99, 'Streaming subscription', '2026-10-15', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 131.55, 'Groceries', '2026-10-18', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'UTILITIES', 65.00, 'Internet', '2026-10-21', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'ENTERTAINMENT', 34.50, 'Bowling', '2026-10-25', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 27.90, 'Takeout', '2026-10-30', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'INCOME', 'INCOME', 2800.00, 'Paycheck', '2026-11-01', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'HOUSING', 1200.00, 'Rent', '2026-11-01', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 103.27, 'Groceries', '2026-11-02', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 23.45, 'Lunch', '2026-11-05', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'TRANSPORTATION', 47.60, 'Gas', '2026-11-07', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'UTILITIES', 101.44, 'Electric bill', '2026-11-10', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'INCOME', 'INCOME', 2800.00, 'Paycheck', '2026-11-15', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'ENTERTAINMENT', 15.99, 'Streaming subscription', '2026-11-15', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 156.32, 'Groceries', '2026-11-16', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'UTILITIES', 65.00, 'Internet', '2026-11-21', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'FOOD', 184.60, 'Thanksgiving groceries', '2026-11-25', NOW()),
  ((SELECT id FROM users WHERE email = 'demo@budgetbuddy.app'), 'EXPENSE', 'TRANSPORTATION', 41.20, 'Gas', '2026-11-27', NOW());

COMMIT;
