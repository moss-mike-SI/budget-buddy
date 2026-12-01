"""Create the database tables and load the demo account.

Usage (from the backend/ folder, with BB_DATABASE_URL set):
    python -m app.seed            # creates tables, adds the demo account if missing
    python -m app.seed --reset    # deletes and recreates the demo account

With Docker Compose:
    docker compose exec backend python -m app.seed
"""

import argparse

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import Budget, Transaction, User
from app.sample_data import BUDGETS, DEMO_EMAIL, DEMO_PASSWORD, TRANSACTIONS
from app.security import hash_password


def seed(db: Session, reset: bool = False) -> User:
    """Insert the demo user, budgets and transactions. Safe to run repeatedly."""
    user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    if user is not None and not reset:
        return user
    if user is not None:
        db.delete(user)  # cascades to the user's budgets and transactions
        db.flush()

    user = User(email=DEMO_EMAIL, password_hash=hash_password(DEMO_PASSWORD))
    db.add(user)
    db.flush()
    db.add_all(Budget(user_id=user.id, month=m, category=c, amount=a) for m, c, a in BUDGETS)
    db.add_all(
        Transaction(user_id=user.id, type=t, category=c, amount=a, description=desc, date=d)
        for t, c, a, desc, d in TRANSACTIONS
    )
    db.commit()
    return user


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--reset", action="store_true", help="recreate the demo account")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed(db, reset=args.reset)
    print(
        f"Seeded {len(TRANSACTIONS)} transactions and {len(BUDGETS)} budgets. "
        f"Log in as {DEMO_EMAIL} / {DEMO_PASSWORD}"
    )


if __name__ == "__main__":
    main()
