"""Expense Auditor - Detects spending leaks, recurring subscriptions, and excessive spending patterns."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from enum import Enum


class ExpenseCategory(str, Enum):
    """Common expense categories."""
    HOUSING = "housing"
    FOOD = "food"
    TRANSPORTATION = "transportation"
    UTILITIES = "utilities"
    SUBSCRIPTIONS = "subscriptions"
    ENTERTAINMENT = "entertainment"
    SHOPPING = "shopping"
    HEALTHCARE = "healthcare"
    EDUCATION = "education"
    INSURANCE = "insurance"
    DEBT_PAYMENTS = "debt_payments"
    SAVINGS_INVESTMENTS = "savings_investments"
    OTHER = "other"


@dataclass
class ExpenseItem:
    """A single expense entry."""
    name: str
    category: str
    monthly_amount: float
    is_recurring: bool = False
    is_essential: bool = False
    frequency: str = "monthly"  # monthly, yearly, one_time


@dataclass
class SpendingLeak:
    """Identified spending leak in the user's finances."""
    description: str
    category: str
    monthly_amount: float
    annual_amount: float
    severity: str  # low, medium, high
    recommendation: str


@dataclass
class ExpenseAuditResult:
    """Result of expense audit."""
    total_monthly_expenses: float
    total_annual_expenses: float
    expense_breakdown: Dict[str, float]
    essential_expenses: float
    discretionary_expenses: float
    recurring_subscriptions: List[Dict]
    spending_leaks: List[SpendingLeak]
    savings_opportunity: float
    expense_to_income_ratio: float
    housing_ratio: float
    health_score: str  # excellent, good, fair, poor
    recommendations: List[str]


