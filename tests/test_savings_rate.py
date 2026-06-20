import pytest
from backend.calculators.savings_rate import SavingsRateAnalyzer, SavingsRateConfig


def test_savings_rate_analyzer_basic_calculation():
    analyzer = SavingsRateAnalyzer()
    result = analyzer.analyze(
        income=100000,
        expenses=75000,
        current_investments=10000
    )
    
    assert result.savings_rate == 0.25
    assert result.annual_savings == 25000
    assert result.tier == "Healthy"
    assert result.target_savings_rate == 0.20
    assert result.savings_gap == 0.0  # Already exceeding target of 20%
    assert result.years_to_fi_current is not None
    assert result.years_to_fi_target is not None
    assert len(result.recommendations) > 0


def test_savings_rate_analyzer_negative_savings():
    analyzer = SavingsRateAnalyzer()
    result = analyzer.analyze(
        income=50000,
        expenses=60000,  # spending more than earning
        current_investments=5000
    )
    
    assert result.savings_rate == 0.0
    assert result.annual_savings == 0.0
    assert result.tier == "Vulnerable"
    assert result.savings_gap == 0.20
    assert result.years_to_fi_current is None  # Cannot reach FI with 0 savings


def test_savings_rate_analyzer_zero_income():
    analyzer = SavingsRateAnalyzer()
    result = analyzer.analyze(
        income=0,
        expenses=0,
        current_investments=0
    )
    
    assert result.savings_rate == 0.0
    assert result.annual_savings == 0.0
    assert result.tier == "Vulnerable"
    assert result.years_to_fi_current == 0  # 0 expenses means already FI


def test_savings_rate_analyzer_validation():
    analyzer = SavingsRateAnalyzer()
    with pytest.raises(ValueError):
        analyzer.analyze(income=-1000, expenses=500)
        
    with pytest.raises(ValueError):
        analyzer.analyze(income=1000, expenses=-500)
        
    with pytest.raises(ValueError):
        analyzer.analyze(income=1000, expenses=500, current_investments=-10)


def test_savings_rate_analyzer_custom_config():
    custom_config = SavingsRateConfig(
        target_savings_rate=0.40,
        annual_investment_growth=0.10,
        withdrawal_rate=0.03,
        tiers={
            "Low": 0.0,
            "Medium": 0.25,
            "High": 0.45
        }
    )
    analyzer = SavingsRateAnalyzer(config=custom_config)
    result = analyzer.analyze(
        income=100000,
        expenses=60000,
        current_investments=50000
    )
    
    assert result.savings_rate == 0.40
    assert result.target_savings_rate == 0.40
    assert result.savings_gap == 0.0
    assert result.tier == "Medium"  # 40% is below High (45%) but above Medium (25%)


def test_savings_rate_analyzer_years_saved():
    # Target savings rate is 30%
    custom_config = SavingsRateConfig(target_savings_rate=0.30)
    analyzer = SavingsRateAnalyzer(config=custom_config)
    
    # User is currently saving 10%
    result = analyzer.analyze(
        income=100000,
        expenses=90000,
        current_investments=10000
    )
    
    assert result.savings_rate == 0.10
    assert result.savings_gap == pytest.approx(0.20)
    
    # Verify that saving at the target rate (30%) reaches FI faster than at 10%
    assert result.years_to_fi_current is not None
    assert result.years_to_fi_target is not None
    assert result.years_to_fi_current > result.years_to_fi_target
    assert result.years_saved is not None
    assert result.years_saved > 0
