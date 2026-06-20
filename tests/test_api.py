import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_assumptions_endpoint():
    response = client.get("/api/v1/assumptions")
    assert response.status_code == 200
    data = response.json()
    assert "withdrawal_rate" in data
    assert "annual_investment_growth" in data
    assert "tax_regime" in data


def test_analyze_savings_rate_api_success():
    payload = {
        "income": 120000,
        "expenses": 90000,
        "current_investments": 10000,
        "target_savings_rate": 0.30
    }
    response = client.post("/api/v1/savings-rate/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["savings_rate"] == 0.25
    assert data["annual_savings"] == 30000
    assert data["tier"] == "Healthy"
    assert len(data["recommendations"]) > 0


def test_analyze_savings_rate_api_invalid_values():
    payload = {"income": -120000, "expenses": 90000}
    response = client.post("/api/v1/savings-rate/analyze", json=payload)
    assert response.status_code == 422


def test_net_worth_api():
    payload = {
        "assets": [
            {"name": "Cash", "category": "cash", "value": 50000},
            {"name": "Stocks", "category": "investments", "value": 200000}
        ],
        "liabilities": [
            {"name": "Mortgage", "category": "mortgage", "amount": 150000}
        ]
    }
    response = client.post("/api/v1/net-worth/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["current_net_worth"] == 100000
    assert data["total_assets"] == 250000
    assert data["total_liabilities"] == 150000


def test_fi_projection_api():
    payload = {
        "age": 30,
        "income": 120000,
        "expenses": 40000,
        "savings": 20000,
        "investments": 300000,
        "debt": 50000
    }
    response = client.post("/api/v1/fi-project/project", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["fi_number"] == 1000000
    assert data["years_to_fi"] is not None
    assert len(data["projection_table"]) > 0
    assert len(data["recommendations"]) > 0


def test_scenario_simulator_api():
    payload = {
        "income": 100000,
        "expenses": 60000,
        "investments": 100000,
        "savings": 40000,
        "debt": 0,
        "scenarios": [
            {
                "type": "increase_sip",
                "label": "Increase SIP by 5000/month",
                "parameters": {"monthly_increase": 5000}
            },
            {
                "type": "salary_increase",
                "label": "Salary increase of 20000",
                "parameters": {"annual_increase": 20000, "savings_percent": 0.5}
            }
        ]
    }
    response = client.post("/api/v1/simulations/what-if", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) == 2


def test_tax_calculation_api():
    payload = {
        "annual_income": 1200000,
        "regime": "new",
        "age": 30
    }
    response = client.post("/api/v1/tax/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["regime"] == "new"
    assert data["total_tax"] >= 0
    assert len(data["optimization_suggestions"]) >= 0


def test_tax_regime_comparison_api():
    payload = {
        "annual_income": 1200000,
        "regime": "old",
        "age": 30,
        "section_80c": 150000,
        "section_80d": 25000
    }
    response = client.post("/api/v1/tax/compare-regimes", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "old_regime" in data
    assert "new_regime" in data
    assert "recommended_regime" in data


def test_wealth_allocation_api():
    payload = {
        "risk_profile": "balanced",
        "total_investable": 1000000,
        "age": 35,
        "goals": ["retirement"]
    }
    response = client.post("/api/v1/allocation/recommend", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["risk_profile"] == "balanced"
    assert abs(sum(data["allocations"].values()) - 1.0) < 0.01


def test_expense_audit_api():
    payload = {
        "monthly_income": 50000,
        "expenses": [
            {"name": "Rent", "category": "housing", "monthly_amount": 15000, "is_essential": True, "is_recurring": True},
            {"name": "Netflix", "category": "subscriptions", "monthly_amount": 500, "is_recurring": True},
            {"name": "Dining", "category": "food", "monthly_amount": 3000}
        ]
    }
    response = client.post("/api/v1/expenses/audit", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["total_monthly_expenses"] > 0
    assert len(data["recommendations"]) > 0


def test_roadmap_api():
    payload = {
        "monthly_income": 100000,
        "monthly_expenses": 60000,
        "current_savings": 50000,
        "current_investments": 200000,
        "total_debt": 100000,
        "age": 30,
        "has_emergency_fund": False
    }
    response = client.post("/api/v1/roadmap/generate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["current_phase"] is not None
    assert len(data["phases"]) == 6
    assert len(data["personalized_tips"]) > 0


def test_finance_advisor_api():
    payload = {
        "monthly_income": 100000,
        "monthly_expenses": 80000,
        "current_savings": 20000,
        "current_investments": 50000,
        "total_debt": 200000,
        "age": 30,
        "risk_profile": "balanced",
        "emergency_fund_months": 1
    }
    response = client.post("/api/v1/advisor/finance", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["advisor_name"] == "Finance Advisor"
    assert len(data["recommendations"]) > 0
    assert len(data["assumptions"]) > 0


def test_budget_advisor_api():
    payload = {
        "monthly_income": 100000,
        "monthly_expenses": 85000
    }
    response = client.post("/api/v1/advisor/budget", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["advisor_name"] == "Budget Advisor"


def test_wealth_advisor_api():
    payload = {
        "monthly_income": 100000,
        "current_savings": 100000,
        "current_investments": 200000,
        "age": 30,
        "risk_profile": "aggressive"
    }
    response = client.post("/api/v1/advisor/wealth", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["advisor_name"] == "Wealth Advisor"


def test_retirement_advisor_api():
    payload = {
        "monthly_income": 100000,
        "monthly_expenses": 60000,
        "current_investments": 500000,
        "age": 30
    }
    response = client.post("/api/v1/advisor/retirement", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["advisor_name"] == "Retirement Advisor"


def test_coach_api():
    payload = {
        "monthly_income": 100000,
        "monthly_expenses": 60000,
        "current_savings": 50000,
        "current_investments": 200000,
        "total_debt": 50000,
        "age": 30,
        "risk_profile": "balanced",
        "emergency_fund_months": 3
    }
    response = client.post("/api/v1/coach", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["overall_freedom_score"] is not None
    assert data["freedom_stage"] is not None
    assert data["summary"] is not None
    assert len(data["assumptions"]) > 0


def test_scenario_types_endpoint():
    response = client.get("/api/v1/simulations/scenario-types")
    assert response.status_code == 200
    data = response.json()
    assert len(data["scenario_types"]) == 8


def test_financial_freedom_calculator_api():
    payload = {
        "age": 30,
        "salary": 120000,
        "expenses": 40000,
        "savings": 20000,
        "investments": 300000,
        "debt": 50000
    }
    response = client.post("/api/v1/financial-freedom/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["fi_number"] == 1000000
    assert data["net_worth"] == 250000


def test_financial_freedom_assumptions():
    response = client.get("/api/v1/financial-freedom/assumptions")
    assert response.status_code == 200
    data = response.json()
    assert "withdrawal_rate" in data
    assert "formula" in data