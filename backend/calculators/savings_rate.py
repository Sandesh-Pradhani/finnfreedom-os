import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class SavingsRateConfig:
    """Configuration class for savings rate analysis.
    
    All values are configurable and no financial values are hardcoded in the formulas.
    """
    target_savings_rate: float = 0.20
    annual_investment_growth: float = 0.08
    withdrawal_rate: float = 0.04
    max_projection_years: int = 50
    tiers: Dict[str, float] = field(default_factory=lambda: {
        "Vulnerable": 0.0,
        "Stable": 0.10,
        "Healthy": 0.20,
        "Aggressive": 0.35,
        "Hyper-Accumulator": 0.50
    })


@dataclass
class SavingsRateAnalysisResult:
    savings_rate: float
    annual_savings: float
    tier: str
    target_savings_rate: float
    savings_gap: float
    years_to_fi_current: Optional[int]
    years_to_fi_target: Optional[int]
    years_saved: Optional[int]
    recommendations: List[str]


class SavingsRateAnalyzer:
    """Analyzes a user's savings rate and provides optimization projections."""

    def __init__(self, config: Optional[SavingsRateConfig] = None):
        self.config = config or SavingsRateConfig()

    def determine_tier(self, savings_rate: float) -> str:
        """Determines the user's financial tier based on savings rate."""
        sorted_tiers = sorted(self.config.tiers.items(), key=lambda x: x[1], reverse=True)
        for tier_name, threshold in sorted_tiers:
            if savings_rate >= threshold:
                return tier_name
        return "Vulnerable"

    def get_recommendations(self, tier: str, savings_rate: float) -> List[str]:
        """Provides actionable recommendations to optimize the savings rate."""
        recommendations = []
        if tier == "Vulnerable":
            recommendations.extend([
                "Establish a basic starter emergency fund of 1 month of living expenses.",
                "Track all daily expenses for 30 days to identify non-essential leakage.",
                "Create a zero-based budget to allocate every unit of income.",
                f"Aim to reach the next tier ('Stable') by saving at least {self.config.tiers['Stable'] * 100:.0f}% of income."
            ])
        elif tier == "Stable":
            recommendations.extend([
                "Build a full emergency fund covering 3-6 months of essential expenses.",
                "Automate a fixed savings transfer on your payday to pay yourself first.",
                "Review active subscriptions and recurring memberships to cut unused expenses.",
                f"Work towards a 'Healthy' savings rate of {self.config.tiers['Healthy'] * 100:.0f}% by shifting 1% more to savings every 6 months."
            ])
        elif tier == "Healthy":
            recommendations.extend([
                "Optimize tax efficiency using tax-deferred or tax-sheltered accounts.",
                "Direct any bonuses, raises, or windfalls directly into investments (avoid lifestyle inflation).",
                "Ensure your savings are invested in low-cost index funds or growth assets rather than cash.",
                f"Aim for the 'Aggressive' accumulator tier ({self.config.tiers['Aggressive'] * 100:.0f}%+) by auditing convenience spending."
            ])
        elif tier in ("Aggressive", "Hyper-Accumulator"):
            recommendations.extend([
                "Focus on wealth allocation optimization across diversified asset classes.",
                "Explore income scaling strategies, such as developing side ventures or professional skills.",
                "Perform a deep tax optimization audit to legally minimize long-term capital gains and income taxes.",
                "Model early retirement scenarios to align your asset drawdown strategy with your FI timeline."
            ])
        return recommendations

    def project_years_to_fi(
        self,
        current_investments: float,
        annual_savings: float,
        annual_expenses: float,
    ) -> Optional[int]:
        """Projects how many years it will take to reach the FI number."""
        if annual_expenses <= 0:
            return 0  # Already FI if no expenses

        fi_number = annual_expenses / self.config.withdrawal_rate
        if current_investments >= fi_number:
            return 0  # Already FI

        if annual_savings <= 0:
            return None  # Cannot reach FI if savings are 0 or negative

        projected_balance = current_investments
        for year in range(1, self.config.max_projection_years + 1):
            projected_balance += annual_savings
            projected_balance *= (1 + self.config.annual_investment_growth)
            if projected_balance >= fi_number:
                return year

        return None

    def analyze(
        self,
        income: float,
        expenses: float,
        current_investments: float = 0.0,
        custom_savings: Optional[float] = None
    ) -> SavingsRateAnalysisResult:
        """Analyzes savings rate and compares it with target projections.
        
        Args:
            income: Annual income.
            expenses: Annual expenses.
            current_investments: Current invested assets.
            custom_savings: Optional custom savings amount overrides (if different from income - expenses).
        """
        if income < 0 or expenses < 0 or current_investments < 0:
            raise ValueError("Financial inputs (income, expenses, current_investments) cannot be negative")

        # Determine annual savings
        annual_savings = custom_savings if custom_savings is not None else (income - expenses)
        if annual_savings < 0:
            logger.warning("Calculated annual savings is negative. Setting savings rate to 0.0.")
            savings_rate = 0.0
            annual_savings = 0.0
        else:
            savings_rate = (annual_savings / income) if income > 0 else 0.0

        # Enforce valid range for savings rate
        savings_rate = min(max(savings_rate, 0.0), 1.0)
        
        tier = self.determine_tier(savings_rate)
        savings_gap = max(0.0, self.config.target_savings_rate - savings_rate)

        # Projections
        years_to_fi_current = self.project_years_to_fi(
            current_investments=current_investments,
            annual_savings=annual_savings,
            annual_expenses=expenses
        )

        target_annual_savings = income * self.config.target_savings_rate
        target_expenses = max(0.0, income - target_annual_savings)
        years_to_fi_target = self.project_years_to_fi(
            current_investments=current_investments,
            annual_savings=target_annual_savings,
            annual_expenses=target_expenses
        )

        years_saved = None
        if years_to_fi_current is not None and years_to_fi_target is not None:
            years_saved = max(0, years_to_fi_current - years_to_fi_target)

        recommendations = self.get_recommendations(tier, savings_rate)

        return SavingsRateAnalysisResult(
            savings_rate=savings_rate,
            annual_savings=annual_savings,
            tier=tier,
            target_savings_rate=self.config.target_savings_rate,
            savings_gap=savings_gap,
            years_to_fi_current=years_to_fi_current,
            years_to_fi_target=years_to_fi_target,
            years_saved=years_saved,
            recommendations=recommendations
        )
