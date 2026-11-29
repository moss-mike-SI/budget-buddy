"""API/integration tests for budgets and the dashboard (F10-F12, UC-007..UC-009)."""

from datetime import date

from tests.conftest import register_and_login


def set_budget(client, headers, category="food", amount="200.00", month="2026-11"):
    return client.put(
        "/api/budgets",
        json={"month": month, "category": category, "amount": amount},
        headers=headers,
    )


def test_set_budget_creates_then_updates(client, auth_headers):
    first = set_budget(client, auth_headers)
    assert first.status_code == 200
    second = set_budget(client, auth_headers, amount="250.00")
    assert second.json()["id"] == first.json()["id"]
    assert second.json()["amount"] == "250.00"
    listed = client.get("/api/budgets?month=2026-11", headers=auth_headers).json()
    assert len(listed) == 1


def test_budget_rejects_income_category(client, auth_headers):
    assert set_budget(client, auth_headers, category="income").status_code == 422


def test_budget_rejects_bad_month_and_amount(client, auth_headers):
    assert set_budget(client, auth_headers, month="2026-1").status_code == 422
    assert set_budget(client, auth_headers, amount="-1").status_code == 422


def test_remove_budget(client, auth_headers):
    budget_id = set_budget(client, auth_headers).json()["id"]
    assert client.delete(f"/api/budgets/{budget_id}", headers=auth_headers).status_code == 204
    assert client.get("/api/budgets?month=2026-11", headers=auth_headers).json() == []
    assert client.delete(f"/api/budgets/{budget_id}", headers=auth_headers).status_code == 404


def test_budgets_are_per_user(client, auth_headers):
    budget_id = set_budget(client, auth_headers).json()["id"]
    other = register_and_login(client, email="other@example.com")
    assert client.get("/api/budgets?month=2026-11", headers=other).json() == []
    assert client.delete(f"/api/budgets/{budget_id}", headers=other).status_code == 404


def test_dashboard_empty_month_is_zeros(client, auth_headers):
    resp = client.get("/api/dashboard?month=2026-01", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_income"] == "0.00"
    assert body["total_expenses"] == "0.00"
    assert body["categories"] == []
    assert body["transaction_count"] == 0


def test_dashboard_defaults_to_current_month(client, auth_headers):
    body = client.get("/api/dashboard", headers=auth_headers).json()
    today = date.today()
    assert body["month"] == f"{today.year:04d}-{today.month:02d}"


def test_dashboard_requires_auth(client):
    assert client.get("/api/dashboard").status_code == 401
