"""Freedom Roadmap Engine - Generates personalized financial independence roadmaps."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class RoadmapPhase(str, Enum):
    """Phases of the Financial Freedom Roadmap."""
    EMERGENCY_FUND = "Phase 1: Emergency Fund"
    DEBT_REDUCTION = "Phase 2: Debt Reduction"
    INVESTMENT_AUTOMATION = "Phase 3: Investment Automation"
    INCOME_EXPANSION = "Phase 4: Income Expansion"
    FINANCIAL_INDEPENDENCE = "Phase 5: Financial Independence"
    WEALTH_PRESERVATION = "Phase 6: Wealth Preservation"


@dataclass
class RoadmapConfig:
    """Configuration for personalized roadmap generation."""
    withdrawal_rate: float = 0.04
    annual_investment_growth: float = 0.08
    emergency_fund_months: int = 6
    emergency_fund_target: float = 0.0  # Will be calculated from expenses


@dataclass
class RoadmapStep:
    """A single step within a roadmap phase."""
    title: str
    description: str
    estimated_duration: str
    priority: str  # high, medium, low
    action_items: List[str]


@dataclass
class RoadmapPhaseDetail:
    """Detailed information about a roadmap phase."""
    phase: str
    status: str  # completed, in_progress, pending
    summary: str
    target: str
    progress_pct: float
    steps: List[RoadmapStep]


@dataclass
class RoadmapResult:
    """Complete personalized roadmap result."""
    current_phase: str
    overall_progress: float
    phases: List[RoadmapPhaseDetail]
    estimated_fi_timeline: str
    key_metrics: Dict[str, float]
    personalized_tips: List[str]


class FreedomRoadmapEngine:
    """Generates a personalized 6-phase roadmap to financial independence."""

    def __init__(self, config: Optional[RoadmapConfig] = None):
        self.config = config or RoadmapConfig()

    def generate(
        self,
        monthly_income: float,
        monthly_expenses: float,
        current_savings: float,
        current_investments: float,
        total_debt: float,
        age: int = 30,
        has_emergency_fund: bool = False,
    ) -> RoadmapResult:
        """Generate personalized financial freedom roadmap."""
        annual_income = monthly_income * 12
        annual_expenses = monthly_expenses * 12
        savings_rate = (annual_income - annual_expenses) / max(annual_income, 1)
        net_worth = current_investments + current_savings - total_debt
        fi_number = annual_expenses / self.config.withdrawal_rate

        # Calculate emergency fund target
        emergency_target = monthly_expenses * self.config.emergency_fund_months

        # Determine current phase
        current_phase, overall_progress = self._determine_current_phase(
            has_emergency_fund=has_emergency_fund,
            current_savings=current_savings,
            emergency_target=emergency_target,
            total_debt=total_debt,
            annual_income=annual_income,
            current_investments=current_investments,
            fi_number=fi_number,
        )

        # Calculate FI timeline
        fi_timeline = self._estimate_fi_timeline(
            current_investments=current_investments,
            annual_savings=max(0, annual_income - annual_expenses),
            annual_expenses=annual_expenses,
            fi_number=fi_number,
        )

        # Generate phases
        phases = self._generate_phases(
            has_emergency_fund=has_emergency_fund,
            current_savings=current_savings,
            emergency_target=emergency_target,
            total_debt=total_debt,
            annual_income=annual_income,
            monthly_income=monthly_income,
            current_investments=current_investments,
            fi_number=fi_number,
            age=age,
            savings_rate=savings_rate,
        )

        # Generate personalized tips
        tips = self._generate_tips(
            has_emergency_fund=has_emergency_fund,
            total_debt=total_debt,
            current_investments=current_investments,
            savings_rate=savings_rate,
            age=age,
        )

        return RoadmapResult(
            current_phase=current_phase.value if isinstance(current_phase, RoadmapPhase) else current_phase,
            overall_progress=overall_progress,
            phases=phases,
            estimated_fi_timeline=fi_timeline,
            key_metrics={
                "monthly_income": monthly_income,
                "monthly_expenses": monthly_expenses,
                "savings_rate": round(savings_rate, 4),
                "net_worth": round(net_worth, 2),
                "fi_number": round(fi_number, 2),
                "emergency_fund_target": round(emergency_target, 2),
                "debt_to_income_ratio": round(total_debt / max(annual_income, 1), 4),
            },
            personalized_tips=tips,
        )

    def _determine_current_phase(
        self,
        has_emergency_fund: bool,
        current_savings: float,
        emergency_target: float,
        total_debt: float,
        annual_income: float,
        current_investments: float,
        fi_number: float,
    ) -> tuple:
        """Determine which phase the user is currently in."""
        # Check if FI is achieved
        if current_investments >= fi_number * 0.9:
            return RoadmapPhase.WEALTH_PRESERVATION, 0.90
        if current_investments >= fi_number * 0.75:
            return RoadmapPhase.FINANCIAL_INDEPENDENCE, 0.75

        # Check investment automation
        monthly_savings = max(0, annual_income / 12 - (annual_income - current_investments * 0.08) / 12)
        if current_investments > annual_income * 0.5:
            return RoadmapPhase.INCOME_EXPANSION, 0.55

        if current_investments > 0:
            return RoadmapPhase.INVESTMENT_AUTOMATION, 0.40

        # Check debt
        debt_to_income = total_debt / max(annual_income, 1)
        if total_debt > 0 and debt_to_income > 0.3:
            return RoadmapPhase.DEBT_REDUCTION, 0.25

        # Check emergency fund
        if has_emergency_fund or current_savings >= emergency_target:
            return RoadmapPhase.DEBT_REDUCTION, 0.15

        return RoadmapPhase.EMERGENCY_FUND, 0.05

    def _estimate_fi_timeline(
        self,
        current_investments: float,
        annual_savings: float,
        annual_expenses: float,
        fi_number: float,
    ) -> str:
        """Estimate how long until FI."""
        if annual_expenses <= 0:
            return "Already FI (no expenses)"
        if current_investments >= fi_number:
            return "Already FI"
        if annual_savings <= 0:
            return "Not on track (negative savings)"

        balance = current_investments
        for year in range(1, 61):
            balance += annual_savings
            balance *= (1 + self.config.annual_investment_growth)
            if balance >= fi_number:
                return f"~{year} years"

        return "50+ years"

    def _generate_phases(
        self,
        has_emergency_fund: bool,
        current_savings: float,
        emergency_target: float,
        total_debt: float,
        annual_income: float,
        monthly_income: float,
        current_investments: float,
        fi_number: float,
        age: int,
        savings_rate: float,
    ) -> List[RoadmapPhaseDetail]:
        """Generate all 6 phases with personalized details."""
        phases = []

        # Phase 1: Emergency Fund
        ef_progress = min(1.0, current_savings / max(emergency_target, 1)) if has_emergency_fund else min(0.5, current_savings / max(emergency_target, 1))
        ef_status = "completed" if has_emergency_fund or current_savings >= emergency_target else ("in_progress" if current_savings > 0 else "pending")
        phases.append(RoadmapPhaseDetail(
            phase=RoadmapPhase.EMERGENCY_FUND.value,
            status=ef_status,
            summary=f"Build {self.config.emergency_fund_months}-month emergency fund",
            target=f"₹{emergency_target:,.0f} (${emergency_target:,.0f})",
            progress_pct=round(ef_progress * 100, 1),
            steps=[
                RoadmapStep(
                    title="Set savings goal",
                    description=f"Save {self.config.emergency_fund_months} months of expenses = ₹{emergency_target:,.0f}",
                    estimated_duration="3-6 months",
                    priority="high",
                    action_items=[
                        f"Set aside ₹{emergency_target / 6:,.0f} per month for 6 months",
                        "Open a high-yield savings account",
                        "Automate monthly transfers",
                    ],
                ),
                RoadmapStep(
                    title="Build to target",
                    description="Reach full emergency fund target",
                    estimated_duration="6-12 months",
                    priority="high",
                    action_items=[
                        "Track progress monthly",
                        "Use windfalls to accelerate",
                        "Do not invest emergency fund",
                    ],
                ),
            ],
        ))

        # Phase 2: Debt Reduction
        debt_to_income = total_debt / max(annual_income, 1)
        debt_progress = min(1.0, max(0, 1 - (total_debt / max(annual_income * 0.5, 1)))) if total_debt > 0 else 1.0
        debt_status = "completed" if total_debt <= 0 else ("in_progress" if debt_to_income < 0.3 else "pending")
        phases.append(RoadmapPhaseDetail(
            phase=RoadmapPhase.DEBT_REDUCTION.value,
            status=debt_status,
            summary="Eliminate high-interest debt",
            target=f"₹0 debt (currently ₹{total_debt:,.0f})",
            progress_pct=round(debt_progress * 100, 1),
            steps=[
                RoadmapStep(
                    title="List all debts",
                    description="Document all debts with interest rates",
                    estimated_duration="1 week",
                    priority="high",
                    action_items=[
                        "List all debts with balances and rates",
                        "Identify high-interest debt (>10%)",
                        "Choose debt snowball or avalanche method",
                    ],
                ),
                RoadmapStep(
                    title="Pay down high-interest debt",
                    description=f"Target: eliminate ₹{total_debt:,.0f} in total debt",
                    estimated_duration="6-24 months",
                    priority="high",
                    action_items=[
                        "Pay minimum on all debts",
                        "Put extra payments on highest interest debt",
                        "Consider debt consolidation if rates >15%",
                    ],
                ),
            ],
        ))

        # Phase 3: Investment Automation
        monthly_savings = max(0, (annual_income - (annual_income - current_investments * 0.08)) / 12)
        inv_progress = min(1.0, current_investments / max(annual_income * 0.5, 1)) if current_investments > 0 else 0.0
        inv_status = "in_progress" if current_investments > 0 else "pending"
        if current_investments > annual_income * 0.5:
            inv_status = "completed"
        phases.append(RoadmapPhaseDetail(
            phase=RoadmapPhase.INVESTMENT_AUTOMATION.value,
            status=inv_status,
            summary="Set up automated investment system",
            target=f"Invest 20%+ of income (₹{monthly_income * 0.2:,.0f}/month)",
            progress_pct=round(inv_progress * 100, 1),
            steps=[
                RoadmapStep(
                    title="Set up SIP/auto-invest",
                    description="Automate monthly investments",
                    estimated_duration="1 month",
                    priority="high",
                    action_items=[
                        f"Set up monthly SIP of ₹{monthly_income * 0.2:,.0f}",
                        "Choose low-cost index funds/ETFs",
                        "Automate on payday",
                    ],
                ),
                RoadmapStep(
                    title="Diversify portfolio",
                    description="Build a diversified investment portfolio",
                    estimated_duration="3-6 months",
                    priority="medium",
                    action_items=[
                        f"Target corpus: ₹{fi_number:,.0f}",
                        "Allocate across equity, debt, gold",
                        "Rebalance annually",
                    ],
                ),
            ],
        ))

        # Phase 4: Income Expansion
        income_status = "completed" if savings_rate > 0.5 else ("in_progress" if savings_rate > 0.3 else "pending")
        phases.append(RoadmapPhaseDetail(
            phase=RoadmapPhase.INCOME_EXPANSION.value,
            status=income_status,
            summary="Increase income through skills and side ventures",
            target="Increase income by 20-50%",
            progress_pct=round(min(1.0, savings_rate / 0.5) * 100, 1),
            steps=[
                RoadmapStep(
                    title="Skill development",
                    description="Invest in high-ROI skills",
                    estimated_duration="6-12 months",
                    priority="medium",
                    action_items=[
                        "Identify skills that increase earning potential",
                        "Allocate 5-10% of income to skill investment",
                        "Pursue certifications or advanced training",
                    ],
                ),
                RoadmapStep(
                    title="Side income",
                    description="Build additional income streams",
                    estimated_duration="12-24 months",
                    priority="medium",
                    action_items=[
                        "Explore freelancing or consulting",
                        "Build digital products or content",
                        "Consider rental or dividend income",
                    ],
                ),
            ],
        ))

        # Phase 5: Financial Independence
        fi_progress = min(1.0, current_investments / max(fi_number, 1))
        fi_status = "completed" if current_investments >= fi_number else ("in_progress" if fi_progress > 0.3 else "pending")
        phases.append(RoadmapPhaseDetail(
            phase=RoadmapPhase.FINANCIAL_INDEPENDENCE.value,
            status=fi_status,
            summary=f"Reach FI number of ₹{fi_number:,.0f}",
            target=f"₹{fi_number:,.0f} invested corpus",
            progress_pct=round(fi_progress * 100, 1),
            steps=[
                RoadmapStep(
                    title="Track FI progress",
                    description=f"Current: ₹{current_investments:,.0f} / ₹{fi_number:,.0f}",
                    estimated_duration="Ongoing",
                    priority="high",
                    action_items=[
                        f"Maintain {savings_rate:.0%}+ savings rate",
                        "Review portfolio quarterly",
                        "Minimize lifestyle inflation",
                    ],
                ),
                RoadmapStep(
                    title="Plan withdrawal strategy",
                    description="Prepare for withdrawal phase",
                    estimated_duration="1-2 years before FI",
                    priority="medium",
                    action_items=[
                        "Develop withdrawal strategy (3-4% rule)",
                        "Consider bucket strategy for market cycles",
                        "Plan healthcare and insurance costs",
                    ],
                ),
            ],
        ))

        # Phase 6: Wealth Preservation
        wp_status = "completed" if current_investments >= fi_number * 1.2 else ("in_progress" if current_investments >= fi_number else "pending")
        phases.append(RoadmapPhaseDetail(
            phase=RoadmapPhase.WEALTH_PRESERVATION.value,
            status=wp_status,
            summary="Preserve and manage wealth for long-term security",
            target="Sustain wealth through market cycles",
            progress_pct=round(min(1.0, current_investments / max(fi_number * 1.2, 1)) * 100, 1),
            steps=[
                RoadmapStep(
                    title="Asset protection",
                    description="Protect accumulated wealth",
                    estimated_duration="Ongoing",
                    priority="high",
                    action_items=[
                        "Maintain adequate insurance coverage",
                        "Create estate plan and will",
                        "Diversify across asset classes and geographies",
                    ],
                ),
                RoadmapStep(
                    title="Tax-efficient withdrawal",
                    description="Optimize withdrawals for tax efficiency",
                    estimated_duration="Ongoing",
                    priority="medium",
                    action_items=[
                        "Plan withdrawals to minimize tax",
                        "Consider Roth conversion ladders if applicable",
                        "Review and adjust asset allocation annually",
                    ],
                ),
            ],
        ))

        return phases

    def _generate_tips(
        self,
        has_emergency_fund: bool,
        total_debt: float,
        current_investments: float,
        savings_rate: float,
        age: int,
    ) -> List[str]:
        """Generate personalized financial tips."""
        tips = []

        if not has_emergency_fund:
            tips.append("Building your emergency fund is the single most important first step.")

        if total_debt > 0:
            tips.append("Every rupee in high-interest debt repayment gives a guaranteed return equal to the interest rate.")

        if savings_rate < 0.20:
            tips.append(f"Your savings rate is {savings_rate:.0%}. Aim for 20%+ to build wealth effectively.")

        if savings_rate >= 0.50:
            tips.append(f"Excellent savings rate of {savings_rate:.0%}! You're on track for rapid FI.")

        if age < 35 and current_investments > 0:
            tips.append("Your young age is your biggest advantage. Stay aggressive with equity investments.")

        if age > 50 and current_investments > 0:
            tips.append("Consider gradually shifting to a more conservative allocation as you approach retirement.")

        if not tips:
            tips.append("You're on a solid financial path. Keep optimizing and stay consistent.")

        return tips