"""End-to-end system test of the main user workflow through the REST API.

Register -> log in -> set budgets -> add income/expenses -> view dashboard ->
edit / delete a transaction -> dashboard recalculates -> log out.
"""

from tests.conftest import DEFAULT_PASSWORD


def test_full_budgeting_workflow(client):
    # UC-001 / UC-002
    assert (
        client.post(
            "/api/auth/register", json={"email": "jane@example.com", "password": DEFAULT_PASSWORD}
        ).status_code
        == 201
    )
    token = client.post(
        "/api/auth/login", json={"email": "jane@example.com", "password": DEFAULT_PASSWORD}
    ).json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}

    # F10: budgets for November
    for category, amount in [("food", "300.00"), ("entertainment", "50.00")]:
        r = client.put(
            "/api/budgets",
            json={"month": "2026-11", "category": category, "amount": amount},
            headers=h,
        )
        assert r.status_code == 200

    # UC-004: add transactions
    def add(**t):
        r = client.post("/api/transactions", json=t, headers=h)
        assert r.status_code == 201, r.text
        return r.json()

    add(
        type="income",
        category="income",
        amount="3000.00",
        description="Paycheck",
        date="2026-11-01",
    )
    add(
        type="expense", category="food", amount="120.00", description="Groceries", date="2026-11-03"
    )
    movie = add(
        type="expense",
        category="entertainment",
        amount="65.00",
        description="Concert",
        date="2026-11-08",
    )
    add(type="expense", category="housing", amount="1200.00", description="Rent", date="2026-11-01")
    add(
        type="expense",
        category="food",
        amount="999.00",
        description="Other month",
        date="2026-10-20",
    )

    # UC-007 / UC-009 / F11: dashboard shows totals and the over-budget alert
    dash = client.get("/api/dashboard?month=2026-11", headers=h).json()
    assert dash["total_income"] == "3000.00"
    assert dash["total_expenses"] == "1385.00"
    assert dash["net"] == "1615.00"
    assert dash["transaction_count"] == 4
    cats = {c["category"]: c for c in dash["categories"]}
    assert cats["food"]["remaining"] == "180.00"
    assert cats["entertainment"]["over_budget"] is True
    assert dash["alerts"] == ["You are over your entertainment budget by $15.00."]

    # UC-005: editing the transaction automatically adjusts the budget picture
    r = client.put(f"/api/transactions/{movie['id']}", json={"amount": "40.00"}, headers=h)
    assert r.status_code == 200
    dash = client.get("/api/dashboard?month=2026-11", headers=h).json()
    assert dash["alerts"] == []
    assert {c["category"]: c for c in dash["categories"]}["entertainment"]["remaining"] == "10.00"

    # UC-006: deleting removes it from the dashboard
    assert client.delete(f"/api/transactions/{movie['id']}", headers=h).status_code == 204
    dash = client.get("/api/dashboard?month=2026-11", headers=h).json()
    assert dash["total_expenses"] == "1320.00"

    # UC-008: view a different month
    oct_dash = client.get("/api/dashboard?month=2026-10", headers=h).json()
    assert oct_dash["total_expenses"] == "999.00"

    # UC-003 / F14
    assert client.post("/api/auth/logout", headers=h).status_code == 204
    assert client.get("/api/dashboard", headers=h).status_code == 401


def test_health_endpoint(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
