"""Scenario Simulator - Models what-if scenarios and their impact on FI timeline."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum


class ScenarioType(str, Enum):
    """Types of scenarios that can be simulated."""
    INCREASE_SIP = "increase_sip"
    DECREASE_SIP = "decrease_sip"
    LARGE_PURCHASE = "large_purchase"
    SALARY_INCREASE = "salary_increase"
    EXPENSE_REDUCTION = "expense_reduction"
    CAREER_CHANGE = "career_change"
    DEBT_REPAYMENT = "debt_repayment"
    WINDFALL = "windfall"


@dataclass
class Scenario:
    """A single what-if scenario."""
    type: ScenarioType
    label: str
    parameters: Dict[str, float]


@dataclass
class SimulationConfig:
    """Configuration for the scenario simulator."""
    withdrawal_rate: float = 0.04
    annual_investment_growth: float = 0.08
    max_projection_years: int = 50
    current_age: int = 30


@dataclass
class SimulationResult:
    """Result of a simulation."""
    scenario_label: str
    scenario_type: str
    fi_acceleration_years: Optional[float]
    fi_delay_years: Optional[float]
    net_worth_impact: float
    new_fi_number: float
    new_years_to_fi: Optional[int]
    original_years_to_fi: Optional[int]
    is_improvement: bool
    details: Dict[str, Any]


class ScenarioSimulator:
    """Simulates various life decisions and their impact on FI timeline."""

    def __init__(self, config: Optional[SimulationConfig] = None):
        self.config = config or SimulationConfig()

    def _project_years_to_fi(
        self,
        investments: float,
        annual_savings: float,
        annual_expenses: float,
    ) -> Optional[int]:
        """Project years to FI given current parameters."""
        fi_number = annual_expenses / self.config.withdrawal_rate
        if annual_expenses <= 0:
            return 0
        if investments >= fi_number:
            return 0
        if annual_savings <= 0:
            return None

        balance = investments
        for year in range(1, self.config.max_projection_years + 1):
            balance += annual_savings
            balance *= (1 + self.config.annual_investment_growth)
            if balance >= fi_number:
                return year
        return None

    def simulate(
        self,
        scenario: Scenario,
        income: float,
        expenses: float,
        investments: float,
        savings: float,
        debt: float = 0.0,
    ) -> SimulationResult:
        """Run a single scenario simulation against current baseline."""
        net_worth = investments - debt
        baseline_fi = expenses / self.config.withdrawal_rate
        baseline_years = self._project_years_to_fi(investments, savings, expenses)

        # Apply scenario modifications
        new_income = income
        new_expenses = expenses
        new_investments = investments
        new_savings = savings
        new_debt = debt
        one_time_impact = 0.0

        if scenario.type == ScenarioType.INCREASE_SIP:
            increase_amount = scenario.parameters.get("monthly_increase", 0) * 12
            new_savings = savings + increase_amount
            new_expenses = expenses - increase_amount

        elif scenario.type == ScenarioType.DECREASE_SIP:
            decrease_amount = scenario.parameters.get("monthly_decrease", 0) * 12
            new_savings = max(0, savings - decrease_amount)
            new_expenses = expenses + decrease_amount

        elif scenario.type == ScenarioType.LARGE_PURCHASE:
            purchase_cost = scenario.parameters.get("cost", 0)
            one_time_impact = -purchase_cost
            ongoing_cost = scenario.parameters.get("ongoing_monthly_cost", 0) * 12
            new_expenses = expenses + ongoing_cost
            new_investments = max(0, investments - purchase_cost)  # Purchase reduces investable assets

        elif scenario.type == ScenarioType.SALARY_INCREASE:
            increase_amount = scenario.parameters.get("annual_increase", 0)
            savings_rate = savings / max(income, 1)
            new_income = income + increase_amount
            additional_savings = increase_amount * scenario.parameters.get("savings_percent", savings_rate)
            new_savings = savings + additional_savings

        elif scenario.type == ScenarioType.EXPENSE_REDUCTION:
            reduction_amount = scenario.parameters.get("annual_reduction", 0)
            new_expenses = max(0, expenses - reduction_amount)
            new_savings = savings + reduction_amount

        elif scenario.type == ScenarioType.CAREER_CHANGE:
            income_change = scenario.parameters.get("income_change", 0)
            expense_change = scenario.parameters.get("expense_change", 0)
            new_income = income + income_change
            new_expenses = expenses + expense_change
            new_savings = max(0, new_income - new_expenses)

        elif scenario.type == ScenarioType.DEBT_REPAYMENT:
            repayment_amount = scenario.parameters.get("lump_sum", 0)
            monthly_savings_from_debt = scenario.parameters.get("monthly_savings", 0) * 12
            new_debt = max(0, debt - repayment_amount)
            new_investments = investments - repayment_amount
            new_savings = savings + monthly_savings_from_debt

        elif scenario.type == ScenarioType.WINDFALL:
            windfall_amount = scenario.parameters.get("amount", 0)
            invest_percent = scenario.parameters.get("invest_percent", 1.0)
            new_investments = investments + (windfall_amount * invest_percent)

        new_net_worth = new_investments - new_debt
        net_worth_impact = new_net_worth - net_worth

        # Calculate new FI metrics
        new_fi_number = new_expenses / self.config.withdrawal_rate
        new_years = self._project_years_to_fi(new_investments, new_savings, new_expenses)

        # Calculate acceleration/delay
        fi_acceleration = None
        fi_delay = None
        is_improvement = False

        if baseline_years is not None and new_years is not None:
            diff = baseline_years - new_years
            if diff > 0:
                fi_acceleration = diff
                is_improvement = True
            elif diff < 0:
                fi_delay = -diff
        elif baseline_years is None and new_years is not None:
            fi_acceleration = None
            is_improvement = True
        elif baseline_years is not None and new_years is None:
            fi_delay = None

        return SimulationResult(
            scenario_label=scenario.label,
            scenario_type=scenario.type.value,
            fi_acceleration_years=fi_acceleration,
            fi_delay_years=fi_delay,
            net_worth_impact=round(net_worth_impact, 2),
            new_fi_number=round(new_fi_number, 2),
            new_years_to_fi=new_years,
            original_years_to_fi=baseline_years,
            is_improvement=is_improvement,
            details={
                "original_income": income,
                "new_income": new_income,
                "original_expenses": expenses,
                "new_expenses": new_expenses,
                "original_investments": investments,
                "new_investments": new_investments,
                "original_savings": savings,
                "new_savings": new_savings,
                "original_debt": debt,
                "new_debt": new_debt,
                "one_time_impact": one_time_impact,
                "withdrawal_rate": self.config.withdrawal_rate,
                "annual_growth": self.config.annual_investment_growth,
            },
        )

    def simulate_multiple(
        self,
        scenarios: List[Scenario],
        income: float,
        expenses: float,
        investments: float,
        savings: float,
        debt: float = 0.0,
    ) -> List[SimulationResult]:
        """Run multiple scenarios and return sorted results."""
        results = []
        for scenario in scenarios:
            result = self.simulate(scenario, income, expenses, investments, savings, debt)
            results.append(result)

        results.sort(key=lambda r: (
            -(r.fi_acceleration_years if r.fi_acceleration_years is not None else 0)
        ))
        return results