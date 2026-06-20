"""Net Worth Tracker - Tracks assets, liabilities, and calculates net worth over time."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class Asset:
    """Represents a single asset."""
    name: str
    category: str  # cash, investments, property, vehicle, other
    value: float
    date_added: Optional[str] = None


@dataclass
class Liability:
    """Represents a single liability."""
    name: str
    category: str  # mortgage, car_loan, student_loan, credit_card, personal_loan, other
    amount: float
    interest_rate: float = 0.0
    date_added: Optional[str] = None


@dataclass
class NetWorthEntry:
    """Snapshot of net worth at a point in time."""
    date: str
    total_assets: float
    total_liabilities: float
    net_worth: float
    asset_breakdown: Dict[str, float]
    liability_breakdown: Dict[str, float]


@dataclass
class NetWorthResult:
    """Result of net worth analysis."""
    current_net_worth: float
    total_assets: float
    total_liabilities: float
    asset_breakdown: Dict[str, float]
    liability_breakdown: Dict[str, float]
    net_worth_history: List[NetWorthEntry]
    debt_to_net_worth_ratio: Optional[float]
    net_worth_change_1y: Optional[float]
    net_worth_change_pct_1y: Optional[float]
    recommendations: List[str]


class NetWorthTracker:
    """Tracks net worth over time and provides analysis."""

    def __init__(self):
        self.assets: List[Asset] = []
        self.liabilities: List[Liability] = []
        self.history: List[NetWorthEntry] = []

    def add_asset(self, asset: Asset) -> None:
        """Add an asset."""
        if asset.value < 0:
            raise ValueError("Asset value cannot be negative")
        self.assets.append(asset)

    def add_liability(self, liability: Liability) -> None:
        """Add a liability."""
        if liability.amount < 0:
            raise ValueError("Liability amount cannot be negative")
        if liability.interest_rate < 0:
            raise ValueError("Interest rate cannot be negative")
        self.liabilities.append(liability)

    def get_asset_breakdown(self) -> Dict[str, float]:
        """Get total assets by category."""
        breakdown: Dict[str, float] = {}
        for asset in self.assets:
            breakdown[asset.category] = breakdown.get(asset.category, 0.0) + asset.value
        return breakdown

    def get_liability_breakdown(self) -> Dict[str, float]:
        """Get total liabilities by category."""
        breakdown: Dict[str, float] = {}
        for liability in self.liabilities:
            breakdown[liability.category] = breakdown.get(liability.category, 0.0) + liability.amount
        return breakdown

    def calculate(self) -> NetWorthResult:
        """Calculate current net worth and provide analysis."""
        total_assets = sum(a.value for a in self.assets)
        total_liabilities = sum(l.amount for l in self.liabilities)
        current_net_worth = total_assets - total_liabilities

        asset_breakdown = self.get_asset_breakdown()
        liability_breakdown = self.get_liability_breakdown()

        # Calculate debt-to-net-worth ratio
        debt_to_net_worth = None
        if current_net_worth > 0:
            debt_to_net_worth = round(total_liabilities / current_net_worth, 4)

        # Calculate 1-year change if history exists
        net_worth_change_1y = None
        net_worth_change_pct_1y = None
        if len(self.history) >= 2:
            oldest = self.history[0]
            newest = self.history[-1]
            net_worth_change_1y = newest.net_worth - oldest.net_worth
            if oldest.net_worth != 0:
                net_worth_change_pct_1y = round(net_worth_change_1y / oldest.net_worth, 4)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            current_net_worth, total_assets, total_liabilities,
            asset_breakdown, liability_breakdown
        )

        return NetWorthResult(
            current_net_worth=round(current_net_worth, 2),
            total_assets=round(total_assets, 2),
            total_liabilities=round(total_liabilities, 2),
            asset_breakdown={k: round(v, 2) for k, v in asset_breakdown.items()},
            liability_breakdown={k: round(v, 2) for k, v in liability_breakdown.items()},
            net_worth_history=self.history,
            debt_to_net_worth_ratio=debt_to_net_worth,
            net_worth_change_1y=net_worth_change_1y,
            net_worth_change_pct_1y=net_worth_change_pct_1y,
            recommendations=recommendations,
        )

    def record_snapshot(self) -> None:
        """Record a net worth snapshot in history."""
        total_assets = sum(a.value for a in self.assets)
        total_liabilities = sum(l.amount for l in self.liabilities)
        net_worth = total_assets - total_liabilities

        entry = NetWorthEntry(
            date=datetime.now().strftime("%Y-%m-%d"),
            total_assets=round(total_assets, 2),
            total_liabilities=round(total_liabilities, 2),
            net_worth=round(net_worth, 2),
            asset_breakdown=self.get_asset_breakdown(),
            liability_breakdown=self.get_liability_breakdown(),
        )
        self.history.append(entry)

    def _generate_recommendations(
        self,
        net_worth: float,
        total_assets: float,
        total_liabilities: float,
        asset_breakdown: Dict[str, float],
        liability_breakdown: Dict[str, float],
    ) -> List[str]:
        """Generate net worth optimization recommendations."""
        recommendations = []

        if net_worth < 0:
            recommendations.append(
                "Your net worth is negative. Focus on paying down high-interest debt first."
            )
            recommendations.append(
                "Create a debt repayment plan prioritizing debts with interest rates above 10%."
            )
        elif net_worth == 0:
            recommendations.append(
                "Your net worth is zero. Start building an emergency fund of 3-6 months of expenses."
            )

        # Check emergency fund (cash/assets)
        cash_assets = asset_breakdown.get("cash", 0.0)
        if cash_assets <= 0 and net_worth > 0:
            recommendations.append(
                "No cash reserves detected. Build an emergency fund covering 3-6 months of expenses."
            )

        # Check debt levels
        if total_liabilities > 0:
            debt_ratio = total_liabilities / max(total_assets, 1)
            if debt_ratio > 0.5:
                recommendations.append(
                    f"Your debt-to-asset ratio is {debt_ratio:.1%}. Consider accelerating debt repayment to reduce financial risk."
                )

        # Check investment allocation
        investments = asset_breakdown.get("investments", 0.0)
        if investments <= 0 and net_worth > cash_assets * 6:
            recommendations.append(
                "No investments detected. After building an emergency fund, start investing in diversified assets."
            )

        # Positive reinforcement
        if net_worth > 0 and total_liabilities == 0:
            recommendations.append(
                "You have zero liabilities. Consider leveraging good debt (like a mortgage) to build wealth more efficiently."
            )

        if not recommendations:
            recommendations.append(
                "Your net worth is positive and well-balanced. Focus on increasing your savings rate to accelerate FI."
            )

        return recommendations