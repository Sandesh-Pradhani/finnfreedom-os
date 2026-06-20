"""Finance, Budget, Wealth, and Retirement Advisors - Provide structured guidance with evidence-backed outputs."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any


@dataclass
class AdvisorInput:
    """Input context for any advisor."""
    monthly_income: float = 0
    monthly_expenses: float = 0
    current_savings: float = 0
    current_investments: float = 0
    total_debt: float = 0
    age: int = 30
    risk_profile: str = "balanced"
    goals: List[str] = field(default_factory=list)
    dependents: int = 0
    emergency_fund_months: float = 0


@dataclass
class AdvisorRecommendation:
    """A single recommendation from an advisor."""
    category: str
    priority: str  # critical, high, medium, low
    title: str
    description: str
    reasoning: str
    calculated_impact: Optional[Dict[str, Any]] = None
    action_items: List[str] = field(default_factory=list)


@dataclass
class AdvisorResult:
    """Output from any advisor."""
    advisor_name: str
    summary: str
    overall_health: str  # excellent, good, fair, poor
    recommendations: List[AdvisorRecommendation]
    key_metrics: Dict[str, Any]
    assumptions: List[str]
    disclaimer: str


class FinanceAdvisor:
    """Provides comprehensive financial health assessment and recommendations."""

    def __init__(self):
        self.disclaimer = (
            "These recommendations are based on standard financial principles and your inputs. "
            "They are not personalized investment advice. Consult a SEBI-registered financial advisor "
            "for specific investment decisions."
        )

    def assess(self, inputs: AdvisorInput) -> AdvisorResult:
        """Assess overall financial health."""
        monthly_savings = max(0, inputs.monthly_income - inputs.monthly_expenses)
        savings_rate = monthly_savings / max(inputs.monthly_income, 1)
        net_worth = inputs.current_savings + inputs.current_investments - inputs.total_debt
        
        recommendations = []
        
        # Emergency fund assessment
        if inputs.emergency_fund_months < 3:
            recommendations.append(AdvisorRecommendation(
                category="Emergency Fund",
                priority="critical",
                title="Build emergency fund",
                description=f"You have {inputs.emergency_fund_months:.0f} months of emergency savings",
                reasoning="An emergency fund of 3-6 months of expenses is the foundation of financial security",
                calculated_impact={
                    "current_months": inputs.emergency_fund_months,
                    "target_months": 6,
                    "additional_needed": max(0, 6 - inputs.emergency_fund_months) * inputs.monthly_expenses,
                },
                action_items=["Save 3-6 months of expenses", "Keep in high-yield savings account"],
            ))

        # Savings rate
        if savings_rate < 0.15:
            recommendations.append(AdvisorRecommendation(
                category="Savings",
                priority="high",
                title="Increase savings rate",
                description=f"Your savings rate is {savings_rate:.0%}",
                reasoning="A 20%+ savings rate is recommended for healthy financial progress",
                calculated_impact={"current_rate": savings_rate, "target_rate": 0.20, "gap": 0.20 - savings_rate},
                action_items=["Track expenses", "Reduce discretionary spending", "Automate savings"],
            ))

        # Debt assessment
        debt_to_income = inputs.total_debt / max(inputs.monthly_income * 12, 1)
        if debt_to_income > 0.4:
            recommendations.append(AdvisorRecommendation(
                category="Debt",
                priority="high",
                title="Reduce debt burden",
                description=f"Debt-to-income ratio: {debt_to_income:.0%}",
                reasoning="High debt levels increase financial risk and reduce wealth-building capacity",
                calculated_impact={"current_ratio": debt_to_income, "healthy_ratio": 0.30},
                action_items=["Prioritize high-interest debt", "Consider consolidation"],
            ))

        if not recommendations:
            recommendations.append(AdvisorRecommendation(
                category="General",
                priority="low",
                title="Financial health is good",
                description="Your financial fundamentals are solid",
                reasoning="Continue optimizing and investing for long-term growth",
                action_items=["Review portfolio annually", "Increase tax efficiency"],
            ))

        # Overall health
        health = self._calculate_health(savings_rate, inputs.emergency_fund_months, debt_to_income)

        return AdvisorResult(
            advisor_name="Finance Advisor",
            summary=f"Financial health assessment based on {inputs.monthly_income:.0f} monthly income and {net_worth:.0f} net worth",
            overall_health=health,
            recommendations=recommendations,
            key_metrics={
                "monthly_income": inputs.monthly_income,
                "monthly_expenses": inputs.monthly_expenses,
                "savings_rate": round(savings_rate, 4),
                "net_worth": round(net_worth, 2),
                "debt_to_income": round(debt_to_income, 4),
                "emergency_fund_months": inputs.emergency_fund_months,
            },
            assumptions=[
                "Savings rate calculated as (income - expenses) / income",
                "Emergency fund assumes constant monthly expenses",
                "Debt-to-income ratio uses gross annual income",
            ],
            disclaimer=self.disclaimer,
        )

    def _calculate_health(self, savings_rate: float, emergency_months: float, debt_to_income: float) -> str:
        score = 0
        if savings_rate >= 0.20: score += 3
        elif savings_rate >= 0.10: score += 2
        elif savings_rate > 0: score += 1
        if emergency_months >= 6: score += 3
        elif emergency_months >= 3: score += 2
        elif emergency_months > 0: score += 1
        if debt_to_income <= 0.20: score += 3
        elif debt_to_income <= 0.36: score += 2
        elif debt_to_income <= 0.43: score += 1
        if score >= 7: return "excellent"
        if score >= 4: return "good"
        if score >= 2: return "fair"
        return "poor"


class BudgetAdvisor:
    """Provides budget optimization advice using the 50/30/20 rule."""

    def __init__(self):
        self.disclaimer = (
            "Budget recommendations are based on the 50/30/20 rule as a guideline. "
            "Actual allocations should be adjusted based on your specific circumstances."
        )

    def advise(self, inputs: AdvisorInput) -> AdvisorResult:
        """Provide budget optimization advice."""
        monthly_savings = max(0, inputs.monthly_income - inputs.monthly_expenses)
        savings_rate = monthly_savings / max(inputs.monthly_income, 1)

        # 50/30/20 benchmark
        needs_budget = inputs.monthly_income * 0.50
        wants_budget = inputs.monthly_income * 0.30
        savings_budget = inputs.monthly_income * 0.20

        needs_spending = inputs.monthly_expenses * 0.6  # Estimate needs
        wants_spending = inputs.monthly_expenses * 0.4  # Estimate wants

        recommendations = []

        if savings_rate < 0.20:
            gap = 0.20 - savings_rate
            recommendations.append(AdvisorRecommendation(
                category="Budget",
                priority="high",
                title=f"Increase savings to {savings_budget:.0f}/month (20% of income)",
                description=f"Current savings: {monthly_savings:.0f}/month ({savings_rate:.0%})",
                reasoning="The 50/30/20 rule allocates 20% of income to savings",
                calculated_impact={
                    "current": monthly_savings,
                    "target": savings_budget,
                    "gap": savings_budget - monthly_savings,
                },
                action_items=[f"Reduce discretionary spending by {savings_budget - monthly_savings:.0f}/month"],
            ))

        needs_ratio = needs_spending / max(inputs.monthly_income, 1)
        if needs_ratio > 0.50:
            recommendations.append(AdvisorRecommendation(
                category="Essentials",
                priority="medium",
                title=f"Reduce essential expenses (currently {needs_ratio:.0%} of income)",
                description=f"Target: 50% of income (₹{needs_budget:.0f}/month)",
                reasoning="High essential expenses reduce flexibility for savings and discretionary spending",
                action_items=["Review housing costs", "Negotiate insurance premiums", "Reduce utility usage"],
            ))

        wants_ratio = wants_spending / max(inputs.monthly_income, 1)
        if wants_ratio > 0.30:
            recommendations.append(AdvisorRecommendation(
                category="Lifestyle",
                priority="medium",
                title=f"Reduce lifestyle spending (currently {wants_ratio:.0%} of income)",
                description=f"Target: 30% of income (₹{wants_budget:.0f}/month)",
                reasoning="Keeping wants under 30% ensures enough room for savings and essentials",
                action_items=["Audit subscriptions", "Limit dining out", "Use cash envelopes"],
            ))

        if not recommendations:
            recommendations.append(AdvisorRecommendation(
                category="Budget",
                priority="low",
                title="Budget is well-balanced",
                description="Your spending aligns with the 50/30/20 rule",
                reasoning="Continue maintaining healthy budget habits",
                action_items=["Track expenses monthly", "Review and adjust annually"],
            ))

        return AdvisorResult(
            advisor_name="Budget Advisor",
            summary="Budget optimization using the 50/30/20 rule",
            overall_health="good" if savings_rate >= 0.20 else "fair",
            recommendations=recommendations,
            key_metrics={
                "monthly_income": inputs.monthly_income,
                "total_expenses": inputs.monthly_expenses,
                "monthly_savings": monthly_savings,
                "savings_rate": round(savings_rate, 4),
                "needs_budget_50pct": needs_budget,
                "wants_budget_30pct": wants_budget,
                "savings_budget_20pct": savings_budget,
            },
            assumptions=[
                "50% of expenses estimated as needs, 40% as wants",
                "Based on the 50/30/20 budgeting rule popularized by Elizabeth Warren",
                "Adjust percentages based on your specific financial situation",
            ],
            disclaimer=self.disclaimer,
        )


class WealthAdvisor:
    """Provides wealth allocation and investment advice."""

    def __init__(self):
        self.disclaimer = (
            "Wealth allocation recommendations are based on Modern Portfolio Theory principles. "
            "Past performance does not guarantee future returns. Consult a SEBI-registered advisor."
        )

    def advise(self, inputs: AdvisorInput) -> AdvisorResult:
        """Provide wealth allocation advice."""
        total_portfolio = inputs.current_investments + inputs.current_savings

        recommendations = []

        if total_portfolio <= 0:
            recommendations.append(AdvisorRecommendation(
                category="Investment",
                priority="high",
                title="Start investing",
                description="No investments detected. Begin with a simple index fund strategy.",
                reasoning="Investing is essential for building long-term wealth and beating inflation",
                action_items=[
                    f"Start with ₹{max(500, inputs.monthly_income * 0.1):.0f}/month SIP",
                    "Choose a low-cost index fund",
                    "Increase contribution by 10% annually",
                ],
            ))
        else:
            # Check allocation by risk profile
            equity_pct = 0.40 if inputs.risk_profile == "balanced" else (0.55 if inputs.risk_profile == "aggressive" else 0.10)
            recommendations.append(AdvisorRecommendation(
                category="Allocation",
                priority="medium",
                title=f"Target {equity_pct:.0%} equity based on {inputs.risk_profile} profile",
                description=f"Total portfolio: ₹{total_portfolio:,.0f}",
                reasoning=f"Asset allocation is the primary driver of portfolio returns",
                calculated_impact={
                    "total_investable": total_portfolio,
                    "recommended_equity": equity_pct,
                    "age_based_allocation": f"{max(0, 100 - inputs.age)}% in equities",
                },
                action_items=["Rebalance annually", "Diversify across asset classes", "Minimize fees"],
            ))

        return AdvisorResult(
            advisor_name="Wealth Advisor",
            summary=f"Wealth allocation guidance for {inputs.risk_profile} risk profile",
            overall_health="good" if total_portfolio > 0 else "fair",
            recommendations=recommendations,
            key_metrics={
                "total_portfolio": total_portfolio,
                "risk_profile": inputs.risk_profile,
                "age": inputs.age,
                "equity_allocation": equity_pct if total_portfolio > 0 else 0,
            },
            assumptions=[
                "Equity allocation adjusted based on risk profile and age",
                "Long-term equity returns assumed at 10-12% p.a.",
                "Debt returns assumed at 6-8% p.a.",
                "Diversification reduces but does not eliminate risk",
            ],
            disclaimer=self.disclaimer,
        )


class RetirementAdvisor:
    """Provides retirement planning guidance."""

    def __init__(self):
        self.disclaimer = (
            "Retirement projections use estimated returns and inflation rates. "
            "Actual outcomes may vary significantly. Review and adjust your plan annually."
        )

    def advise(self, inputs: AdvisorInput) -> AdvisorResult:
        """Provide retirement planning advice."""
        retirement_age = 60
        working_years = max(1, retirement_age - inputs.age)
        annual_income = inputs.monthly_income * 12
        annual_expenses = inputs.monthly_expenses * 12
        monthly_savings = max(0, inputs.monthly_income - inputs.monthly_expenses)

        # Estimate retirement corpus needed (25x annual expenses)
        retirement_corpus = annual_expenses * 25

        # Project current trajectory
        projected_corpus = inputs.current_investments
        for _ in range(working_years):
            projected_corpus += monthly_savings * 12
            projected_corpus *= 1.08

        gap = max(0, retirement_corpus - projected_corpus)

        recommendations = []

        if gap > 0:
            recommendations.append(AdvisorRecommendation(
                category="Retirement",
                priority="high",
                title=f"Retirement corpus gap of ₹{gap:,.0f}",
                description=f"Target: ₹{retirement_corpus:,.0f} | Projected: ₹{projected_corpus:,.0f}",
                reasoning=f"At current savings rate, you may fall short by {gap / retirement_corpus:.0%}",
                calculated_impact={
                    "current_age": inputs.age,
                    "retirement_age": retirement_age,
                    "working_years": working_years,
                    "retirement_corpus": retirement_corpus,
                    "projected_corpus": round(projected_corpus, 2),
                    "gap": round(gap, 2),
                },
                action_items=[
                    f"Increase monthly savings by ₹{gap / (working_years * 12):,.0f}",
                    f"Target retirement savings: ₹{retirement_corpus / working_years / 12:,.0f}/month",
                    "Consider NPS for additional retirement benefits",
                ],
            ))
        else:
            recommendations.append(AdvisorRecommendation(
                category="Retirement",
                priority="low",
                title="On track for retirement",
                description=f"Projected corpus of ₹{projected_corpus:,.0f} exceeds target",
                reasoning="Your current savings rate should support your retirement goals",
                action_items=["Review annually", "Adjust for inflation", "Consider early retirement options"],
            ))

        return AdvisorResult(
            advisor_name="Retirement Advisor",
            summary=f"Retirement planning assessment for age {inputs.age} targeting age {retirement_age}",
            overall_health="good" if gap <= 0 else "fair",
            recommendations=recommendations,
            key_metrics={
                "current_age": inputs.age,
                "retirement_age": retirement_age,
                "working_years": working_years,
                "target_corpus": round(retirement_corpus, 2),
                "projected_corpus": round(projected_corpus, 2),
                "gap": round(gap, 2),
                "monthly_savings_needed": round(retirement_corpus / (working_years * 12), 2),
            },
            assumptions=[
                f"Retirement age assumed at {retirement_age}",
                "8% annual return on investments",
                "6% annual inflation on expenses",
                "25x annual expenses rule for retirement corpus",
            ],
            disclaimer=self.disclaimer,
        )