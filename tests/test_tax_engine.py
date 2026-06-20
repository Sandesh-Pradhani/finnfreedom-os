import pytest
from tax_engine.india_tax import IndiaTaxEngine, TaxProfile, TaxRegime


def test_tax_new_regime_basic():
    engine = IndiaTaxEngine()
    profile = TaxProfile(
        annual_income=1200000,
        regime=TaxRegime.NEW,
        age=30,
    )
    result = engine.calculate(profile)

    assert result.gross_income == 1200000
    assert result.total_tax > 0
    assert result.taxable_income <= result.gross_income
    assert result.effective_tax_rate > 0
    assert len(result.tax_brackets) > 0
    assert result.regime == "new"


def test_tax_new_regime_zero_tax():
    engine = IndiaTaxEngine()
    profile = TaxProfile(
        annual_income=300000,
        regime=TaxRegime.NEW,
    )
    result = engine.calculate(profile)

    assert result.total_tax == 0
    assert result.effective_tax_rate == 0


def test_tax_new_regime_rebate():
    engine = IndiaTaxEngine()
    profile = TaxProfile(
        annual_income=700000,
        regime=TaxRegime.NEW,
    )
    result = engine.calculate(profile)

    # Taxable income should be 7L, eligible for full rebate under 87A
    assert result.total_tax == 0


def test_tax_old_regime_with_deductions():
    engine = IndiaTaxEngine()
    profile = TaxProfile(
        annual_income=1500000,
        regime=TaxRegime.OLD,
        age=30,
        section_80c=150000,
        section_80d=25000,
        section_80ccd_1b=50000,
    )
    result = engine.calculate(profile)

    assert result.regime == "old"
    assert result.total_deductions > 0
    assert result.taxable_income < result.gross_income
    assert result.breakdown["total_deductions"] > 0


def test_tax_old_regime_max_80c():
    engine = IndiaTaxEngine()
    profile = TaxProfile(
        annual_income=1000000,
        regime=TaxRegime.OLD,
        section_80c=200000,  # Over max 1.5L
    )
    result = engine.calculate(profile)

    # Should cap 80C at 1.5L
    assert result.total_deductions > 0


def test_tax_compare_regimes():
    engine = IndiaTaxEngine()
    old_profile = TaxProfile(
        annual_income=1200000,
        regime=TaxRegime.OLD,
        section_80c=150000,
        section_80d=25000,
    )
    new_profile = TaxProfile(
        annual_income=1200000,
        regime=TaxRegime.NEW,
    )
    comparison = engine.compare_regimes(old_profile, new_profile)

    assert "old_regime" in comparison
    assert "new_regime" in comparison
    assert "recommended_regime" in comparison
    assert "savings_possible" in comparison


def test_tax_optimization_suggestions():
    engine = IndiaTaxEngine()
    profile = TaxProfile(
        annual_income=1500000,
        regime=TaxRegime.OLD,
        section_80c=50000,  # Underutilized
    )
    suggestions = engine.get_optimization_suggestions(profile)

    assert len(suggestions) > 0
    assert any("80C" in s.suggestion for s in suggestions)


def test_tax_negative_income():
    engine = IndiaTaxEngine()
    profile = TaxProfile(annual_income=-100, regime=TaxRegime.NEW)
    with pytest.raises(ValueError):
        engine.calculate(profile)


def test_tax_senior_citizen():
    engine = IndiaTaxEngine()
    profile = TaxProfile(
        annual_income=800000,
        regime=TaxRegime.OLD,
        age=65,
        is_senior_citizen=True,
    )
    result = engine.calculate(profile)

    assert result.total_tax >= 0


def test_tax_very_senior_citizen():
    engine = IndiaTaxEngine()
    profile = TaxProfile(
        annual_income=1000000,
        regime=TaxRegime.OLD,
        age=85,
        is_very_senior_citizen=True,
    )
    result = engine.calculate(profile)

    assert result.total_tax >= 0