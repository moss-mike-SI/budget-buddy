"""Monthly dashboard summary (UC-007, UC-008, UC-009, F11, F12)."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import select

from app.deps import CurrentUser, DbSession
from app.models import Budget, Transaction
from app.schemas import MONTH_PATTERN, MonthSummary
from app.services.budget import month_bounds, month_key, summarize_month

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("", response_model=MonthSummary)
def dashboard(
    user: CurrentUser,
    db: DbSession,
    month: Annotated[str | None, Query(pattern=MONTH_PATTERN)] = None,
) -> dict:
    month = month or month_key(date.today())
    start, end = month_bounds(month)
    transactions = db.scalars(
        select(Transaction).where(
            Transaction.user_id == user.id,
            Transaction.date >= start,
            Transaction.date < end,
        )
    )
    budgets = {
        b.category: b.amount
        for b in db.scalars(select(Budget).where(Budget.user_id == user.id, Budget.month == month))
    }
    return summarize_month(month, transactions, budgets)
