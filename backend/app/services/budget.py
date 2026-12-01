"""Pure budgeting logic (UC-009 Compute Totals, F11 over-budget detection).

Kept free of database and HTTP concerns so it can be unit tested directly.
All arithmetic uses Decimal (NF5).
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.models import Category, TransactionType

ZERO = Decimal("0.00")
CENT = Decimal("0.01")


@dataclass(frozen=True)
class TxnLike:
    type: TransactionType
    category: Category
    amount: Decimal


def month_key(d: date) -> str:
    return f"{d.year:04d}-{d.month:02d}"


def month_bounds(month: str) -> tuple[date, date]:
    """Return [first day, first day of next month) for a 'YYYY-MM' string."""
    year, mon = (int(part) for part in month.split("-"))
    if not 1 <= mon <= 12:
        raise ValueError(f"Invalid month: {month}")
    start = date(year, mon, 1)
    end = date(year + 1, 1, 1) if mon == 12 else date(year, mon + 1, 1)
    return start, end


def _q(value: Decimal) -> Decimal:
    return value.quantize(CENT)


def summarize_month(
    month: str,
    transactions: Iterable[TxnLike],
    budgets: dict[Category, Decimal],
) -> dict:
    """Compute income, expenses, per-category spend vs budget and alerts."""
    total_income = ZERO
    total_expenses = ZERO
    spent: dict[Category, Decimal] = {}
    count = 0

    for txn in transactions:
        count += 1
        amount = Decimal(txn.amount)
        if txn.type == TransactionType.INCOME:
            total_income += amount
        else:
            total_expenses += amount
            spent[txn.category] = spent.get(txn.category, ZERO) + amount

    categories = []
    alerts = []
    expense_categories = [c for c in Category if c != Category.INCOME]
    for category in expense_categories:
        cat_spent = spent.get(category, ZERO)
        budget = budgets.get(category)
        remaining = _q(budget - cat_spent) if budget is not None else None
        over = budget is not None and cat_spent > budget
        if over:
            alerts.append(
                f"You are over your {category.value} budget by ${_q(cat_spent - budget)}."
            )
        if budget is not None or cat_spent > ZERO:
            categories.append(
                {
                    "category": category,
                    "budget": _q(budget) if budget is not None else None,
                    "spent": _q(cat_spent),
                    "remaining": remaining,
                    "over_budget": over,
                }
            )

    return {
        "month": month,
        "total_income": _q(total_income),
        "total_expenses": _q(total_expenses),
        "net": _q(total_income - total_expenses),
        "total_budget": _q(sum(budgets.values(), ZERO)),
        "categories": categories,
        "alerts": alerts,
        "transaction_count": count,
    }
