"""Pydantic request/response schemas."""

import datetime as dt
import re
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import Category, TransactionType

MONTH_PATTERN = r"^\d{4}-(0[1-9]|1[0-2])$"
PositiveMoney = Field(gt=Decimal("0"), max_digits=12, decimal_places=2)


# ---------- auth ----------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def password_strength(cls, value: str) -> str:
        if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
            raise ValueError("Password must contain at least one letter and one number")
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105 - OAuth2 token type, not a secret
    expires_in: int


# ---------- transactions ----------
class TransactionBase(BaseModel):
    type: TransactionType
    category: Category
    amount: Decimal = PositiveMoney
    description: str = Field(default="", max_length=255)
    date: dt.date


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    type: TransactionType | None = None
    category: Category | None = None
    amount: Decimal | None = Field(default=None, gt=Decimal("0"), max_digits=12, decimal_places=2)
    description: str | None = Field(default=None, max_length=255)
    date: dt.date | None = None


class TransactionOut(TransactionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


# ---------- budgets ----------
class BudgetSet(BaseModel):
    month: str = Field(pattern=MONTH_PATTERN)
    category: Category
    amount: Decimal = PositiveMoney


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    month: str
    category: Category
    amount: Decimal


# ---------- dashboard ----------
class CategorySummary(BaseModel):
    category: Category
    budget: Decimal | None
    spent: Decimal
    remaining: Decimal | None
    over_budget: bool


class MonthSummary(BaseModel):
    month: str
    total_income: Decimal
    total_expenses: Decimal
    net: Decimal
    total_budget: Decimal
    categories: list[CategorySummary]
    alerts: list[str]
    transaction_count: int
