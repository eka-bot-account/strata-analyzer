# Strata Report Analyzer

**The interpretation layer that makes strata analysis better than "upload to ChatGPT"**

## What This Does

Takes parsed strata report data and generates:
- **Risk assessment** (LOW/MODERATE/HIGH)
- **Red flag detection** across 7 categories
- **Structured output** suitable for comparison and filtering
- **Actionable explanations** of what each finding means for you

## Why This Matters

### vs ChatGPT
- **Consistent thresholds**: Capital works <$1000/lot always flagged (not vibes-based)
- **Structured output**: Can be filtered, sorted, compared across buildings
- **Accumulation-ready**: Designed to enable future comparison features
- **Actionable impact**: Not just "this is low" but "what this means for buyers"

### The Checks

1. **Capital Works Adequacy**
   - RED: <$1000/lot (major repair risk)
   - YELLOW: <$2000/lot (below recommended)

2. **Levy Arrears**
   - RED: >10% of annual budget unpaid
   - YELLOW: >5% unpaid

3. **Litigation Risk**
   - RED: Active disputes
   - YELLOW: Recently resolved cases

4. **Insurance Adequacy**
   - YELLOW: <$500k coverage per lot (possible underinsurance)

5. **Special Levies**
   - YELLOW: Any active special levies (investigate further)

6. **Operating Reserves**
   - RED: <2 months operating expenses in admin fund
   - YELLOW: <4 months (below 6-month target)

7. **Management Stability**
   - (Placeholder - requires historical data)

## Usage

```python
from analysis import analyze_strata_report

# Data structure from parser
parsed_data = {
    "capital_works_balance": 181356,
    "total_lots": 169,
    "unpaid_levies": 8334,
    "admin_fund_total_annual": 863500,
    "admin_fund_balance": 193353,
    "litigation_current": True,
    "litigation_details": "Defects claim recently resolved",
    "insurance_building_amount": 166_800_000,
    "special_levies_current": []  # Optional
}

result = analyze_strata_report(parsed_data)

print(result['overall_risk'])  # "MODERATE"
print(result['summary'])       # Human-readable summary
print(result['red_flags'])     # List of findings with severity/explanation
```

## Output Structure

```json
{
  "overall_risk": "MODERATE",
  "summary": "Overall risk: MODERATE. Identified 3 concern(s): 3 moderate. Review detailed findings below.",
  "red_flags": [
    {
      "category": "Capital Works Fund",
      "severity": "yellow",
      "finding": "$1,073 per lot in capital works fund",
      "explanation": "Below recommended capital reserves for most buildings.",
      "impact": "Moderate risk of special levies if major works needed"
    }
  ]
}
```

## Integration with Parser

Expected input fields (all optional with sensible defaults):

```python
{
    # Financial data
    "capital_works_balance": int,          # Total capital works fund
    "admin_fund_balance": int,             # Total admin fund
    "admin_fund_total_annual": int,        # Annual admin levy (all lots)
    "unpaid_levies": int,                  # Total outstanding levies

    # Property details
    "total_lots": int,                     # Number of lots in scheme

    # Legal/insurance
    "litigation_current": bool,            # Any active litigation?
    "litigation_details": str,             # Description of litigation
    "insurance_building_amount": int,      # Building insurance coverage
    "special_levies_current": list,        # [{purpose: str, amount: int}]
}
```

## Roadmap

### Phase 1 (Complete)
- [x] Core risk detection logic
- [x] Structured output format
- [x] Test with real data (EYEON sample)

### Phase 2 (Next)
- [ ] Parser integration (connect to PDF extraction)
- [ ] Web UI for upload + analysis
- [ ] Data storage schema design

### Phase 3 (The Moat)
- [ ] Comparison engine ("vs suburb average")
- [ ] Historical trend detection ("fund declined 30% in 2 years")
- [ ] Manager reputation database
- [ ] Automated red flag severity scoring based on accumulated data

## Self-Sufficiency Model

**The Wedge:**
1. Free upload + analysis (good enough people actually use it)
2. Data accumulation (every upload grows comparison dataset)
3. Premium comparisons/insights (the actual product)

This is step 1. The real value emerges when we have comparison data.

## Test

```bash
python3 analysis.py
```

Should output analysis of the EYEON sample building with 3 yellow flags.
