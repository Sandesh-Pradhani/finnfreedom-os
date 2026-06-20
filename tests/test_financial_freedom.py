from backend.calculators.financial_freedom import FinancialFreedomCalculator


def test_financial_freedom_calculator_outputs_expected_metrics():
    calculator = FinancialFreedomCalculator(withdrawal_rate=0.04)
    result = calculator.calculate(
        age=30,
        salary=120000,
        expenses=40000,
        savings=20000,
        investments=300000,
        debt=50000,
    )

    assert result.net_worth == 250000
    assert result.annual_expenses == 40000
    assert result.fi_number == 1000000
    assert result.savings_rate == 0.16666666666666666
