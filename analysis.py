"""
Strata Report Analysis - The Interpretation Layer

This is what differentiates from "just upload to ChatGPT":
- Red flag detection based on concrete thresholds
- Financial health scoring
- Risk assessment based on observable patterns
"""

from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class RiskLevel(Enum):
    GREEN = "green"
    YELLOW = "yellow"
    RED = "red"


@dataclass
class RedFlag:
    category: str
    severity: RiskLevel
    finding: str
    explanation: str
    impact: str


class StrataAnalyzer:
    """Interprets parsed strata data to generate actionable insights"""

    def __init__(self, parsed_data: dict):
        self.data = parsed_data
        self.red_flags: List[RedFlag] = []

    def analyze(self) -> dict:
        """Run full analysis suite"""
        self._check_capital_works_adequacy()
        self._check_levy_arrears()
        self._check_litigation_risk()
        self._check_insurance_adequacy()
        self._check_special_levies()
        self._check_fund_balance_trends()
        self._check_management_stability()

        return {
            "overall_risk": self._calculate_overall_risk(),
            "red_flags": [
                {
                    "category": flag.category,
                    "severity": flag.severity.value,
                    "finding": flag.finding,
                    "explanation": flag.explanation,
                    "impact": flag.impact
                }
                for flag in self.red_flags
            ],
            "summary": self._generate_summary()
        }

    def _check_capital_works_adequacy(self):
        """Capital works fund should be adequate for building age and size"""
        cw_balance = self.data.get("capital_works_balance", 0)
        total_lots = self.data.get("total_lots", 0)

        if total_lots == 0:
            return

        per_lot = cw_balance / total_lots

        # Rule of thumb: $2000-4000 per lot minimum for older buildings
        # This is conservative - newer buildings can get away with less
        if per_lot < 1000:
            self.red_flags.append(RedFlag(
                category="Capital Works Fund",
                severity=RiskLevel.RED,
                finding=f"${per_lot:,.0f} per lot in capital works fund",
                explanation="Critically low capital reserves. Major repairs may require special levies.",
                impact="High risk of unexpected special levies for urgent repairs (roof, lift, facade work)"
            ))
        elif per_lot < 2000:
            self.red_flags.append(RedFlag(
                category="Capital Works Fund",
                severity=RiskLevel.YELLOW,
                finding=f"${per_lot:,.0f} per lot in capital works fund",
                explanation="Below recommended capital reserves for most buildings.",
                impact="Moderate risk of special levies if major works needed"
            ))

    def _check_levy_arrears(self):
        """High levy arrears indicate collection problems or owner financial stress"""
        unpaid = self.data.get("unpaid_levies", 0)
        admin_total = self.data.get("admin_fund_total_annual", 0)

        if admin_total == 0:
            return

        # Arrears as percentage of annual budget
        arrears_pct = (unpaid / admin_total) * 100

        if arrears_pct > 10:
            self.red_flags.append(RedFlag(
                category="Levy Collection",
                severity=RiskLevel.RED,
                finding=f"{arrears_pct:.1f}% of annual levies unpaid (${unpaid:,.0f})",
                explanation="High arrears suggest collection problems or financially stressed owners.",
                impact="Strata may struggle to meet obligations; you may face levy increases to compensate"
            ))
        elif arrears_pct > 5:
            self.red_flags.append(RedFlag(
                category="Levy Collection",
                severity=RiskLevel.YELLOW,
                finding=f"{arrears_pct:.1f}% of annual levies unpaid (${unpaid:,.0f})",
                explanation="Elevated arrears - worth investigating collection procedures.",
                impact="Minor cashflow risk for the strata scheme"
            ))

    def _check_litigation_risk(self):
        """Active litigation is expensive and unpredictable"""
        has_litigation = self.data.get("litigation_current", False)
        litigation_details = self.data.get("litigation_details", "")

        if has_litigation:
            # Try to determine severity from details
            severity = RiskLevel.RED
            if "resolved" in litigation_details.lower() or "settled" in litigation_details.lower():
                severity = RiskLevel.YELLOW

            self.red_flags.append(RedFlag(
                category="Legal Risk",
                severity=severity,
                finding=f"Active or recent litigation: {litigation_details}",
                explanation="Legal disputes are costly and outcomes unpredictable.",
                impact="Potential for special levies to cover legal costs; property value may be affected"
            ))

    def _check_insurance_adequacy(self):
        """Building insurance should cover replacement cost"""
        building_insured = self.data.get("insurance_building_amount", 0)
        total_lots = self.data.get("total_lots", 0)

        if building_insured == 0 or total_lots == 0:
            return

        # Very rough heuristic: modern apartments cost $3000-5000/sqm to rebuild
        # A 50sqm unit = $150k-250k replacement, 100 units = $15M-25M building value
        # Under $1M/lot is suspiciously low for most buildings
        per_lot_coverage = building_insured / total_lots

        if per_lot_coverage < 500_000:
            self.red_flags.append(RedFlag(
                category="Insurance",
                severity=RiskLevel.YELLOW,
                finding=f"${per_lot_coverage:,.0f} building insurance per lot",
                explanation="Insurance coverage seems low - verify it covers full replacement cost.",
                impact="If underinsured, owners liable for gap in major damage event"
            ))

    def _check_special_levies(self):
        """Current or recent special levies indicate financial stress or major works"""
        special_levies = self.data.get("special_levies_current", [])

        if special_levies:
            for levy in special_levies:
                self.red_flags.append(RedFlag(
                    category="Special Levies",
                    severity=RiskLevel.YELLOW,
                    finding=f"Active special levy: {levy.get('purpose', 'Unknown')}",
                    explanation=f"${levy.get('amount', 0):,.0f} being raised for {levy.get('purpose', 'unspecified works')}",
                    impact="Immediate financial impact; investigate if there will be more"
                ))

    def _check_fund_balance_trends(self):
        """Declining fund balances suggest financial mismanagement"""
        # This requires historical data - placeholder for when we have it
        # For now, check if admin fund is dangerously low
        admin_balance = self.data.get("admin_fund_balance", 0)
        admin_annual = self.data.get("admin_fund_total_annual", 0)

        if admin_annual == 0:
            return

        # Admin fund should be at least 3-6 months of operating expenses
        months_reserve = (admin_balance / admin_annual) * 12

        if months_reserve < 2:
            self.red_flags.append(RedFlag(
                category="Operating Reserves",
                severity=RiskLevel.RED,
                finding=f"Only {months_reserve:.1f} months of operating expenses in admin fund",
                explanation="Critically low cash reserves for day-to-day operations.",
                impact="Risk of cashflow problems; may need emergency levies for routine expenses"
            ))
        elif months_reserve < 4:
            self.red_flags.append(RedFlag(
                category="Operating Reserves",
                severity=RiskLevel.YELLOW,
                finding=f"{months_reserve:.1f} months of operating expenses in admin fund",
                explanation="Below recommended 6-month operating reserve.",
                impact="Limited buffer for unexpected expenses"
            ))

    def _check_management_stability(self):
        """Frequent manager changes suggest problems"""
        # Placeholder - need historical data
        # Could check if current manager has complaints/poor reputation
        pass

    def _calculate_overall_risk(self) -> str:
        """Aggregate risk assessment"""
        if not self.red_flags:
            return "LOW"

        red_count = sum(1 for f in self.red_flags if f.severity == RiskLevel.RED)
        yellow_count = sum(1 for f in self.red_flags if f.severity == RiskLevel.YELLOW)

        if red_count >= 2:
            return "HIGH"
        elif red_count >= 1 or yellow_count >= 3:
            return "MODERATE"
        else:
            return "LOW"

    def _generate_summary(self) -> str:
        """Human-readable summary"""
        risk = self._calculate_overall_risk()
        flag_count = len(self.red_flags)

        if flag_count == 0:
            return "No significant red flags identified. Standard due diligence still recommended."

        red_count = sum(1 for f in self.red_flags if f.severity == RiskLevel.RED)
        yellow_count = sum(1 for f in self.red_flags if f.severity == RiskLevel.YELLOW)

        summary = f"Overall risk: {risk}. "
        summary += f"Identified {flag_count} concern(s): "

        if red_count > 0:
            summary += f"{red_count} high-priority, "
        if yellow_count > 0:
            summary += f"{yellow_count} moderate. "

        summary += "Review detailed findings below."

        return summary


