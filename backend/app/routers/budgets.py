"""Monthly budgets: set / edit / remove (F10)."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select

from app.deps import CurrentUser, DbSession
from app.models import Budget, Category
from app.schemas import MONTH_PATTERN, BudgetOut, BudgetSet

router = APIRouter(prefix="/api/budgets", tags=["budgets"])


@router.get("", response_model=list[BudgetOut])
def list_budgets(
    user: CurrentUser,
    db: DbSession,
    month: Annotated[str, Query(pattern=MONTH_PATTERN)],
) -> list[Budget]:
    stmt = (
        select(Budget)
        .where(Budget.user_id == user.id, Budget.month == month)
        .order_by(Budget.category)
    )
    return list(db.scalars(stmt))


@router.put("", response_model=BudgetOut)
def set_budget(body: BudgetSet, user: CurrentUser, db: DbSession) -> Budget:
    """Create the budget for (month, category) or update it if one already exists."""
    if body.category == Category.INCOME:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Budgets can only be set for expense categories.",
        )
    budget = db.scalar(
        select(Budget).where(
            Budget.user_id == user.id,
            Budget.month == body.month,
            Budget.category == body.category,
        )
    )
    if budget is None:
        budget = Budget(user_id=user.id, **body.model_dump())
        db.add(budget)
    else:
        budget.amount = body.amount
    db.commit()
    db.refresh(budget)
    return budget


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(budget_id: int, user: CurrentUser, db: DbSession) -> Response:
    budget = db.get(Budget, budget_id)
    if budget is None or budget.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found.")
    db.delete(budget)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
