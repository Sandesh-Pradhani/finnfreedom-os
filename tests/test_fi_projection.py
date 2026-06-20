import pytest
from backend.calculators.fi_projection import FIProjectionEngine, FIProjectionConfig


def test_fi_projection_basic():
    engine = FIProjectionEngine()
    result = engine.project(
        age=30,
        income=120000,
        expenses=40000,
        savings=20000,
        investments=300000,
        debt=50000,
    )

    assert result.fi_number == 1000000
    assert result.current_net_worth == 250000
    assert result.annual_expenses == 40000
    assert result.years_to_fi is not None
    assert result.years_to_fi > 0
    assert result.fi_date is not None
    assert result.current_age == 30
    assert result.fi_age is not None
    assert len(result.projection_table) > 0
    assert len(result.assumptions) > 0
    assert len(result.recommendations) > 0


def test_fi_projection_already_fi():
    engine = FIProjectionEngine()
    result = engine.project(
        age=30,
        income=100000,
        expenses=30000,
        savings=30000,
        investments=1000000,  # Already at FI number (30k / 0.04 = 750k)
        debt=0,
    )

    assert result.years_to_fi == 0
    assert result.fi_date is not None


def test_fi_projection_zero_expenses():
    engine = FIProjectionEngine()
    result = engine.project(
        age=30,
        income=100000,
        expenses=0,
        savings=30000,
        investments=0,
        debt=0,
    )

    assert result.fi_number == 0
    assert result.years_to_fi == 0


def test_fi_projection_no_savings():
    engine = FIProjectionEngine()
    result = engine.project(
        age=30,
        income=100000,
        expenses=100000,
        savings=0,
        investments=0,
        debt=0,
    )

    assert result.years_to_fi is None
    assert "insufficient" in result.recommendations[0].lower()


def test_fi_projection_negative_inputs():
    engine = FIProjectionEngine()
    with pytest.raises(ValueError):
        engine.project(age=30, income=-100, expenses=0, savings=0, investments=0)


def test_fi_projection_custom_config():
    config = FIProjectionConfig(
        withdrawal_rate=0.03,
        annual_investment_growth=0.10,
        max_projection_years=40,
    )
    engine = FIProjectionEngine(config=config)
    result = engine.project(
        age=25,
        income=80000,
        expenses=35000,
        savings=15000,
        investments=50000,
        debt=0,
    )

    assert result.assumptions["withdrawal_rate"] == 0.03
    assert result.assumptions["annual_investment_growth"] == 0.10


def test_fi_projection_config_validation():
    with pytest.raises(ValueError):
        FIProjectionConfig(withdrawal_rate=-0.04)

    with pytest.raises(ValueError):
        FIProjectionConfig(withdrawal_rate=1.5)

    with pytest.raises(ValueError):
        FIProjectionConfig(max_projection_years=-5)