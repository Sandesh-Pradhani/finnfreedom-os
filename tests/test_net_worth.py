import pytest
from backend.calculators.net_worth import NetWorthTracker, Asset, Liability


def test_net_worth_basic_calculation():
    tracker = NetWorthTracker()
    tracker.add_asset(Asset(name="Cash", category="cash", value=50000))
    tracker.add_asset(Asset(name="Stocks", category="investments", value=200000))
    tracker.add_liability(Liability(name="Mortgage", category="mortgage", amount=150000))

    result = tracker.calculate()

    assert result.total_assets == 250000
    assert result.total_liabilities == 150000
    assert result.current_net_worth == 100000
    assert "cash" in result.asset_breakdown
    assert "investments" in result.asset_breakdown
    assert "mortgage" in result.liability_breakdown


def test_net_worth_negative():
    tracker = NetWorthTracker()
    tracker.add_asset(Asset(name="Cash", category="cash", value=10000))
    tracker.add_liability(Liability(name="Loan", category="personal_loan", amount=50000))

    result = tracker.calculate()

    assert result.current_net_worth == -40000
    assert result.debt_to_net_worth_ratio is None  # Can't calculate for negative NW


def test_net_worth_zero():
    tracker = NetWorthTracker()
    result = tracker.calculate()

    assert result.current_net_worth == 0
    assert result.total_assets == 0
    assert result.total_liabilities == 0


def test_validation_negative_asset():
    tracker = NetWorthTracker()
    with pytest.raises(ValueError):
        tracker.add_asset(Asset(name="Bad", category="cash", value=-100))


def test_validation_negative_liability():
    tracker = NetWorthTracker()
    with pytest.raises(ValueError):
        tracker.add_liability(Liability(name="Bad", category="loan", amount=-100, interest_rate=0.05))


def test_validation_negative_interest():
    tracker = NetWorthTracker()
    with pytest.raises(ValueError):
        tracker.add_liability(Liability(name="Bad", category="loan", amount=100, interest_rate=-0.05))


def test_net_worth_history():
    tracker = NetWorthTracker()
    tracker.add_asset(Asset(name="Cash", category="cash", value=10000))
    tracker.record_snapshot()

    tracker.add_asset(Asset(name="Stocks", category="investments", value=50000))
    tracker.record_snapshot()

    result = tracker.calculate()
    assert len(result.net_worth_history) == 2
    assert result.net_worth_change_1y is not None