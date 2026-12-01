"""Demo account with three months of realistic data.

Used by `python -m app.seed` and to generate `db/sample_data.sql`.
Log in with DEMO_EMAIL / DEMO_PASSWORD after seeding.
"""

from datetime import date
from decimal import Decimal

from app.models import Category, TransactionType

DEMO_EMAIL = "demo@budgetbuddy.app"
DEMO_PASSWORD = "Demo1234"  # noqa: S105 - public demo credentials, documented in README

E, INC = TransactionType.EXPENSE, TransactionType.INCOME
F, H, T, ENT, U = (
    Category.FOOD,
    Category.HOUSING,
    Category.TRANSPORTATION,
    Category.ENTERTAINMENT,
    Category.UTILITIES,
)

# (month, category, amount)
BUDGETS: list[tuple[str, Category, Decimal]] = [
    (month, cat, Decimal(amount))
    for month in ("2026-09", "2026-10", "2026-11")
    for cat, amount in (
        (F, "400.00"),
        (H, "1200.00"),
        (T, "150.00"),
        (ENT, "100.00"),
        (U, "180.00"),
    )
]

# (type, category, amount, description, date)
TRANSACTIONS: list[tuple[TransactionType, Category, Decimal, str, date]] = [
    (t, c, Decimal(a), desc, d)
    for t, c, a, desc, d in [
        # September 2026: everything within budget
        (INC, Category.INCOME, "2800.00", "Paycheck", date(2026, 9, 1)),
        (E, H, "1200.00", "Rent", date(2026, 9, 1)),
        (E, F, "86.42", "Groceries", date(2026, 9, 4)),
        (E, T, "45.10", "Gas", date(2026, 9, 6)),
        (E, U, "92.37", "Electric bill", date(2026, 9, 10)),
        (E, F, "23.45", "Lunch", date(2026, 9, 12)),
        (E, ENT, "15.99", "Streaming subscription", date(2026, 9, 15)),
        (INC, Category.INCOME, "2800.00", "Paycheck", date(2026, 9, 15)),
        (E, F, "112.80", "Groceries", date(2026, 9, 19)),
        (E, U, "65.00", "Internet", date(2026, 9, 21)),
        (E, T, "38.75", "Gas", date(2026, 9, 24)),
        (E, ENT, "42.00", "Movie night", date(2026, 9, 27)),
        # October 2026: over the entertainment budget
        (INC, Category.INCOME, "2800.00", "Paycheck", date(2026, 10, 1)),
        (E, H, "1200.00", "Rent", date(2026, 10, 1)),
        (E, F, "94.18", "Groceries", date(2026, 10, 3)),
        (E, ENT, "89.00", "Concert tickets", date(2026, 10, 8)),
        (E, U, "88.12", "Electric bill", date(2026, 10, 10)),
        (E, T, "52.30", "Gas", date(2026, 10, 11)),
        (INC, Category.INCOME, "2800.00", "Paycheck", date(2026, 10, 15)),
        (E, ENT, "15.99", "Streaming subscription", date(2026, 10, 15)),
        (E, F, "131.55", "Groceries", date(2026, 10, 18)),
        (E, U, "65.00", "Internet", date(2026, 10, 21)),
        (E, ENT, "34.50", "Bowling", date(2026, 10, 25)),
        (E, F, "27.90", "Takeout", date(2026, 10, 30)),
        # November 2026: over the food budget
        (INC, Category.INCOME, "2800.00", "Paycheck", date(2026, 11, 1)),
        (E, H, "1200.00", "Rent", date(2026, 11, 1)),
        (E, F, "103.27", "Groceries", date(2026, 11, 2)),
        (E, F, "23.45", "Lunch", date(2026, 11, 5)),
        (E, T, "47.60", "Gas", date(2026, 11, 7)),
        (E, U, "101.44", "Electric bill", date(2026, 11, 10)),
        (INC, Category.INCOME, "2800.00", "Paycheck", date(2026, 11, 15)),
        (E, ENT, "15.99", "Streaming subscription", date(2026, 11, 15)),
        (E, F, "156.32", "Groceries", date(2026, 11, 16)),
        (E, U, "65.00", "Internet", date(2026, 11, 21)),
        (E, F, "184.60", "Thanksgiving groceries", date(2026, 11, 25)),
        (E, T, "41.20", "Gas", date(2026, 11, 27)),
    ]
]
