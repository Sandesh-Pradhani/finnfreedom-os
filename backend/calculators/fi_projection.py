"""FI Projection Engine - Calculates FI number, FI date, and years remaining with configurable assumptions."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import math


@dataclass
class FIProjectionConfig:
    """Configuration for FI projections. All values are configurable."""
    withdrawal_rate: float = 0.04
    annual_investment_growth: float = 0.08
    annual_income_growth: float = 0.05
    annual_expense_growth: float = 0.03
    max_projection_years: int = 60
    fi_threshold_multiple: float = 25.0  # 25x expenses = 4% rule equivalent

    def __post_init__(self):
        """Validate configuration values after initialization."""
        if self.withdrawal_rate <= 0 or self.withdrawal_rate > 1:
            raise ValueError("withdrawal_rate must be between 0 and 1")
        if self.annual_investment_growth < -1 or self.annual_investment_growth > 1:
            raise ValueError("annual_investment_growth must be between -1 and 1")
        if self.max_projection_years <= 0 or self.max_projection_years > 100:
            raise ValueError("max_projection_years must be between 1 and 100")
        if self.fi_threshold_multiple <= 0:
            raise ValueError("fi_threshold_multiple must be positive")


@dataclass
class FIProjectionResult:
    """Result of FI projection analysis."""
    fi_number: float
    current_net_worth: float
    current_savings_rate: float
    annual_expenses: float
    annual_income: float
    years_to_fi: Optional[int]
    fi_date: Optional[str]
    current_age: Optional[int]
    fi_age: Optional[int]
    years_remaining: Optional[int]
    projection_table: List[Dict]
    assumptions: Dict[str, float]
    sensitivity_analysis: Dict[str, Optional[int]]
    recommendations: List[str]


class FIProjectionEngine:
    """Projects the path to financial independence with configurable assumptions."""

    def __init__(self, config: Optional[FIProjectionConfig] = None):
        self.config = config or FIProjectionConfig()

    def calculate_fi_number(self, annual_expenses: float) -> float:
        """Calculate the FI number using the configured withdrawal rate."""
        if annual_expenses < 0:
            raise ValueError("Annual expenses cannot be negative")
        if annual_expenses == 0:
            return 0.0  # Already FI with no expenses
        return annual_expenses / self.config.withdrawal_rate

    def project(
        self,
        age: Optional[int],
        income: float,
        expenses: float,
        savings: float,
        investments: float,
        debt: float = 0.0,
    ) -> FIProjectionResult:
        """Project the path to FI."""
        if income < 0 or expenses < 0 or savings < 0 or investments < 0 or debt < 0:
            raise ValueError("Financial inputs cannot be negative")

        net_worth = investments - debt
        annual_savings = savings
        savings_rate = (annual_savings / income) if income > 0 else 0.0
        savings_rate = min(max(savings_rate, 0.0), 1.0)

        fi_number = self.calculate_fi_number(expenses)

        # Project years to FI
        years_to_fi = self._project_years_to_fi(
            current_investments=investments,
            annual_savings=annual_savings,
            annual_expenses=expenses,
            fi_number=fi_number,
        )

        # Calculate FI date
        fi_date = None
        fi_age = None
        if years_to_fi is not None:
            fi_date = f"Approx. {years_to_fi} years from now"
            if age is not None:
                fi_age = age + years_to_fi

        years_remaining = years_to_fi

        # Generate projection table
        projection_table = self._generate_projection_table(
            current_investments=investments,
            annual_savings=annual_savings,
            annual_expenses=expenses,
            fi_number=fi_number,
            years_to_fi=years_to_fi or 0,
        )

        # Sensitivity analysis
        sensitivity_analysis = self._sensitivity_analysis(
            investments=investments,
            annual_savings=annual_savings,
            expenses=expenses,
            fi_number=fi_number,
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            savings_rate=savings_rate,
            years_to_fi=years_to_fi,
            net_worth=net_worth,
            fi_number=fi_number,
        )

        return FIProjectionResult(
            fi_number=round(fi_number, 2),
            current_net_worth=round(net_worth, 2),
            current_savings_rate=round(savings_rate, 4),
            annual_expenses=round(expenses, 2),
            annual_income=round(income, 2),
            years_to_fi=years_to_fi,
            fi_date=fi_date,
            current_age=age,
            fi_age=fi_age,
            years_remaining=years_remaining,
            projection_table=projection_table,
            assumptions=self._get_assumptions(),
            sensitivity_analysis=sensitivity_analysis,
            recommendations=recommendations,
        )

    def _project_years_to_fi(
        self,
        current_investments: float,
        annual_savings: float,
        annual_expenses: float,
        fi_number: float,
    ) -> Optional[int]:
        """Project years remaining to reach FI."""
        if annual_expenses <= 0:
            return 0
        if current_investments >= fi_number:
            return 0
        if annual_savings <= 0:
            return None

        projected_balance = current_investments
        for year in range(1, self.config.max_projection_years + 1):
            projected_balance += annual_savings
            projected_balance *= (1 + self.config.annual_investment_growth)
            if projected_balance >= fi_number:
                return year

        return None

    def _generate_projection_table(
        self,
        current_investments: float,
        annual_savings: float,
        annual_expenses: float,
        fi_number: float,
        years_to_fi: int,
    ) -> List[Dict]:
        """Generate year-by-year projection table."""
        table = []
        balance = current_investments
        current_expenses = annual_expenses

        max_years = min(years_to_fi + 5 if years_to_fi > 0 else 10, self.config.max_projection_years)

        for year in range(1, max_years + 1):
            balance += annual_savings
            balance *= (1 + self.config.annual_investment_growth)
            current_expenses *= (1 + self.config.annual_expense_growth)

            entry = {
                "year": year,
                "projected_balance": round(balance, 2),
                "projected_expenses": round(current_expenses, 2),
                "fi_number_at_year": round(current_expenses / self.config.withdrawal_rate, 2),
                "is_fi_reached": balance >= current_expenses / self.config.withdrawal_rate,
            }
            table.append(entry)

            if balance >= fi_number and year <= years_to_fi:
                pass  # Mark FI reached

        return table

    def _sensitivity_analysis(
        self,
        investments: float,
        annual_savings: float,
        expenses: float,
        fi_number: float,
    ) -> Dict[str, Optional[int]]:
        """Analyze how changes in assumptions affect FI timeline."""
        if annual_savings <= 0:
            return {
                "base_case": None,
                "plus_1pct_growth": None,
                "minus_1pct_growth": None,
                "plus_10pct_savings": None,
                "minus_10pct_savings": None,
            }

        base = self._project_years_to_fi(investments, annual_savings, expenses, fi_number)

        # +1% growth
        orig_growth = self.config.annual_investment_growth
        self.config.annual_investment_growth = orig_growth + 0.01
        plus_growth = self._project_years_to_fi(investments, annual_savings, expenses, fi_number)

        # -1% growth
        self.config.annual_investment_growth = max(0.01, orig_growth - 0.01)
        minus_growth = self._project_years_to_fi(investments, annual_savings, expenses, fi_number)

        # Restore
        self.config.annual_investment_growth = orig_growth

        # +10% savings
        plus_savings = self._project_years_to_fi(investments, annual_savings * 1.1, expenses, fi_number)

        # -10% savings
        minus_savings = self._project_years_to_fi(investments, max(0, annual_savings * 0.9), expenses, fi_number)

        return {
            "base_case": base,
            "plus_1pct_growth": plus_growth,
            "minus_1pct_growth": minus_growth,
            "plus_10pct_savings": plus_savings,
            "minus_10pct_savings": minus_savings,
        }

    def _get_assumptions(self) -> Dict[str, float]:
        """Return the current assumptions used in calculations."""
        return {
            "withdrawal_rate": self.config.withdrawal_rate,
            "annual_investment_growth": self.config.annual_investment_growth,
            "annual_income_growth": self.config.annual_income_growth,
            "annual_expense_growth": self.config.annual_expense_growth,
            "max_projection_years": float(self.config.max_projection_years),
            "fi_threshold_multiple": self.config.fi_threshold_multiple,
        }

    def _generate_recommendations(
        self,
        savings_rate: float,
        years_to_fi: Optional[int],
        net_worth: float,
        fi_number: float,
    ) -> List[str]:
        """Generate actionable recommendations based on FI projection."""
        recommendations = []

        if years_to_fi is None:
            recommendations.append(
                "Your current savings rate is insufficient to reach FI. Increase savings or reduce expenses."
            )
            return recommendations

        if years_to_fi <= 5:
            recommendations.append(
                f"You are {years_to_fi} years from FI. Focus on capital preservation and sequence-of-returns risk mitigation."
            )
        elif years_to_fi <= 10:
            recommendations.append(
                f"You are {years_to_fi} years from FI. Consider a bond tent strategy to protect against market downturns."
            )
        elif years_to_fi <= 20:
            recommendations.append(
                f"You are {years_to_fi} years from FI. Optimize your savings rate and reduce lifestyle inflation."
            )
        else:
            recommendations.append(
                f"You are {years_to_fi} years from FI. Focus on increasing income through career growth or side ventures."
            )

        if savings_rate < 0.15:
            recommendations.append(
                f"Your savings rate is {savings_rate:.1%}. Aim for at least 20% to accelerate FI timeline."
            )

        if net_worth > fi_number * 0.5:
            recommendations.append(
                "You've accumulated significant wealth. Review asset allocation for tax efficiency."
            )

        return recommendations