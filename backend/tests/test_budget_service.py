"""Unit tests for the pure budgeting logic (UC-009, F11, NF5)."""

from datetime import date
from decimal import Decimal

import pytest

from app.models import Category, TransactionType
from app.services.budget import TxnLike, month_bounds, month_key, summarize_month


def expense(category: Category, amount: str) -> TxnLike:
    return TxnLike(TransactionType.EXPENSE, category, Decimal(amount))


def income(amount: str) -> TxnLike:
    return TxnLike(TransactionType.INCOME, Category.INCOME, Decimal(amount))


class TestMonthHelpers:
    def test_month_key_pads(self):
        assert month_key(date(2026, 3, 9)) == "2026-03"

    def test_month_bounds_regular(self):
        assert month_bounds("2026-02") == (date(2026, 2, 1), date(2026, 3, 1))

    def test_month_bounds_december_rolls_year(self):
        assert month_bounds("2026-12") == (date(2026, 12, 1), date(2027, 1, 1))

    def test_month_bounds_rejects_bad_month(self):
        with pytest.raises(ValueError):
            month_bounds("2026-13")


class TestSummarizeMonth:
    def test_empty_month_returns_zeros(self):
        """UC-008 / UC-009 alternative flow: no data -> zeros."""
        result = summarize_month("2026-11", [], {})
        assert result["total_income"] == Decimal("0.00")
        assert result["total_expenses"] == Decimal("0.00")
        assert result["net"] == Decimal("0.00")
        assert result["categories"] == []
        assert result["alerts"] == []
        assert result["transaction_count"] == 0

    def test_totals_and_net(self):
        txns = [
            income("2500.00"),
            expense(Category.FOOD, "120.50"),
            expense(Category.HOUSING, "900"),
        ]
        result = summarize_month("2026-11", txns, {})
        assert result["total_income"] == Decimal("2500.00")
        assert result["total_expenses"] == Decimal("1020.50")
        assert result["net"] == Decimal("1479.50")
        assert result["transaction_count"] == 3

    def test_decimal_precision_no_float_drift(self):
        """NF5: 0.1 + 0.2 must be exactly 0.30."""
        txns = [expense(Category.FOOD, "0.10"), expense(Category.FOOD, "0.20")]
        result = summarize_month("2026-11", txns, {})
        assert result["total_expenses"] == Decimal("0.30")

    def test_remaining_budget(self):
        txns = [expense(Category.FOOD, "40.00"), expense(Category.FOOD, "35.25")]
        result = summarize_month("2026-11", txns, {Category.FOOD: Decimal("200.00")})
        food = result["categories"][0]
        assert food["spent"] == Decimal("75.25")
        assert food["remaining"] == Decimal("124.75")
        assert food["over_budget"] is False
        assert result["alerts"] == []

    def test_over_budget_alert(self):
        """F11: notify when a category is over budget."""
        txns = [expense(Category.ENTERTAINMENT, "80.00")]
        result = summarize_month("2026-11", txns, {Category.ENTERTAINMENT: Decimal("50.00")})
        ent = result["categories"][0]
        assert ent["over_budget"] is True
        assert ent["remaining"] == Decimal("-30.00")
        assert result["alerts"] == ["You are over your entertainment budget by $30.00."]

    def test_exactly_on_budget_is_not_over(self):
        txns = [expense(Category.UTILITIES, "100.00")]
        result = summarize_month("2026-11", txns, {Category.UTILITIES: Decimal("100.00")})
        assert result["categories"][0]["over_budget"] is False

    def test_budget_with_no_spending_is_listed(self):
        result = summarize_month("2026-11", [], {Category.TRANSPORTATION: Decimal("60")})
        assert result["categories"] == [
            {
                "category": Category.TRANSPORTATION,
                "budget": Decimal("60.00"),
                "spent": Decimal("0.00"),
                "remaining": Decimal("60.00"),
                "over_budget": False,
            }
        ]
        assert result["total_budget"] == Decimal("60.00")

    def test_income_does_not_count_toward_category_spend(self):
        result = summarize_month("2026-11", [income("100")], {})
        assert result["categories"] == []


class TestDatabaseUrl:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("postgres://u:p@h:5432/db", "postgresql+psycopg://u:p@h:5432/db"),
            ("postgresql://u:p@h/db", "postgresql+psycopg://u:p@h/db"),
            ("postgresql+psycopg://u:p@h/db", "postgresql+psycopg://u:p@h/db"),
            ("sqlite:///./x.db", "sqlite:///./x.db"),
        ],
    )
    def test_normalize(self, raw, expected):
        from app.database import normalize_database_url

        assert normalize_database_url(raw) == expected
