# Testing, Static Analysis and Traceability

## How to reproduce

```bash
cd backend  && ruff check . && ruff format --check . && pytest --cov
cd frontend && npm run lint && npm run coverage
```

CI runs the same commands on every pull request (see `.github/workflows/ci-cd.yml`). The backend tests run there against PostgreSQL 16. Each run's JUnit XML and coverage reports can be downloaded from the workflow run page under **Artifacts**.

## Latest results (captured in `docs/evidence/`)

| Suite | Tool | Result |
|---|---|---|
| Backend static analysis | Ruff 0.8 (pycodestyle, pyflakes, isort, bugbear, pyupgrade, **bandit security**, simplify, naming) | 0 findings |
| Backend tests | Pytest 8, PostgreSQL 16 | 68 passed, 96% line+branch coverage (gate: 85%) |
| Frontend static analysis | ESLint 9 (recommended, react, react-hooks) | 0 errors, 0 warnings (`--max-warnings 0`) |
| Frontend tests | Vitest 2 + Testing Library | 39 passed |

### Issues found by static analysis during development

Ruff and ESLint were part of the workflow from the start. Real findings they caught:

- **S105 (bandit, hardcoded password):** flagged `token_type = "bearer"`. We reviewed it, found it was a false positive (it's an OAuth2 token-type literal), and suppressed it inline with a justification. The placeholder `secret_key` default is ignored in `pyproject.toml`; production sets it from the environment.
- **UP042:** enums inherited from `(str, Enum)`; changed to `enum.StrEnum`.
- **I001:** unsorted imports; fixed.
- **Field/type name shadowing:** a `date: date | None` field shadowed the `datetime.date` type and crashed at import. The tests caught it, and we fixed it by importing `datetime as dt`.
- **react-refresh/only-export-components (ESLint):** `useAuth` was exported next to a component. We kept the hook beside its provider with a documented, line-level disable.

## Requirements → tests

| Requirement / Use case | Implementation | Tests |
|---|---|---|
| F1, UC-001 Register | `POST /api/auth/register` | `test_auth.py::test_register_*`, `pages.test.jsx` (AuthPage) |
| F2, UC-002 Login | `POST /api/auth/login` | `test_auth.py::test_login_success_returns_token` |
| F3 Reject invalid login | generic 401 message | `test_login_wrong_password_rejected`, `test_login_unknown_user_rejected`, AuthPage error test |
| F4, UC-004 Add transaction | `POST /api/transactions` | `test_add_and_view_transaction`, `TransactionForm.test.jsx` |
| UC-004 alt flow: duplicate warning | 409 `possible_duplicate` + `?allow_duplicate=true` | `test_duplicate_*` in `test_transactions.py`, duplicate-warning tests in `pages.test.jsx` |
| F5 Transaction type | `type` = income/expense | `test_add_income_transaction`, `test_income_must_use_income_category` |
| F6 View transactions | `GET /api/transactions` | `test_add_and_view_transaction`, `test_filter_by_month` |
| F7, UC-005 Edit | `PUT /api/transactions/{id}` | `test_edit_transaction`, `test_invalid_edit_leaves_transaction_unchanged` |
| F8, UC-006 Delete | `DELETE /api/transactions/{id}` + confirm dialog | `test_delete_transaction`, Transactions confirm/cancel tests |
| F9 Categories | `Category` enum | `test_add_rejects_invalid_data[category]` |
| F10 Budgets | `PUT/GET/DELETE /api/budgets` | `test_set_budget_creates_then_updates`, `test_remove_budget` |
| F11 Over-budget alert | `services/budget.py` | `test_over_budget_alert`, system workflow, Dashboard alert test |
| F12, UC-007, UC-008 Dashboard by month | `GET /api/dashboard?month=` | `test_budgets_dashboard.py`, `test_full_budgeting_workflow` |
| UC-009 Compute totals | `summarize_month()` | `test_budget_service.py` |
| F13 Persistence | SQLAlchemy models on PostgreSQL; `db/schema.sql`, `db/sample_data.sql` | all API tests in CI run on PostgreSQL; CI loads both SQL scripts; `test_seed.py` |
| F14, UC-003 Logout / expiry | token revocation + expiry | `test_logout_revokes_token`, `test_expired_token_rejected` |
| NF1 Hashed passwords | bcrypt | `test_password_is_hashed_not_plaintext` |
| NF2 HTTPS | Render-managed TLS | deployment config (`render.yaml`) |
| NF3 Clear errors | consistent `detail` messages, `errorMessage()` in UI | `api.test.js::errorMessage`, form error tests |
| NF5 Decimal money | `NUMERIC(12,2)`, `Decimal` | `test_decimal_precision_no_float_drift` |
| NF6 Two-person approval | branch protection + PR template | process |
| Data isolation between users | ownership checks | `test_users_cannot_see_or_modify_each_others_transactions`, `test_budgets_are_per_user` |
