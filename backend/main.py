"""
FreedomOS Backend API - Financial Freedom Operating System
FastAPI application exposing all calculators, simulators, and advisors.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict

from calculators.financial_freedom import FinancialFreedomCalculator
from calculators.savings_rate import SavingsRateAnalyzer, SavingsRateConfig
from calculators.net_worth import NetWorthTracker, Asset, Liability
from calculators.fi_projection import FIProjectionEngine, FIProjectionConfig

from simulation_engine.scenario_simulator import (
    ScenarioSimulator, SimulationConfig, Scenario, ScenarioType
)
from tax_engine.india_tax import IndiaTaxEngine, TaxProfile, TaxRegime
from financial_rules.wealth_allocation import WealthAllocationEngine, AllocationConfig, RiskProfile
from financial_rules.expense_auditor import ExpenseAuditor, ExpenseItem, ExpenseCategory
from freedom_engine.freedom_roadmap import FreedomRoadmapEngine, RoadmapConfig
from agents.finance_advisor import AdvisorInput, FinanceAdvisor, BudgetAdvisor, WealthAdvisor, RetirementAdvisor
from agents.financial_freedom_coach import FinancialFreedomCoach

app = FastAPI(
    title="FreedomOS API",
    description="Financial Freedom Operating System - Open Source API for financial independence calculations",
    version="0.3.0",
)

# Enable CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ======================================================================
# Request/Response Models
# ======================================================================

class SavingsRateAnalysisPayload(BaseModel):
    income: float = Field(..., ge=0, description="Annual income")
    expenses: float = Field(..., ge=0, description="Annual expenses")
    current_investments: float = Field(0.0, ge=0, description="Current investment balance")
    custom_savings: Optional[float] = Field(None, ge=0, description="Optional custom savings override")
    target_savings_rate: Optional[float] = Field(None, gt=0, lt=1, description="Target savings rate")
    annual_investment_growth: Optional[float] = Field(None, ge=0, lt=1, description="Annual growth rate")
    withdrawal_rate: Optional[float] = Field(None, gt=0, lt=1, description="Withdrawal rate")
    max_projection_years: Optional[int] = Field(None, gt=0, description="Max years to project")


class FIProjectionPayload(BaseModel):
    age: Optional[int] = Field(None, ge=0, le=120, description="Current age")
    income: float = Field(..., ge=0, description="Annual income")
    expenses: float = Field(..., ge=0, description="Annual expenses")
    savings: float = Field(..., ge=0, description="Annual savings")
    investments: float = Field(..., ge=0, description="Current investments")
    debt: float = Field(0.0, ge=0, description="Total debt")
    withdrawal_rate: Optional[float] = Field(None, gt=0, lt=1, description="Withdrawal rate")
    annual_investment_growth: Optional[float] = Field(None, ge=0, lt=1, description="Annual growth rate")


class NetWorthPayload(BaseModel):
    assets: List[Dict] = Field(..., description="List of assets: [{name, category, value}]")
    liabilities: List[Dict] = Field(..., description="List of liabilities: [{name, category, amount, interest_rate}]")


class ScenarioPayload(BaseModel):
    type: str = Field(..., description="Scenario type")
    label: str = Field(..., description="Human-readable label")
    parameters: Dict[str, float] = Field(..., description="Scenario parameters")


class SimulatePayload(BaseModel):
    income: float = Field(..., ge=0, description="Annual income")
    expenses: float = Field(..., ge=0, description="Annual expenses")
    investments: float = Field(..., ge=0, description="Current investments")
    savings: float = Field(..., ge=0, description="Annual savings")
    debt: float = Field(0.0, ge=0, description="Total debt")
    scenarios: List[ScenarioPayload] = Field(..., description="Scenarios to simulate")


class TaxPayload(BaseModel):
    annual_income: float = Field(..., ge=0, description="Annual income")
    regime: str = Field("new", description="Tax regime: 'old' or 'new'")
    age: int = Field(30, ge=0, le=120, description="Age")
    section_80c: float = Field(0.0, ge=0, description="Section 80C deductions")
    section_80d: float = Field(0.0, ge=0, description="Section 80D deductions")
    section_80ccd_1b: float = Field(0.0, ge=0, description="NPS additional deduction")
    section_24b: float = Field(0.0, ge=0, description="Home loan interest")
    hra_exemption: float = Field(0.0, ge=0, description="HRA exemption")


class AllocationPayload(BaseModel):
    risk_profile: str = Field("balanced", description="Risk profile: conservative, balanced, aggressive")
    total_investable: float = Field(..., ge=0, description="Total investable amount")
    age: int = Field(30, ge=0, le=120, description="Age")
    goals: Optional[List[str]] = Field(None, description="Financial goals")


class ExpenseAuditPayload(BaseModel):
    monthly_income: float = Field(..., ge=0, description="Monthly income")
    expenses: List[Dict] = Field(..., description="List of expenses: [{name, category, monthly_amount, is_recurring, is_essential}]")


class AdvisorPayload(BaseModel):
    monthly_income: float = Field(..., ge=0, description="Monthly income")
    monthly_expenses: float = Field(0.0, ge=0, description="Monthly expenses")
    current_savings: float = Field(0.0, ge=0, description="Current savings")
    current_investments: float = Field(0.0, ge=0, description="Current investments")
    total_debt: float = Field(0.0, ge=0, description="Total debt")
    age: int = Field(30, ge=0, le=120, description="Age")
    risk_profile: str = Field("balanced", description="Risk profile")
    emergency_fund_months: float = Field(0.0, ge=0, description="Emergency fund in months")


class RoadmapPayload(BaseModel):
    monthly_income: float = Field(..., ge=0, description="Monthly income")
    monthly_expenses: float = Field(..., ge=0, description="Monthly expenses")
    current_savings: float = Field(0.0, ge=0, description="Current savings")
    current_investments: float = Field(0.0, ge=0, description="Current investments")
    total_debt: float = Field(0.0, ge=0, description="Total debt")
    age: int = Field(30, ge=0, le=120, description="Age")
    has_emergency_fund: bool = Field(False, description="Whether emergency fund is established")


# ======================================================================
# Health & Status
# ======================================================================

@app.get("/health")
def health():
    return {"status": "ok", "version": "0.3.0"}


@app.get("/api/v1/assumptions")
def get_assumptions():
    """Return all default assumptions used in calculations."""
    return {
        "withdrawal_rate": 0.04,
        "annual_investment_growth": 0.08,
        "annual_income_growth": 0.05,
        "annual_expense_growth": 0.03,
        "max_projection_years": 50,
        "emergency_fund_months": 6,
        "tax_regime": "new (FY 2024-25)",
    }


# ======================================================================
# Financial Freedom Calculator (Legacy)
# ======================================================================

@app.post("/api/v1/financial-freedom/calculate")
def calculate_financial_freedom(payload: dict):
    calculator = FinancialFreedomCalculator(
        withdrawal_rate=payload.get("withdrawal_rate", 0.04)
    )
    result = calculator.calculate(
        age=payload.get("age", 0),
        salary=payload.get("salary", 0),
        expenses=payload.get("expenses", 0),
        savings=payload.get("savings", 0),
        investments=payload.get("investments", 0),
        debt=payload.get("debt", 0),
    )
    return {
        "net_worth": result.net_worth,
        "savings_rate": result.savings_rate,
        "fi_number": result.fi_number,
        "annual_expenses": result.annual_expenses,
        "years_remaining": result.years_remaining,
        "fi_date_estimate": result.fi_date_estimate,
    }


@app.get("/api/v1/financial-freedom/assumptions")
def get_financial_freedom_assumptions():
    return {
        "withdrawal_rate": 0.04,
        "description": "The safe withdrawal rate determines your FI number (expenses / withdrawal_rate)",
        "formula": "FI Number = Annual Expenses / Withdrawal Rate",
    }


# ======================================================================
# Savings Rate
# ======================================================================

@app.post("/api/v1/savings-rate/analyze")
def analyze_savings_rate(payload: SavingsRateAnalysisPayload):
    try:
        config_args = {}
        if payload.target_savings_rate is not None:
            config_args["target_savings_rate"] = payload.target_savings_rate
        if payload.annual_investment_growth is not None:
            config_args["annual_investment_growth"] = payload.annual_investment_growth
        if payload.withdrawal_rate is not None:
            config_args["withdrawal_rate"] = payload.withdrawal_rate
        if payload.max_projection_years is not None:
            config_args["max_projection_years"] = payload.max_projection_years

        config = SavingsRateConfig(**config_args)
        analyzer = SavingsRateAnalyzer(config=config)

        result = analyzer.analyze(
            income=payload.income,
            expenses=payload.expenses,
            current_investments=payload.current_investments,
            custom_savings=payload.custom_savings
        )

        return {
            "savings_rate": result.savings_rate,
            "annual_savings": result.annual_savings,
            "tier": result.tier,
            "target_savings_rate": result.target_savings_rate,
            "savings_gap": result.savings_gap,
            "years_to_fi_current": result.years_to_fi_current,
            "years_to_fi_target": result.years_to_fi_target,
            "years_saved": result.years_saved,
            "recommendations": result.recommendations,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


# ======================================================================
# Net Worth
# ======================================================================

@app.post("/api/v1/net-worth/calculate")
def calculate_net_worth(payload: NetWorthPayload):
    try:
        tracker = NetWorthTracker()
        for asset in payload.assets:
            tracker.add_asset(Asset(
                name=asset.get("name", ""),
                category=asset.get("category", "other"),
                value=asset.get("value", 0),
            ))
        for liability in payload.liabilities:
            tracker.add_liability(Liability(
                name=liability.get("name", ""),
                category=liability.get("category", "other"),
                amount=liability.get("amount", 0),
                interest_rate=liability.get("interest_rate", 0),
            ))

        result = tracker.calculate()

        return {
            "current_net_worth": result.current_net_worth,
            "total_assets": result.total_assets,
            "total_liabilities": result.total_liabilities,
            "asset_breakdown": result.asset_breakdown,
            "liability_breakdown": result.liability_breakdown,
            "debt_to_net_worth_ratio": result.debt_to_net_worth_ratio,
            "net_worth_change_1y": result.net_worth_change_1y,
            "net_worth_change_pct_1y": result.net_worth_change_pct_1y,
            "recommendations": result.recommendations,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ======================================================================
# FI Projection
# ======================================================================

@app.post("/api/v1/fi-project/project")
def project_fi(payload: FIProjectionPayload):
    try:
        config = FIProjectionConfig()
        if payload.withdrawal_rate is not None:
            config.withdrawal_rate = payload.withdrawal_rate
        if payload.annual_investment_growth is not None:
            config.annual_investment_growth = payload.annual_investment_growth

        engine = FIProjectionEngine(config=config)
        result = engine.project(
            age=payload.age,
            income=payload.income,
            expenses=payload.expenses,
            savings=payload.savings,
            investments=payload.investments,
            debt=payload.debt,
        )

        return {
            "fi_number": result.fi_number,
            "current_net_worth": result.current_net_worth,
            "current_savings_rate": result.current_savings_rate,
            "annual_expenses": result.annual_expenses,
            "annual_income": result.annual_income,
            "years_to_fi": result.years_to_fi,
            "fi_date": result.fi_date,
            "fi_age": result.fi_age,
            "projection_table": result.projection_table,
            "assumptions": result.assumptions,
            "sensitivity_analysis": result.sensitivity_analysis,
            "recommendations": result.recommendations,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ======================================================================
# Scenario Simulator
# ======================================================================

@app.post("/api/v1/simulations/what-if")
def simulate_scenarios(payload: SimulatePayload):
    try:
        config = SimulationConfig()
        simulator = ScenarioSimulator(config=config)
        scenarios = [
            Scenario(type=ScenarioType(s.type), label=s.label, parameters=s.parameters)
            for s in payload.scenarios
        ]
        results = simulator.simulate_multiple(
            scenarios=scenarios,
            income=payload.income,
            expenses=payload.expenses,
            investments=payload.investments,
            savings=payload.savings,
            debt=payload.debt,
        )

        return {
            "results": [
                {
                    "scenario_label": r.scenario_label,
                    "scenario_type": r.scenario_type,
                    "fi_acceleration_years": r.fi_acceleration_years,
                    "fi_delay_years": r.fi_delay_years,
                    "net_worth_impact": r.net_worth_impact,
                    "new_fi_number": r.new_fi_number,
                    "new_years_to_fi": r.new_years_to_fi,
                    "original_years_to_fi": r.original_years_to_fi,
                    "is_improvement": r.is_improvement,
                    "details": r.details,
                }
                for r in results
            ]
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/v1/simulations/scenario-types")
def get_scenario_types():
    return {
        "scenario_types": [
            {"type": "increase_sip", "label": "Increase SIP", "description": "Increase monthly investments"},
            {"type": "decrease_sip", "label": "Decrease SIP", "description": "Decrease monthly investments"},
            {"type": "large_purchase", "label": "Large Purchase", "description": "One-time large purchase with potential ongoing costs"},
            {"type": "salary_increase", "label": "Salary Increase", "description": "Increase in annual income"},
            {"type": "expense_reduction", "label": "Expense Reduction", "description": "Reduce annual expenses"},
            {"type": "career_change", "label": "Career Change", "description": "Change in income and expenses due to career shift"},
            {"type": "debt_repayment", "label": "Debt Repayment", "description": "Pay down debt with lump sum"},
            {"type": "windfall", "label": "Windfall", "description": "Unexpected financial gain"},
        ]
    }


# ======================================================================
# Tax Engine
# ======================================================================

@app.post("/api/v1/tax/calculate")
def calculate_tax(payload: TaxPayload):
    try:
        engine = IndiaTaxEngine()
        regime = TaxRegime(payload.regime)
        profile = TaxProfile(
            annual_income=payload.annual_income,
            regime=regime,
            age=payload.age,
            section_80c=payload.section_80c,
            section_80d=payload.section_80d,
            section_80ccd_1b=payload.section_80ccd_1b,
            section_24b=payload.section_24b,
            hra_exemption=payload.hra_exemption,
        )
        result = engine.calculate(profile)
        suggestions = engine.get_optimization_suggestions(profile)

        return {
            "regime": result.regime,
            "gross_income": result.gross_income,
            "taxable_income": result.taxable_income,
            "total_deductions": result.total_deductions,
            "tax_before_cess": result.tax_before_cess,
            "education_cess": result.education_cess,
            "total_tax": result.total_tax,
            "effective_tax_rate": result.effective_tax_rate,
            "income_after_tax": result.income_after_tax,
            "tax_brackets": result.tax_brackets,
            "optimization_suggestions": [
                {"suggestion": s.suggestion, "potential_savings": s.potential_savings, "section": s.section, "description": s.description}
                for s in suggestions
            ],
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/tax/compare-regimes")
def compare_tax_regimes(payload: TaxPayload):
    try:
        engine = IndiaTaxEngine()

        old_profile = TaxProfile(
            annual_income=payload.annual_income,
            regime=TaxRegime.OLD,
            age=payload.age,
            section_80c=payload.section_80c,
            section_80d=payload.section_80d,
            section_80ccd_1b=payload.section_80ccd_1b,
            section_24b=payload.section_24b,
            hra_exemption=payload.hra_exemption,
        )
        new_profile = TaxProfile(
            annual_income=payload.annual_income,
            regime=TaxRegime.NEW,
            age=payload.age,
        )

        comparison = engine.compare_regimes(old_profile, new_profile)
        return comparison
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ======================================================================
# Wealth Allocation
# ======================================================================

@app.post("/api/v1/allocation/recommend")
def recommend_allocation(payload: AllocationPayload):
    try:
        engine = WealthAllocationEngine()
        result = engine.recommend(
            risk_profile=RiskProfile(payload.risk_profile),
            total_investable=payload.total_investable,
            age=payload.age,
            goals=payload.goals or [],
        )
        return {
            "risk_profile": result.risk_profile,
            "total_portfolio": result.total_portfolio,
            "allocations": result.allocations,
            "allocation_amounts": result.allocation_amounts,
            "expected_annual_growth": result.expected_annual_growth,
            "recommendations": result.recommendations,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ======================================================================
# Expense Auditor
# ======================================================================

@app.post("/api/v1/expenses/audit")
def audit_expenses(payload: ExpenseAuditPayload):
    try:
        auditor = ExpenseAuditor()
        expense_items = [
            ExpenseItem(
                name=e.get("name", ""),
                category=e.get("category", "other"),
                monthly_amount=e.get("monthly_amount", 0),
                is_recurring=e.get("is_recurring", False),
                is_essential=e.get("is_essential", False),
            )
            for e in payload.expenses
        ]
        result = auditor.audit(expense_items, monthly_income=payload.monthly_income)

        return {
            "total_monthly_expenses": result.total_monthly_expenses,
            "total_annual_expenses": result.total_annual_expenses,
            "expense_breakdown": result.expense_breakdown,
            "essential_expenses": result.essential_expenses,
            "discretionary_expenses": result.discretionary_expenses,
            "recurring_subscriptions": result.recurring_subscriptions,
            "spending_leaks": [
                {
                    "description": l.description,
                    "category": l.category,
                    "monthly_amount": l.monthly_amount,
                    "annual_amount": l.annual_amount,
                    "severity": l.severity,
                    "recommendation": l.recommendation,
                }
                for l in result.spending_leaks
            ],
            "savings_opportunity": result.savings_opportunity,
            "expense_to_income_ratio": result.expense_to_income_ratio,
            "housing_ratio": result.housing_ratio,
            "health_score": result.health_score,
            "recommendations": result.recommendations,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ======================================================================
# Freedom Roadmap
# ======================================================================

@app.post("/api/v1/roadmap/generate")
def generate_roadmap(payload: RoadmapPayload):
    try:
        engine = FreedomRoadmapEngine()
        result = engine.generate(
            monthly_income=payload.monthly_income,
            monthly_expenses=payload.monthly_expenses,
            current_savings=payload.current_savings,
            current_investments=payload.current_investments,
            total_debt=payload.total_debt,
            age=payload.age,
            has_emergency_fund=payload.has_emergency_fund,
        )
        return {
            "current_phase": result.current_phase,
            "overall_progress": result.overall_progress,
            "phases": [
                {
                    "phase": p.phase,
                    "status": p.status,
                    "summary": p.summary,
                    "target": p.target,
                    "progress_pct": p.progress_pct,
                    "steps": [
                        {
                            "title": s.title,
                            "description": s.description,
                            "estimated_duration": s.estimated_duration,
                            "priority": s.priority,
                            "action_items": s.action_items,
                        }
                        for s in p.steps
                    ],
                }
                for p in result.phases
            ],
            "estimated_fi_timeline": result.estimated_fi_timeline,
            "key_metrics": result.key_metrics,
            "personalized_tips": result.personalized_tips,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ======================================================================
# AI Advisors
# ======================================================================

@app.post("/api/v1/advisor/finance")
def get_finance_advice(payload: AdvisorPayload):
    try:
        inputs = AdvisorInput(
            monthly_income=payload.monthly_income,
            monthly_expenses=payload.monthly_expenses,
            current_savings=payload.current_savings,
            current_investments=payload.current_investments,
            total_debt=payload.total_debt,
            age=payload.age,
            risk_profile=payload.risk_profile,
            emergency_fund_months=payload.emergency_fund_months,
        )
        advisor = FinanceAdvisor()
        result = advisor.assess(inputs)
        return _format_advisor_result(result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/advisor/budget")
def get_budget_advice(payload: AdvisorPayload):
    try:
        inputs = AdvisorInput(
            monthly_income=payload.monthly_income,
            monthly_expenses=payload.monthly_expenses,
        )
        advisor = BudgetAdvisor()
        result = advisor.advise(inputs)
        return _format_advisor_result(result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/advisor/wealth")
def get_wealth_advice(payload: AdvisorPayload):
    try:
        inputs = AdvisorInput(
            monthly_income=payload.monthly_income,
            current_savings=payload.current_savings,
            current_investments=payload.current_investments,
            age=payload.age,
            risk_profile=payload.risk_profile,
        )
        advisor = WealthAdvisor()
        result = advisor.advise(inputs)
        return _format_advisor_result(result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/advisor/retirement")
def get_retirement_advice(payload: AdvisorPayload):
    try:
        inputs = AdvisorInput(
            monthly_income=payload.monthly_income,
            monthly_expenses=payload.monthly_expenses,
            current_investments=payload.current_investments,
            age=payload.age,
        )
        advisor = RetirementAdvisor()
        result = advisor.advise(inputs)
        return _format_advisor_result(result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/coach")
def get_coaching(payload: AdvisorPayload):
    try:
        inputs = AdvisorInput(
            monthly_income=payload.monthly_income,
            monthly_expenses=payload.monthly_expenses,
            current_savings=payload.current_savings,
            current_investments=payload.current_investments,
            total_debt=payload.total_debt,
            age=payload.age,
            risk_profile=payload.risk_profile,
            emergency_fund_months=payload.emergency_fund_months,
        )
        coach = FinancialFreedomCoach()
        result = coach.coach(inputs)
        return {
            "overall_freedom_score": result.overall_freedom_score,
            "freedom_stage": result.freedom_stage,
            "summary": result.summary,
            "financial_health": _format_advisor_result(result.financial_health),
            "fi_projection": result.fi_projection,
            "freedom_roadmap": result.freedom_roadmap,
            "priority_actions": [
                {
                    "category": r.category,
                    "priority": r.priority,
                    "title": r.title,
                    "description": r.description,
                    "reasoning": r.reasoning,
                    "calculated_impact": r.calculated_impact,
                    "action_items": r.action_items,
                }
                for r in result.priority_actions
            ],
            "assumptions": result.assumptions,
            "disclaimer": result.disclaimer,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


def _format_advisor_result(result):
    return {
        "advisor_name": result.advisor_name,
        "summary": result.summary,
        "overall_health": result.overall_health,
        "recommendations": [
            {
                "category": r.category,
                "priority": r.priority,
                "title": r.title,
                "description": r.description,
                "reasoning": r.reasoning,
                "calculated_impact": r.calculated_impact,
                "action_items": r.action_items,
            }
            for r in result.recommendations
        ],
        "key_metrics": result.key_metrics,
        "assumptions": result.assumptions,
        "disclaimer": result.disclaimer,
    }