class ExpenseAuditor:
    """Audits expenses to find savings opportunities and optimize spending."""

    def __init__(self):
        self._known_subscription_keywords: Set[str] = {
            "netflix", "spotify", "amazon prime", "hulu", "disney+", "apple music",
            "youtube premium", "audible", "patreon", "medium", "dropbox", "google drive",
            "icloud", "microsoft 365", "adobe", "canva", "notion", "slack", "zoom",
            "gym", "club", "membership", "subscription", "box", "newsletter",
        }

    def audit(
        self,
        expenses: List[ExpenseItem],
        monthly_income: float,
    ) -> ExpenseAuditResult:
        """Perform a complete expense audit."""
        if not expenses:
            return ExpenseAuditResult(
                total_monthly_expenses=0,
                total_annual_expenses=0,
                expense_breakdown={},
                essential_expenses=0,
                discretionary_expenses=0,
                recurring_subscriptions=[],
                spending_leaks=[],
                savings_opportunity=0,
                expense_to_income_ratio=0,
                housing_ratio=0,
                health_score="excellent",
                recommendations=["No expenses recorded. Start tracking your expenses."],
            )

        # Calculate total expenses
        total_monthly = sum(e.monthly_amount for e in expenses)
        total_annual = self._annualize(total_monthly)

        # Breakdown by category
        breakdown: Dict[str, float] = {}
        for exp in expenses:
            breakdown[exp.category] = breakdown.get(exp.category, 0.0) + exp.monthly_amount

        # Essential vs discretionary
        essential = sum(e.monthly_amount for e in expenses if e.is_essential)
        discretionary = total_monthly - essential

        # Find recurring subscriptions
        recurring_subs = self._find_subscriptions(expenses)

        # Find spending leaks
        spending_leaks = self._find_spending_leaks(expenses, breakdown)

        # Calculate savings opportunity
        savings_opportunity = sum(l.annual_amount for l in spending_leaks)

        # Expense-to-income ratio
        expense_ratio = total_monthly / max(monthly_income, 1)

        # Housing ratio
        housing = breakdown.get(ExpenseCategory.HOUSING.value, 0.0)
        housing_ratio = housing / max(monthly_income, 1)

        # Health score
        health_score = self._calculate_health_score(
            expense_ratio=expense_ratio,
            housing_ratio=housing_ratio,
            savings_opportunity=savings_opportunity,
            total_monthly=total_monthly,
            monthly_income=monthly_income,
        )

        # Recommendations
        recommendations = self._generate_recommendations(
            health_score=health_score,
            expense_ratio=expense_ratio,
            housing_ratio=housing_ratio,
            savings_opportunity=savings_opportunity,
            recurring_count=len(recurring_subs),
            spending_leaks=spending_leaks,
            discretionary=discretionary,
            total_monthly=total_monthly,
            monthly_income=monthly_income,
        )

        return ExpenseAuditResult(
            total_monthly_expenses=round(total_monthly, 2),
            total_annual_expenses=round(total_annual, 2),
            expense_breakdown={k: round(v, 2) for k, v in breakdown.items()},
            essential_expenses=round(essential, 2),
            discretionary_expenses=round(discretionary, 2),
            recurring_subscriptions=recurring_subs,
            spending_leaks=spending_leaks,
            savings_opportunity=round(savings_opportunity, 2),
            expense_to_income_ratio=round(expense_ratio, 4),
            housing_ratio=round(housing_ratio, 4),
            health_score=health_score,
            recommendations=recommendations,
        )

    def _annualize(self, monthly: float) -> float:
        """Convert monthly to annual."""
        return monthly * 12

    def _find_subscriptions(self, expenses: List[ExpenseItem]) -> List[Dict]:
        """Detect recurring subscriptions."""
        subscriptions = []
        for exp in expenses:
            if not exp.is_recurring:
                continue
            name_lower = exp.name.lower()
            if any(keyword in name_lower for keyword in self._known_subscription_keywords):
                subscriptions.append({
                    "name": exp.name,
                    "monthly_amount": round(exp.monthly_amount, 2),
                    "annual_amount": round(exp.monthly_amount * 12, 2),
                    "category": exp.category,
                })
        return subscriptions

    def _find_spending_leaks(
        self,
        expenses: List[ExpenseItem],
        breakdown: Dict[str, float],
    ) -> List[SpendingLeak]:
        """Identify spending leaks and excessive spending."""
        leaks = []

        # Check for unused subscriptions
        for exp in expenses:
            if exp.is_recurring and not exp.is_essential:
                leaks.append(SpendingLeak(
                    description=f"Recurring {exp.name} ({exp.category})",
                    category=exp.category,
                    monthly_amount=exp.monthly_amount,
                    annual_amount=exp.monthly_amount * 12,
                    severity="medium" if exp.monthly_amount < 50 else "high",
                    recommendation=f"Review if {exp.name} is still needed. Consider downgrading or canceling.",
                ))

        # Check discretionary spending
        total_discretionary = sum(
            e.monthly_amount for e in expenses
            if not e.is_essential and e.category in {
                ExpenseCategory.ENTERTAINMENT.value,
                ExpenseCategory.SHOPPING.value,
                ExpenseCategory.OTHER.value,
            }
        )
        if total_discretionary > 500:
            leaks.append(SpendingLeak(
                description="High discretionary spending on non-essentials",
                category="discretionary",
                monthly_amount=total_discretionary,
                annual_amount=total_discretionary * 12,
                severity="medium",
                recommendation="Set a discretionary spending budget. Use the 50/30/20 rule as a guideline.",
            ))

        # Check eating out (food non-essential)
        food = sum(
            e.monthly_amount for e in expenses
            if e.category == ExpenseCategory.FOOD.value and not e.is_essential
        )
        if food > 300:
            leaks.append(SpendingLeak(
                description="Excessive dining out / food delivery",
                category=ExpenseCategory.FOOD.value,
                monthly_amount=food,
                annual_amount=food * 12,
                severity="low",
                recommendation="Reduce dining out to once a week. Meal prep to save significantly.",
            ))

        return leaks

    def _calculate_health_score(
        self,
        expense_ratio: float,
        housing_ratio: float,
        savings_opportunity: float,
        total_monthly: float,
        monthly_income: float,
    ) -> str:
        """Calculate expense health score."""
        if monthly_income <= 0:
            return "poor"

        score = 100

        # Expense ratio penalty
        if expense_ratio > 0.9:
            score -= 30
        elif expense_ratio > 0.7:
            score -= 15
        elif expense_ratio < 0.5:
            score += 10

        # Housing ratio penalty
        if housing_ratio > 0.5:
            score -= 20
        elif housing_ratio > 0.35:
            score -= 10
        elif housing_ratio < 0.25:
            score += 5

        # Savings opportunity
        if savings_opportunity > 0:
            savings_pct = savings_opportunity / (total_monthly * 12)
            if savings_pct > 0.2:
                score -= 15
            elif savings_pct > 0.1:
                score -= 5

        if score >= 85:
            return "excellent"
        elif score >= 70:
            return "good"
        elif score >= 50:
            return "fair"
        else:
            return "poor"

    def _generate_recommendations(
        self,
        health_score: str,
        expense_ratio: float,
        housing_ratio: float,
        savings_opportunity: float,
        recurring_count: int,
        spending_leaks: List[SpendingLeak],
        discretionary: float,
        total_monthly: float,
        monthly_income: float,
    ) -> List[str]:
        """Generate actionable expense recommendations."""
        recommendations = []

        if health_score == "poor":
            recommendations.append("Your expense health is critical. Consider a complete budget overhaul immediately.")
        elif health_score == "fair":
            recommendations.append("Your expense health needs attention. Focus on reducing non-essential spending.")

        if expense_ratio > 0.8:
            recommendations.append(
                f"You spend {expense_ratio:.0%} of income on expenses. Aim for under 70% to build savings."
            )

        if housing_ratio > 0.35:
            recommendations.append(
                f"Your housing costs are {housing_ratio:.0%} of income. Consider downsizing or finding a roommate."
            )

        if recurring_count > 5:
            recommendations.append(
                f"You have {recurring_count} recurring subscriptions. Audit all subscriptions and cancel unused ones."
            )

        if discretionary > 0:
            pct = discretionary / max(total_monthly, 1)
            if pct > 0.3:
                recommendations.append(
                    f"Discretionary spending is {pct:.0%} of expenses. Aim for under 30%."
                )

        if savings_opportunity > 0:
            recommendations.append(
                f"Potential annual savings of ${savings_opportunity:,.0f} identified. Act on the recommendations above."
            )

        if not recommendations:
            recommendations.append(
                "Your expense health is excellent. Maintain your current spending habits."
            )

        return recommendations