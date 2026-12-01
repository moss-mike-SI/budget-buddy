# Changes to Requirements and Scope since Phase II

This file records where the Phase III implementation differs from the Phase II proposal.

| # | Area | Phase II plan | What we did and why |
|---|---|---|---|
| 1 | Login identifier (NF1) | "Usernames are stored in plain text" | Accounts use the **email address** as the username, matching UC-001 ("User enters Email and password"). Emails are stored in plain text and lower-cased so they are unique regardless of case. Passwords are hashed with **bcrypt**. |
| 2 | Transaction types and categories (F5, F9) | 5 predefined categories | Expenses use the 5 categories. Income transactions get their own `income` category so they don't distort category spending. The API rejects mismatched combinations, such as income tagged as food. |
| 3 | Logout and idle timeout (F14, UC-003) | Logout button plus an idle time limit | Sessions are JWTs that expire after `BB_ACCESS_TOKEN_EXPIRE_MINUTES` (default 30). Logout adds the token's id to a revoked-tokens table, so the token stops working right away. The frontend sends the user back to login whenever the API returns 401. A browser-side *inactivity* timer (resetting on user activity) could be added later. |
| 4 | Duplicate-transaction warning (UC-004 alternative flow) | Warn when a new transaction looks like an existing one | A transaction with the same **date, amount and category** as one the user already has returns `409 possible_duplicate` with the existing transaction. The UI shows it with **Add anyway** (resends with `?allow_duplicate=true`) or **Cancel** (keeps the form filled in). Other users' transactions are never treated as duplicates. |
| 5 | Delete confirmation (UC-006) | System prompts "are you sure?" | Done in the frontend with a confirmation dialog. The API delete is direct and final. |
| 6 | Budget scope (F10) | Monthly budgets | Budgets are set **per category per month**. Saving a budget for a category/month that already has one updates it, which covers "edit". The dashboard also shows the total of all budgets. |
| 7 | Calculation errors (UC-009 step 3) | Report calculation errors to the user | Using `Decimal`/`NUMERIC(12,2)` everywhere (NF5) avoids floating-point errors entirely. Invalid input is rejected with a clear message (NF3) before it reaches the calculations. |
| 8 | Database migrations | Not specified | Tables are created automatically on startup with `create_all`. Alembic migrations are future work, needed once the schema has to change while real data exists. |
| 9 | Deployment platform | "Selected later" | We chose **Docker images on GitHub Container Registry** as the release artifact and **Render** for hosting (free tier, automatic HTTPS for NF2). CI publishes the images automatically. Hosted deployment runs once the Render deploy hooks are added as repository secrets. |
| 10 | Optional features | Custom categories, charts, filtering, search, export | Not implemented. Only filtering by month is included, because UC-008 needs it. |
