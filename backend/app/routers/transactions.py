"""Transaction CRUD (UC-004 add, UC-005 edit, UC-006 delete, UC-008 view by month)."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select

from app.deps import CurrentUser, DbSession
from app.models import Category, Transaction, TransactionType
from app.schemas import MONTH_PATTERN, TransactionCreate, TransactionOut, TransactionUpdate
from app.services.budget import month_bounds

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


def _check_type_category(txn_type: TransactionType, category: Category) -> None:
    if txn_type == TransactionType.INCOME and category != Category.INCOME:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Income transactions must use the 'income' category.",
        )
    if txn_type == TransactionType.EXPENSE and category == Category.INCOME:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Expenses must use one of: food, housing, transportation, "
            "entertainment, utilities.",
        )


def _find_possible_duplicate(
    db: DbSession, user_id: int, body: TransactionCreate
) -> Transaction | None:
    """Return this user's earliest transaction with the same date, amount and category."""
    stmt = (
        select(Transaction)
        .where(
            Transaction.user_id == user_id,
            Transaction.date == body.date,
            Transaction.amount == body.amount,
            Transaction.category == body.category,
        )
        .order_by(Transaction.id)
        .limit(1)
    )
    return db.scalars(stmt).first()


def _get_owned(db: DbSession, user: CurrentUser, txn_id: int) -> Transaction:
    txn = db.get(Transaction, txn_id)
    if txn is None or txn.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found.")
    return txn


@router.get("", response_model=list[TransactionOut])
def list_transactions(
    user: CurrentUser,
    db: DbSession,
    month: Annotated[str | None, Query(pattern=MONTH_PATTERN)] = None,
) -> list[Transaction]:
    stmt = select(Transaction).where(Transaction.user_id == user.id)
    if month:
        start, end = month_bounds(month)
        stmt = stmt.where(Transaction.date >= start, Transaction.date < end)
    stmt = stmt.order_by(Transaction.date.desc(), Transaction.id.desc())
    return list(db.scalars(stmt))


@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(
    body: TransactionCreate,
    user: CurrentUser,
    db: DbSession,
    # The frontend sends ?allow_duplicate=true after the user clicks "Add anyway".
    allow_duplicate: Annotated[bool, Query()] = False,
) -> Transaction:
    _check_type_category(body.type, body.category)

    if not allow_duplicate:
        existing = _find_possible_duplicate(db, user.id, body)
        if existing is not None:
            # A warning, not a hard block: the client can retry with allow_duplicate=true.
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "possible_duplicate",
                    "message": "A transaction with the same date, amount and category "
                    "already exists.",
                    "existing": TransactionOut.model_validate(existing).model_dump(mode="json"),
                },
            )

    txn = Transaction(user_id=user.id, **body.model_dump())
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


@router.get("/{txn_id}", response_model=TransactionOut)
def get_transaction(txn_id: int, user: CurrentUser, db: DbSession) -> Transaction:
    return _get_owned(db, user, txn_id)


@router.put("/{txn_id}", response_model=TransactionOut)
def update_transaction(
    txn_id: int, body: TransactionUpdate, user: CurrentUser, db: DbSession
) -> Transaction:
    txn = _get_owned(db, user, txn_id)
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    # UC-005 alt flow: validate the merged result before saving; invalid edits are rejected
    # and the stored transaction is left untouched.
    _check_type_category(
        changes.get("type", txn.type),
        changes.get("category", txn.category),
    )
    for field, value in changes.items():
        setattr(txn, field, value)
    db.commit()
    db.refresh(txn)
    return txn


@router.delete("/{txn_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(txn_id: int, user: CurrentUser, db: DbSession) -> Response:
    txn = _get_owned(db, user, txn_id)
    db.delete(txn)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
