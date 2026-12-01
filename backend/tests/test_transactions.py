"""API/integration tests for transactions (UC-004..UC-006, UC-008, F4-F9)."""

import pytest

from tests.conftest import register_and_login

FOOD = {
    "type": "expense",
    "category": "food",
    "amount": "23.45",
    "description": "Groceries",
    "date": "2026-11-05",
}


def create(client, headers, **overrides):
    resp = client.post("/api/transactions", json={**FOOD, **overrides}, headers=headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_requires_authentication(client):
    assert client.get("/api/transactions").status_code == 401
    assert client.post("/api/transactions", json=FOOD).status_code == 401


def test_add_and_view_transaction(client, auth_headers):
    created = create(client, auth_headers)
    assert created["amount"] == "23.45"
    assert created["category"] == "food"
    listed = client.get("/api/transactions", headers=auth_headers).json()
    assert [t["id"] for t in listed] == [created["id"]]


def test_add_income_transaction(client, auth_headers):
    created = create(client, auth_headers, type="income", category="income", amount="1500")
    assert created["type"] == "income"
    assert created["amount"] == "1500.00"


@pytest.mark.parametrize(
    "overrides",
    [
        {"amount": "0"},
        {"amount": "-5.00"},
        {"amount": "1.234"},
        {"category": "pets"},
        {"type": "transfer"},
        {"date": "not-a-date"},
    ],
)
def test_add_rejects_invalid_data(client, auth_headers, overrides):
    resp = client.post("/api/transactions", json={**FOOD, **overrides}, headers=auth_headers)
    assert resp.status_code == 422


def test_income_must_use_income_category(client, auth_headers):
    resp = client.post("/api/transactions", json={**FOOD, "type": "income"}, headers=auth_headers)
    assert resp.status_code == 422
    assert "income" in resp.json()["detail"]


def test_expense_cannot_use_income_category(client, auth_headers):
    resp = client.post(
        "/api/transactions", json={**FOOD, "category": "income"}, headers=auth_headers
    )
    assert resp.status_code == 422


def test_filter_by_month(client, auth_headers):
    nov = create(client, auth_headers, date="2026-11-30")
    create(client, auth_headers, date="2026-10-31")
    create(client, auth_headers, date="2026-12-01")
    listed = client.get("/api/transactions?month=2026-11", headers=auth_headers).json()
    assert [t["id"] for t in listed] == [nov["id"]]


def test_filter_rejects_bad_month(client, auth_headers):
    assert client.get("/api/transactions?month=2026-13", headers=auth_headers).status_code == 422


def test_edit_transaction(client, auth_headers):
    created = create(client, auth_headers)
    resp = client.put(
        f"/api/transactions/{created['id']}",
        json={"amount": "30.00", "category": "entertainment"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["amount"] == "30.00"
    assert resp.json()["category"] == "entertainment"
    assert resp.json()["description"] == "Groceries"


def test_invalid_edit_leaves_transaction_unchanged(client, auth_headers):
    """UC-005 alternative flow: invalid edits are not applied."""
    created = create(client, auth_headers)
    resp = client.put(
        f"/api/transactions/{created['id']}", json={"type": "income"}, headers=auth_headers
    )
    assert resp.status_code == 422
    fetched = client.get(f"/api/transactions/{created['id']}", headers=auth_headers).json()
    assert fetched == created


def test_delete_transaction(client, auth_headers):
    created = create(client, auth_headers)
    assert (
        client.delete(f"/api/transactions/{created['id']}", headers=auth_headers).status_code == 204
    )
    assert client.get(f"/api/transactions/{created['id']}", headers=auth_headers).status_code == 404
    assert client.get("/api/transactions", headers=auth_headers).json() == []


def test_delete_missing_transaction_404(client, auth_headers):
    assert client.delete("/api/transactions/999", headers=auth_headers).status_code == 404


def test_users_cannot_see_or_modify_each_others_transactions(client, auth_headers):
    created = create(client, auth_headers)
    other = register_and_login(client, email="other@example.com")
    assert client.get("/api/transactions", headers=other).json() == []
    assert client.get(f"/api/transactions/{created['id']}", headers=other).status_code == 404
    assert (
        client.put(
            f"/api/transactions/{created['id']}", json={"amount": "1"}, headers=other
        ).status_code
        == 404
    )
    assert client.delete(f"/api/transactions/{created['id']}", headers=other).status_code == 404


# ---- UC-004 alternative flow: possible duplicate warning ----


def test_duplicate_is_flagged_with_existing_transaction(client, auth_headers):
    first = create(client, auth_headers)
    resp = client.post("/api/transactions", json=FOOD, headers=auth_headers)
    assert resp.status_code == 409
    detail = resp.json()["detail"]
    assert detail["code"] == "possible_duplicate"
    assert detail["existing"]["id"] == first["id"]
    assert len(client.get("/api/transactions", headers=auth_headers).json()) == 1


def test_duplicate_can_be_added_anyway(client, auth_headers):
    create(client, auth_headers)
    resp = client.post("/api/transactions?allow_duplicate=true", json=FOOD, headers=auth_headers)
    assert resp.status_code == 201
    assert len(client.get("/api/transactions", headers=auth_headers).json()) == 2


@pytest.mark.parametrize(
    "overrides",
    [{"date": "2026-11-06"}, {"amount": "23.46"}, {"category": "entertainment"}],
)
def test_different_date_amount_or_category_is_not_a_duplicate(client, auth_headers, overrides):
    create(client, auth_headers)
    create(client, auth_headers, **overrides)


def test_other_users_transaction_is_not_a_duplicate(client, auth_headers):
    create(client, auth_headers)
    other = register_and_login(client, email="other@example.com")
    create(client, other)