def analyze_strata_report(parsed_data: dict) -> dict:
    """Main entry point for analysis"""
    analyzer = StrataAnalyzer(parsed_data)
    return analyzer.analyze()


# Example usage:
if __name__ == "__main__":
    # Test with EYEON sample data structure
    sample_data = {
        "capital_works_balance": 181356,
        "total_lots": 169,
        "unpaid_levies": 8334,
        "admin_fund_total_annual": 863500,
        "admin_fund_balance": 193353,
        "litigation_current": True,
        "litigation_details": "Defects claim recently resolved",
        "insurance_building_amount": 166_800_000,
    }

    result = analyze_strata_report(sample_data)

    print(f"\n{'='*60}")
    print(f"STRATA REPORT ANALYSIS")
    print(f"{'='*60}\n")
    print(f"Overall Risk: {result['overall_risk']}\n")
    print(f"Summary: {result['summary']}\n")

    if result['red_flags']:
        print(f"{'='*60}")
        print(f"DETAILED FINDINGS")
        print(f"{'='*60}\n")

        for flag in result['red_flags']:
            severity_emoji = "🔴" if flag['severity'] == 'red' else "🟡"
            print(f"{severity_emoji} {flag['category'].upper()}")
            print(f"   Finding: {flag['finding']}")
            print(f"   Explanation: {flag['explanation']}")
            print(f"   Impact: {flag['impact']}")
            print()
