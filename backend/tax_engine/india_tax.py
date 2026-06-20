"""India Tax Engine - Calculates tax for old and new regime with optimization suggestions."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class TaxRegime(str, Enum):
    """Indian tax regimes."""
    OLD = "old"
    NEW = "new"


@dataclass
class TaxProfile:
    """User's tax profile for India."""
    annual_income: float
    regime: TaxRegime = TaxRegime.NEW
    age: int = 30
    is_senior_citizen: bool = False
    is_very_senior_citizen: bool = False

    # Deductions (Old regime)
    section_80c: float = 0.0  # Max 1.5L (PPF, ELSS, life insurance, tuition, etc.)
    section_80d: float = 0.0  # Health insurance premium
    section_80ccd_1b: float = 0.0  # NPS additional (max 50K)
    section_24b: float = 0.0  # Home loan interest
    section_80e: float = 0.0  # Education loan interest
    section_80g: float = 0.0  # Donations
    section_80tta: float = 0.0  # Savings interest (max 10K)
    section_80ttb: float = 0.0  # Senior citizen savings interest (max 50K)
    hra_exemption: float = 0.0  # HRA exemption
    lta_exemption: float = 0.0  # Leave travel allowance
    standard_deduction: float = 50000.0  # Standard deduction
    professional_tax: float = 2500.0  # Professional tax

    # New regime deductions
    nps_employer_contribution: float = 0.0  # Employer NPS contribution (sec 80CCD(2))


@dataclass
class TaxResult:
    """Result of tax calculation."""
    regime: str
    gross_income: float
    taxable_income: float
    total_deductions: float
    tax_before_cess: float
    education_cess: float
    total_tax: float
    effective_tax_rate: float
    income_after_tax: float
    tax_brackets: List[Dict]
    breakdown: Dict[str, float]


@dataclass
class TaxOptimizationSuggestion:
    """Suggestion for tax optimization."""
    suggestion: str
    potential_savings: float
    section: Optional[str] = None
    description: str = ""


