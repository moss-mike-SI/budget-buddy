"""Tests for the database seed script and sample data."""

from sqlalchemy import func, select

from app.models import Budget, Transaction, User
from app.sample_data import BUDGETS, DEMO_EMAIL, DEMO_PASSWORD, TRANSACTIONS
from app.seed import seed


def _count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_seed_loads_demo_account(db_session):
    seed(db_session)
    assert _count(db_session, User) == 1
    assert _count(db_session, Transaction) == len(TRANSACTIONS)
    assert _count(db_session, Budget) == len(BUDGETS)


def test_seed_is_idempotent(db_session):
    seed(db_session)
    seed(db_session)
    assert _count(db_session, User) == 1
    assert _count(db_session, Transaction) == len(TRANSACTIONS)


def test_seed_reset_restores_original_data(db_session):
    user = seed(db_session)
    db_session.add(
        Transaction(
            user_id=user.id,
            type=TRANSACTIONS[0][0],
            category=TRANSACTIONS[0][1],
            amount=TRANSACTIONS[0][2],
            description="extra",
            date=TRANSACTIONS[0][4],
        )
    )
    db_session.commit()
    assert _count(db_session, Transaction) == len(TRANSACTIONS) + 1
    seed(db_session, reset=True)
    assert _count(db_session, User) == 1
    assert _count(db_session, Transaction) == len(TRANSACTIONS)


def test_demo_account_works_through_the_api(client, db_session):
    seed(db_session)
    token = client.post(
        "/api/auth/login", json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD}
    ).json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}

    nov = client.get("/api/dashboard?month=2026-11", headers=h).json()
    assert nov["total_income"] == "5600.00"
    assert nov["alerts"] == ["You are over your food budget by $67.64."]

    sep = client.get("/api/dashboard?month=2026-09", headers=h).json()
    assert sep["alerts"] == []

    oct_ = client.get("/api/dashboard?month=2026-10", headers=h).json()
    assert oct_["alerts"] == ["You are over your entertainment budget by $39.49."]
