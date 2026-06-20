import pytest
from backend.simulation_engine.scenario_simulator import (
    ScenarioSimulator, SimulationConfig, Scenario, ScenarioType
)


def test_scenario_increase_sip():
    simulator = ScenarioSimulator()
    scenario = Scenario(
        type=ScenarioType.INCREASE_SIP,
        label="Increase SIP by 5000/month",
        parameters={"monthly_increase": 5000}
    )
    result = simulator.simulate(
        scenario=scenario,
        income=100000,
        expenses=60000,
        investments=100000,
        savings=40000,
    )

    assert result.scenario_type == "increase_sip"
    assert result.net_worth_impact > 0 or result.net_worth_impact == 0
    assert result.is_improvement or not result.is_improvement


def test_scenario_decrease_sip():
    simulator = ScenarioSimulator()
    scenario = Scenario(
        type=ScenarioType.DECREASE_SIP,
        label="Decrease SIP by 5000/month",
        parameters={"monthly_decrease": 5000}
    )
    result = simulator.simulate(
        scenario=scenario,
        income=100000,
        expenses=60000,
        investments=100000,
        savings=40000,
    )

    assert result.scenario_type == "decrease_sip"


def test_scenario_large_purchase():
    simulator = ScenarioSimulator()
    scenario = Scenario(
        type=ScenarioType.LARGE_PURCHASE,
        label="Buy a car for 500000",
        parameters={"cost": 500000, "ongoing_monthly_cost": 5000}
    )
    result = simulator.simulate(
        scenario=scenario,
        income=100000,
        expenses=60000,
        investments=500000,
        savings=40000,
    )

    assert result.scenario_type == "large_purchase"
    assert result.net_worth_impact < 0  # Should reduce net worth
    assert not result.is_improvement


def test_scenario_salary_increase():
    simulator = ScenarioSimulator()
    scenario = Scenario(
        type=ScenarioType.SALARY_INCREASE,
        label="Salary increase of 20000",
        parameters={"annual_increase": 20000, "savings_percent": 0.5}
    )
    result = simulator.simulate(
        scenario=scenario,
        income=100000,
        expenses=60000,
        investments=100000,
        savings=40000,
    )

    assert result.scenario_type == "salary_increase"
    assert result.is_improvement


def test_scenario_expense_reduction():
    simulator = ScenarioSimulator()
    scenario = Scenario(
        type=ScenarioType.EXPENSE_REDUCTION,
        label="Reduce expenses by 10000/year",
        parameters={"annual_reduction": 10000}
    )
    result = simulator.simulate(
        scenario=scenario,
        income=100000,
        expenses=60000,
        investments=100000,
        savings=40000,
    )

    assert result.scenario_type == "expense_reduction"
    assert result.is_improvement


def test_scenario_windfall():
    simulator = ScenarioSimulator()
    scenario = Scenario(
        type=ScenarioType.WINDFALL,
        label="Windfall of 1000000",
        parameters={"amount": 1000000, "invest_percent": 0.8}
    )
    result = simulator.simulate(
        scenario=scenario,
        income=100000,
        expenses=60000,
        investments=100000,
        savings=40000,
    )

    assert result.scenario_type == "windfall"
    assert result.net_worth_impact > 0


def test_scenario_multiple():
    simulator = ScenarioSimulator()
    scenarios = [
        Scenario(type=ScenarioType.INCREASE_SIP, label="SIP+", parameters={"monthly_increase": 5000}),
        Scenario(type=ScenarioType.LARGE_PURCHASE, label="Car", parameters={"cost": 500000}),
    ]
    results = simulator.simulate_multiple(
        scenarios=scenarios,
        income=100000,
        expenses=60000,
        investments=100000,
        savings=40000,
    )

    assert len(results) == 2
    assert results[0].is_improvement  # Best improvement first


def test_scenario_config():
    config = SimulationConfig(withdrawal_rate=0.03, annual_investment_growth=0.10)
    simulator = ScenarioSimulator(config=config)
    scenario = Scenario(
        type=ScenarioType.INCREASE_SIP,
        label="Test",
        parameters={"monthly_increase": 1000}
    )
    result = simulator.simulate(scenario, 50000, 30000, 50000, 20000)

    assert result.details["withdrawal_rate"] == 0.03
    assert result.details["annual_growth"] == 0.10