class IndiaTaxEngine:
    """Calculates Indian income tax and provides optimization suggestions."""

    def __init__(self):
        # New regime tax slabs (FY 2024-25)
        self._new_regime_slabs = [
            (0, 300000, 0.0),
            (300000, 600000, 0.05),
            (600000, 900000, 0.10),
            (900000, 1200000, 0.15),
            (1200000, 1500000, 0.20),
            (1500000, float('inf'), 0.30),
        ]

        # Old regime tax slabs for < 60 years
        self._old_regime_slabs_regular = [
            (0, 250000, 0.0),
            (250000, 500000, 0.05),
            (500000, 1000000, 0.20),
            (1000000, float('inf'), 0.30),
        ]

        # Old regime tax slabs for senior citizens (60-80)
        self._old_regime_slabs_senior = [
            (0, 300000, 0.0),
            (300000, 500000, 0.05),
            (500000, 1000000, 0.20),
            (1000000, float('inf'), 0.30),
        ]

        # Old regime tax slabs for very senior citizens (80+)
        self._old_regime_slabs_very_senior = [
            (0, 500000, 0.0),
            (500000, 1000000, 0.20),
            (1000000, float('inf'), 0.30),
        ]

    def _get_tax_slabs(self, profile: TaxProfile) -> List[tuple]:
        """Get applicable tax slabs based on age and regime."""
        if profile.regime == TaxRegime.NEW:
            return self._new_regime_slabs
        else:
            if profile.is_very_senior_citizen:
                return self._old_regime_slabs_very_senior
            elif profile.is_senior_citizen:
                return self._old_regime_slabs_senior
            else:
                return self._old_regime_slabs_regular

    def _calculate_deductions(self, profile: TaxProfile) -> float:
        """Calculate total deductions for old regime."""
        if profile.regime == TaxRegime.NEW:
            # New regime has limited deductions
            deductions = 0.0
            deductions += min(profile.nps_employer_contribution, 75000)  # 80CCD(2)
            return deductions
        else:
            deductions = 0.0

            # Section 80C (max 1.5L)
            deductions += min(profile.section_80c, 150000)

            # Section 80D (health insurance)
            deductions += min(profile.section_80d, 50000)  # Basic limit
            if profile.is_senior_citizen or profile.is_very_senior_citizen:
                deductions += min(profile.section_80d, 50000)  # Additional for seniors

            # Section 80CCD(1B) - NPS additional
            deductions += min(profile.section_80ccd_1b, 50000)

            # Section 24(b) - Home loan interest (max 2L for self-occupied)
            deductions += min(profile.section_24b, 200000)

            # Section 80E - Education loan interest (no limit)
            deductions += profile.section_80e

            # Section 80G - Donations
            deductions += profile.section_80g

            # Section 80TTA/80TTB - Savings interest
            if profile.is_senior_citizen or profile.is_very_senior_citizen:
                deductions += min(profile.section_80ttb, 50000)
            else:
                deductions += min(profile.section_80tta, 10000)

            # Standard deduction
            deductions += profile.standard_deduction

            # Professional tax
            deductions += profile.professional_tax

            return deductions

    def calculate(self, profile: TaxProfile) -> TaxResult:
        """Calculate tax based on profile."""
        if profile.annual_income < 0:
            raise ValueError("Income cannot be negative")

        gross_income = profile.annual_income

        # Apply HRA and LTA exemptions for old regime
        if profile.regime == TaxRegime.OLD:
            gross_income -= (profile.hra_exemption + profile.lta_exemption)

        # Calculate deductions
        total_deductions = self._calculate_deductions(profile)
        taxable_income = max(0, gross_income - total_deductions)

        # Calculate tax using slabs
        slabs = self._get_tax_slabs(profile)
        tax_before_cess = 0.0
        tax_brackets = []

        remaining = taxable_income
        for lower, upper, rate in slabs:
            if remaining <= 0:
                break
            bracket_income = min(remaining, upper - lower)
            bracket_tax = bracket_income * rate
            if bracket_income > 0:
                tax_brackets.append({
                    "from": lower,
                    "to": upper,
                    "rate": rate,
                    "income_in_bracket": bracket_income,
                    "tax": bracket_tax,
                })
            tax_before_cess += bracket_tax
            remaining -= bracket_income

        # Rebate under section 87A (for taxable income <= 7L in new regime, 5L in old)
        rebate = 0.0
        if profile.regime == TaxRegime.NEW and taxable_income <= 700000:
            rebate = tax_before_cess
        elif profile.regime == TaxRegime.OLD and taxable_income <= 500000:
            rebate = min(tax_before_cess, 12500)

        tax_after_rebate = max(0, tax_before_cess - rebate)

        # Education cess (4% of tax)
        education_cess = tax_after_rebate * 0.04

        # Health and education cess
        total_tax = tax_after_rebate + education_cess
        effective_tax_rate = total_tax / max(gross_income, 1)
        income_after_tax = gross_income - total_tax

        return TaxResult(
            regime=profile.regime.value,
            gross_income=round(gross_income, 2),
            taxable_income=round(taxable_income, 2),
            total_deductions=round(total_deductions, 2),
            tax_before_cess=round(tax_before_cess, 2),
            education_cess=round(education_cess, 2),
            total_tax=round(total_tax, 2),
            effective_tax_rate=round(effective_tax_rate, 4),
            income_after_tax=round(income_after_tax, 2),
            tax_brackets=tax_brackets,
            breakdown={
                "gross_income": gross_income,
                "total_deductions": total_deductions,
                "taxable_income": taxable_income,
                "tax_before_cess": tax_before_cess,
                "rebate_87a": rebate,
                "education_cess": education_cess,
                "total_tax": total_tax,
            },
        )

    def compare_regimes(self, profile_old: TaxProfile, profile_new: TaxProfile) -> Dict:
        """Compare tax under old and new regimes."""
        old_result = self.calculate(profile_old)
        new_result = self.calculate(profile_new)

        difference = old_result.total_tax - new_result.total_tax
        recommended_regime = TaxRegime.NEW.value if difference > 0 else TaxRegime.OLD.value

        return {
            "old_regime": {
                "taxable_income": old_result.taxable_income,
                "total_tax": old_result.total_tax,
                "effective_rate": old_result.effective_tax_rate,
            },
            "new_regime": {
                "taxable_income": new_result.taxable_income,
                "total_tax": new_result.total_tax,
                "effective_rate": new_result.effective_tax_rate,
            },
            "difference": round(difference, 2),
            "recommended_regime": recommended_regime,
            "savings_possible": round(abs(difference), 2),
        }

    def get_optimization_suggestions(self, profile: TaxProfile) -> List[TaxOptimizationSuggestion]:
        """Get personalized tax optimization suggestions."""
        suggestions = []

        # Check 80C utilization
        if profile.regime == TaxRegime.OLD:
            remaining_80c = max(0, 150000 - profile.section_80c)
            if remaining_80c > 0:
                suggestions.append(TaxOptimizationSuggestion(
                    suggestion=f"Utilize remaining ₹{remaining_80c:,.0f} under Section 80C",
                    potential_savings=remaining_80c * 0.30,
                    section="80C",
                    description="Invest in PPF, ELSS, or life insurance to claim deductions up to ₹1.5L.",
                ))

            # Check 80D
            if profile.section_80d < 50000:
                remaining_d = max(0, 50000 - profile.section_80d)
                suggestions.append(TaxOptimizationSuggestion(
                    suggestion=f"Claim health insurance premium under Section 80D (₹{remaining_d:,.0f} remaining)",
                    potential_savings=remaining_d * 0.20,
                    section="80D",
                    description="Health insurance premiums for self and family are deductible.",
                ))

            # Check NPS
            if profile.section_80ccd_1b < 50000:
                nps_remaining = max(0, 50000 - profile.section_80ccd_1b)
                suggestions.append(TaxOptimizationSuggestion(
                    suggestion=f"Invest in NPS under Section 80CCD(1B) for additional ₹{nps_remaining:,.0f} deduction",
                    potential_savings=nps_remaining * 0.30,
                    section="80CCD(1B)",
                    description="NPS offers additional deduction of up to ₹50,000 beyond 80C limit.",
                ))

            # Suggest switching regime
            if profile.section_80c < 50000 and profile.section_80d < 10000:
                suggestions.append(TaxOptimizationSuggestion(
                    suggestion="Consider switching to the New Tax Regime",
                    potential_savings=12500,
                    section="Regime",
                    description="If you have minimal deductions, the new regime with lower rates may be more beneficial.",
                ))

        # General suggestions
        if profile.regime == TaxRegime.NEW:
            suggestions.append(TaxOptimizationSuggestion(
                suggestion="The new regime offers lower tax rates but fewer deductions",
                potential_savings=0,
                description="Ensure you're not missing out on employer NPS contributions (80CCD(2)).",
            ))

        if not suggestions:
            suggestions.append(TaxOptimizationSuggestion(
                suggestion="Your tax profile appears optimized",
                potential_savings=0,
                description="Continue reviewing tax-saving investments annually.",
            ))

        return suggestions