import pytest
from financial_rules.expense_auditor import ExpenseAuditor, ExpenseItem, ExpenseCategory


def test_expense_auditor_basic():
    auditor = ExpenseAuditor()
    expenses = [
        ExpenseItem(name="Rent", category=ExpenseCategory.HOUSING.value, monthly_amount=15000, is_essential=True, is_recurring=True),
        ExpenseItem(name="Groceries", category=ExpenseCategory.FOOD.value, monthly_amount=8000, is_essential=True),
        ExpenseItem(name="Netflix", category=ExpenseCategory.SUBSCRIPTIONS.value, monthly_amount=500, is_recurring=True),
        ExpenseItem(name="Dining Out", category=ExpenseCategory.FOOD.value, monthly_amount=3000),
    ]
    result = auditor.audit(expenses, monthly_income=50000)

    assert result.total_monthly_expenses > 0
    assert result.total_annual_expenses > 0
    assert len(result.expense_breakdown) > 0
    assert result.essential_expenses > 0
    assert result.discretionary_expenses > 0
    assert len(result.recommendations) > 0
    assert result.expense_to_income_ratio > 0


def test_expense_auditor_subscription_detection():
    auditor = ExpenseAuditor()
    expenses = [
        ExpenseItem(name="Netflix", category=ExpenseCategory.SUBSCRIPTIONS.value, monthly_amount=500, is_recurring=True),
        ExpenseItem(name="Spotify", category=ExpenseCategory.SUBSCRIPTIONS.value, monthly_amount=200, is_recurring=True),
        ExpenseItem(name="Gym Membership", category=ExpenseCategory.SUBSCRIPTIONS.value, monthly_amount=1500, is_recurring=True),
    ]
    result = auditor.audit(expenses, monthly_income=50000)

    assert len(result.recurring_subscriptions) > 0
    assert len(result.spending_leaks) > 0


def test_expense_auditor_empty():
    auditor = ExpenseAuditor()
    result = auditor.audit([], monthly_income=50000)

    assert result.total_monthly_expenses == 0
    assert "No expenses" in result.recommendations[0]


def test_expense_auditor_health_score():
    auditor = ExpenseAuditor()

    # Healthy finances
    result = auditor.audit(
        [ExpenseItem(name="Rent", category="housing", monthly_amount=10000, is_essential=True, is_recurring=True)],
        monthly_income=50000,
    )
    assert result.health_score in ["excellent", "good"]

    # Unhealthy finances
    result = auditor.audit(
        [
            ExpenseItem(name="Rent", category="housing", monthly_amount=40000, is_essential=True, is_recurring=True),
            ExpenseItem(name="Netflix", category="subscriptions", monthly_amount=1000, is_recurring=True),
        ],
        monthly_income=50000,
    )
    assert result.savings_opportunity >= 0


def test_expense_auditor_spending_leaks():
    auditor = ExpenseAuditor()
    expenses = [
        ExpenseItem(name="Netflix", category=ExpenseCategory.SUBSCRIPTIONS.value, monthly_amount=500, is_recurring=True),
        ExpenseItem(name="Zomato", category=ExpenseCategory.FOOD.value, monthly_amount=4000),
        ExpenseItem(name="Random Shopping", category=ExpenseCategory.SHOPPING.value, monthly_amount=3000),
    ]
    result = auditor.audit(expenses, monthly_income=50000)

    assert result.savings_opportunity > 0
    assert any("Netflix" in l.description for l in result.spending_leaks)