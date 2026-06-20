from dataclasses import dataclass
from typing import Optional


@dataclass
class FinancialFreedomResult:
    net_worth: float
    savings_rate: float
    fi_number: float
    annual_expenses: float
    years_remaining: Optional[float]
    fi_date_estimate: Optional[str]


class FinancialFreedomCalculator:
    def __init__(self, withdrawal_rate: float = 0.04):
        if withdrawal_rate <= 0 or withdrawal_rate > 1:
            raise ValueError("withdrawal_rate must be between 0 and 1")
        self.withdrawal_rate = withdrawal_rate

    def calculate(
        self,
        age: int,
        salary: float,
        expenses: float,
        savings: float,
        investments: float,
        debt: float,
        annual_income_growth: float = 0.05,
        annual_investment_growth: float = 0.08,
        years_to_project: int = 30,
    ) -> FinancialFreedomResult:
        net_worth = investments - debt
        annual_savings = savings
        savings_rate = (annual_savings / salary) if salary else 0.0
        fi_number = expenses / self.withdrawal_rate

        years_remaining = None
        fi_date_estimate = None

        if annual_savings > 0 and annual_investment_growth > 0:
            projected_balance = investments
            annual_savings_amount = annual_savings
            for _ in range(years_to_project):
                projected_balance += annual_savings_amount
                projected_balance *= (1 + annual_investment_growth)
                if projected_balance >= fi_number:
                    years_remaining = _ + 1
                    break

            if years_remaining is not None:
                fi_date_estimate = f"Approx. in {years_remaining} years"

        return FinancialFreedomResult(
            net_worth=net_worth,
            savings_rate=savings_rate,
            fi_number=fi_number,
            annual_expenses=expenses,
            years_remaining=years_remaining,
            fi_date_estimate=fi_date_estimate,
        )
