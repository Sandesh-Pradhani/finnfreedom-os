"""Wealth Allocation Engine - Provides asset allocation recommendations based on risk profile."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class RiskProfile(str, Enum):
    """Risk profiles for investment allocation."""
    CONSERVATIVE = "conservative"
    BALANCED = "balanced"
    AGGRESSIVE = "aggressive"


@dataclass
class AllocationConfig:
    """Configuration for allocation recommendations."""
    conservative: Dict[str, float] = field(default_factory=lambda: {
        "cash": 0.30,
        "fd": 0.35,
        "debt": 0.20,
        "equity": 0.10,
        "gold": 0.05,
        "international": 0.00,
        "skill_investment": 0.00,
    })
    balanced: Dict[str, float] = field(default_factory=lambda: {
        "cash": 0.10,
        "fd": 0.15,
        "debt": 0.15,
        "equity": 0.40,
        "gold": 0.10,
        "international": 0.05,
        "skill_investment": 0.05,
    })
    aggressive: Dict[str, float] = field(default_factory=lambda: {
        "cash": 0.05,
        "fd": 0.05,
        "debt": 0.05,
        "equity": 0.55,
        "gold": 0.05,
        "international": 0.15,
        "skill_investment": 0.10,
    })


@dataclass
class AllocationResult:
    """Result of wealth allocation analysis."""
    risk_profile: str
    total_portfolio: float
    allocations: Dict[str, float]
    allocation_amounts: Dict[str, float]
    expected_annual_growth: float
    recommendations: List[str]


class WealthAllocationEngine:
    """Recommends asset allocation based on risk profile and financial goals."""

    def __init__(self, config: Optional[AllocationConfig] = None):
        self.config = config or AllocationConfig()

    def _expected_growth(self, risk_profile: RiskProfile) -> float:
        """Estimate expected annual growth for a given risk profile."""
        growth_map = {
            RiskProfile.CONSERVATIVE: 0.06,
            RiskProfile.BALANCED: 0.09,
            RiskProfile.AGGRESSIVE: 0.12,
        }
        return growth_map.get(risk_profile, 0.07)

    def recommend(
        self,
        risk_profile: RiskProfile,
        total_investable: float,
        age: int = 30,
        goals: Optional[List[str]] = None,
    ) -> AllocationResult:
        """Recommend asset allocation based on risk profile."""
        if total_investable < 0:
            raise ValueError("Total investable amount cannot be negative")

        if risk_profile == RiskProfile.CONSERVATIVE:
            allocation = self.config.conservative
        elif risk_profile == RiskProfile.BALANCED:
            allocation = self.config.balanced
        else:
            allocation = self.config.aggressive

        # Age-based adjustment: shift equity to debt as age increases
        if age > 50:
            equity_reduction = min(0.5, (age - 50) * 0.02)
            if allocation.get("equity", 0) > 0:
                equity_allocation = allocation["equity"]
                shift = equity_allocation * equity_reduction
                allocation["equity"] = round(equity_allocation - shift, 4)
                allocation["debt"] = round(allocation.get("debt", 0) + shift, 4)
                allocation["fd"] = round(allocation.get("fd", 0) + shift * 0.5, 4)

        # Normalize to ensure allocations sum to 1
        total_allocation = sum(allocation.values())
        if total_allocation != 1.0:
            allocation = {k: v / total_allocation for k, v in allocation.items()}

        allocation_amounts = {
            k: round(v * total_investable, 2) for k, v in allocation.items()
        }

        expected_growth = self._expected_growth(risk_profile)

        recommendations = self._generate_recommendations(
            risk_profile=risk_profile,
            age=age,
            allocation=allocation,
            goals=goals or [],
        )

        return AllocationResult(
            risk_profile=risk_profile.value,
            total_portfolio=round(total_investable, 2),
            allocations=allocation,
            allocation_amounts=allocation_amounts,
            expected_annual_growth=expected_growth,
            recommendations=recommendations,
        )

    def _generate_recommendations(
        self,
        risk_profile: RiskProfile,
        age: int,
        allocation: Dict[str, float],
        goals: List[str],
    ) -> List[str]:
        """Generate allocation-specific recommendations."""
        recommendations = []

        equity_pct = allocation.get("equity", 0) + allocation.get("international", 0)
        debt_pct = allocation.get("debt", 0) + allocation.get("fd", 0)

        recommendations.append(
            f"Based on your {risk_profile.value} profile, allocate {equity_pct:.0%} to growth assets and {debt_pct:.0%} to fixed income."
        )

        if risk_profile == RiskProfile.CONSERVATIVE:
            recommendations.append(
                "Your conservative allocation prioritizes capital preservation. Consider fixed deposits and debt funds."
            )
        elif risk_profile == RiskProfile.BALANCED:
            recommendations.append(
                "Your balanced allocation provides growth with moderate risk. Review semi-annually."
            )
        elif risk_profile == RiskProfile.AGGRESSIVE:
            recommendations.append(
                "Your aggressive allocation targets maximum growth. Rebalance annually and maintain a long-term horizon."
            )

        if allocation.get("skill_investment", 0) > 0:
            recommendations.append(
                f"Invest {allocation['skill_investment']:.0%} in skill development to increase earning potential."
            )

        if age < 30:
            recommendations.append(
                "Your long investment horizon allows higher equity exposure. Stay invested through market cycles."
            )
        elif age > 55:
            recommendations.append(
                "Consider shifting more assets to fixed income as you approach retirement."
            )

        if "retirement" in [g.lower() for g in goals]:
            recommendations.append(
                "Since retirement is a goal, ensure your allocation includes tax-advantaged retirement accounts."
            )

        return recommendations