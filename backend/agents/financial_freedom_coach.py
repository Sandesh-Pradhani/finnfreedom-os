"""Financial Freedom Coach - Combines all advisors and calculators into a comprehensive coaching experience."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any

from agents.finance_advisor import AdvisorInput, AdvisorResult, AdvisorRecommendation
from calculators.financial_freedom import FinancialFreedomCalculator
from calculators.net_worth import NetWorthTracker, Asset, Liability
from calculators.fi_projection import FIProjectionEngine, FIProjectionConfig
from calculators.savings_rate import SavingsRateAnalyzer, SavingsRateConfig
from simulation_engine.scenario_simulator import ScenarioSimulator, SimulationConfig, Scenario, ScenarioType
from tax_engine.india_tax import IndiaTaxEngine, TaxProfile, TaxRegime
from freedom_engine.freedom_roadmap import FreedomRoadmapEngine, RoadmapConfig
from financial_rules.wealth_allocation import WealthAllocationEngine, AllocationConfig, RiskProfile


@dataclass
class CoachResult:
    """Comprehensive coaching result combining all analyses."""
    overall_freedom_score: int
    freedom_stage: str
    summary: str
    financial_health: AdvisorResult
    fi_projection: Dict[str, Any]
    freedom_roadmap: Dict[str, Any]
    priority_actions: List[AdvisorRecommendation]
    assumptions: List[str]
    disclaimer: str


class FinancialFreedomCoach:
    """Comprehensive financial freedom coach combining all FreedomOS engines."""

    def __init__(self):
        self.disclaimer = (
            "FreedomOS provides educational financial tools and estimates. "
            "All projections are based on inputs and assumptions you provide. "
            "This is not financial advice. Consult a qualified financial advisor for personalized guidance."
        )

    def coach(self, inputs: AdvisorInput) -> CoachResult:
        """Run comprehensive financial freedom coaching session."""
        annual_income = inputs.monthly_income * 12
        annual_expenses = inputs.monthly_expenses * 12
        monthly_savings = max(0, inputs.monthly_income - inputs.monthly_expenses)

        # 1. Financial health assessment
        from agents.finance_advisor import FinanceAdvisor
        health = FinanceAdvisor().assess(inputs)

        # 2. FI projection
        fi_engine = FIProjectionEngine()
        fi_result = fi_engine.project(
            age=inputs.age,
            income=annual_income,
            expenses=annual_expenses,
            savings=monthly_savings,
            investments=inputs.current_investments,
            debt=inputs.total_debt,
        )

        # 3. Freedom roadmap
        roadmap_engine = FreedomRoadmapEngine()
        roadmap = roadmap_engine.generate(
            monthly_income=inputs.monthly_income,
            monthly_expenses=inputs.monthly_expenses,
            current_savings=inputs.current_savings,
            current_investments=inputs.current_investments,
            total_debt=inputs.total_debt,
            age=inputs.age,
            has_emergency_fund=inputs.emergency_fund_months >= 3,
        )

        # 4. Calculate freedom score
        freedom_score, freedom_stage = self._calculate_freedom_score(
            fi_result=fi_result,
            savings_rate=health.key_metrics.get("savings_rate", 0),
            emergency_months=inputs.emergency_fund_months,
            debt_to_income=health.key_metrics.get("debt_to_income", 0),
            net_worth=health.key_metrics.get("net_worth", 0),
            fi_number=fi_result.fi_number,
        )

        # 5. Priority actions (sorted from all recommendations)
        priority_actions = self._prioritize_actions(health.recommendations, fi_result)

        # 6. Summary
        summary = self._generate_summary(freedom_score, freedom_stage, fi_result, health.overall_health)

        return CoachResult(
            overall_freedom_score=freedom_score,
            freedom_stage=freedom_stage,
            summary=summary,
            financial_health=health,
            fi_projection={
                "fi_number": fi_result.fi_number,
                "current_net_worth": fi_result.current_net_worth,
                "years_to_fi": fi_result.years_to_fi,
                "fi_date": fi_result.fi_date,
                "savings_rate": fi_result.current_savings_rate,
                "sensitivity": fi_result.sensitivity_analysis,
                "assumptions_used": fi_result.assumptions,
            },
            freedom_roadmap={
                "current_phase": roadmap.current_phase,
                "overall_progress": roadmap.overall_progress,
                "phases": [{"name": p.phase, "status": p.status, "progress": p.progress_pct} for p in roadmap.phases],
                "estimated_fi_timeline": roadmap.estimated_fi_timeline,
                "tips": roadmap.personalized_tips,
            },
            priority_actions=priority_actions,
            assumptions=[
                "All calculations based on inputs provided",
                "4% withdrawal rate assumed for FI calculations",
                "8% annual investment growth assumed",
                "Returns are not guaranteed and will vary",
            ],
            disclaimer=self.disclaimer,
        )

    def _calculate_freedom_score(
        self,
        fi_result: Any,
        savings_rate: float,
        emergency_months: float,
        debt_to_income: float,
        net_worth: float,
        fi_number: float,
    ) -> tuple:
        """Calculate a 0-100 freedom score and determine stage."""
        score = 0

        # FI progress (weight: 40%)
        fi_progress = min(1.0, net_worth / max(fi_number, 1))
        score += int(fi_progress * 40)

        # Savings rate (weight: 25%)
        sr_score = min(1.0, savings_rate / 0.5) * 25
        score += int(sr_score)

        # Emergency fund (weight: 15%)
        ef_score = min(1.0, emergency_months / 6) * 15
        score += int(ef_score)

        # Debt management (weight: 20%)
        if debt_to_income <= 0:
            debt_score = 20
        elif debt_to_income <= 0.2:
            debt_score = 15
        elif debt_to_income <= 0.36:
            debt_score = 10
        elif debt_to_income <= 0.43:
            debt_score = 5
        else:
            debt_score = 0
        score += debt_score

        # Determine stage
        if score >= 90:
            stage = "Financial Freedom Achieved"
        elif score >= 75:
            stage = "Advanced - Nearly Free"
        elif score >= 55:
            stage = "Building Wealth"
        elif score >= 35:
            stage = "Getting Started"
        else:
            stage = "Foundation Stage"

        return score, stage

    def _prioritize_actions(
        self,
        recommendations: List[AdvisorRecommendation],
        fi_result: Any,
    ) -> List[AdvisorRecommendation]:
        """Sort and prioritize actions by urgency and impact."""
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        sorted_recs = sorted(recommendations, key=lambda r: priority_order.get(r.priority, 99))
        return sorted_recs[:5]  # Top 5

    def _generate_summary(
        self,
        freedom_score: int,
        freedom_stage: str,
        fi_result: Any,
        health: str,
    ) -> str:
        """Generate a personalized coaching summary."""
        if freedom_score >= 90:
            return (
                f"Freedom Score: {freedom_score}/100 - {freedom_stage}. "
                f"You have achieved or are very close to financial independence. "
                f"Focus on wealth preservation and tax optimization."
            )
        elif freedom_score >= 55:
            return (
                f"Freedom Score: {freedom_score}/100 - {freedom_stage}. "
                f"Your financial foundation is solid. "
                f"{'You are ' + str(fi_result.years_to_fi) + ' years from FI.' if fi_result.years_to_fi else 'Focus on increasing savings.'}"
            )
        else:
            return (
                f"Freedom Score: {freedom_score}/100 - {freedom_stage}. "
                f"Start by building your emergency fund and optimizing your savings rate. "
                f"Small consistent steps will build long-term wealth."
            )