import pytest
from backend.financial_rules.wealth_allocation import WealthAllocationEngine, AllocationConfig, RiskProfile


def test_wealth_allocation_conservative():
    engine = WealthAllocationEngine()
    result = engine.recommend(
        risk_profile=RiskProfile.CONSERVATIVE,
        total_investable=1000000,
        age=40,
    )

    assert result.risk_profile == "conservative"
    assert result.total_portfolio == 1000000
    assert abs(sum(result.allocations.values()) - 1.0) < 0.01
    assert len(result.recommendations) > 0
    assert result.expected_annual_growth == 0.06


def test_wealth_allocation_balanced():
    engine = WealthAllocationEngine()
    result = engine.recommend(
        risk_profile=RiskProfile.BALANCED,
        total_investable=500000,
        age=35,
    )

    assert result.risk_profile == "balanced"
    assert abs(sum(result.allocations.values()) - 1.0) < 0.01
    assert result.expected_annual_growth == 0.09


def test_wealth_allocation_aggressive():
    engine = WealthAllocationEngine()
    result = engine.recommend(
        risk_profile=RiskProfile.AGGRESSIVE,
        total_investable=200000,
        age=25,
    )

    assert result.risk_profile == "aggressive"
    assert result.expected_annual_growth == 0.12
    assert result.allocations.get("equity", 0) > 0.2


def test_wealth_allocation_senior_age_adjustment():
    engine = WealthAllocationEngine()
    result_young = engine.recommend(RiskProfile.BALANCED, 1000000, age=30)
    result_old = engine.recommend(RiskProfile.BALANCED, 1000000, age=60)

    # Older age should have less equity
    young_equity = result_young.allocations.get("equity", 0)
    old_equity = result_old.allocations.get("equity", 0)
    assert old_equity <= young_equity


def test_wealth_allocation_with_goals():
    engine = WealthAllocationEngine()
    result = engine.recommend(
        risk_profile=RiskProfile.BALANCED,
        total_investable=1000000,
        age=35,
        goals=["retirement", "education"],
    )

    assert len(result.recommendations) > 0
    assert any("retirement" in r.lower() for r in result.recommendations)


def test_wealth_allocation_negative_input():
    engine = WealthAllocationEngine()
    with pytest.raises(ValueError):
        engine.recommend(RiskProfile.BALANCED, -100, age=30)


def test_wealth_allocation_custom_config():
    config = AllocationConfig(
        conservative={"cash": 0.5, "fd": 0.5, "debt": 0.0, "equity": 0.0, "gold": 0.0, "international": 0.0, "skill_investment": 0.0},
        balanced={"cash": 0.2, "fd": 0.2, "debt": 0.2, "equity": 0.2, "gold": 0.1, "international": 0.05, "skill_investment": 0.05},
        aggressive={"cash": 0.1, "fd": 0.05, "debt": 0.05, "equity": 0.5, "gold": 0.1, "international": 0.1, "skill_investment": 0.1},
    )
    engine = WealthAllocationEngine(config=config)
    result = engine.recommend(RiskProfile.CONSERVATIVE, 1000000)

    assert result.allocations.get("cash", 0) == 0.5
    assert result.allocations.get("equity", 0) == 0.0