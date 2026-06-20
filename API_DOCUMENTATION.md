# FreedomOS API Documentation

## Overview

The FreedomOS API exposes calculators, simulations, tax insights, and financial planning endpoints. All endpoints return JSON responses with transparent assumptions.

**Base URL:** `http://localhost:8000`

## Authentication

Currently no authentication required (development phase).

## Assumptions

All calculations use configurable default assumptions returned by `GET /api/v1/assumptions`.

## Endpoints

### Health

```
GET /health
```

Response:
```json
{"status": "ok", "version": "0.3.0"}
```

### Assumptions

```
GET /api/v1/assumptions
```

Returns all default assumptions used in calculations.

### Financial Freedom Calculator

```
POST /api/v1/financial-freedom/calculate
```

Calculates basic FI metrics.

**Request:**
```json
{
  "age": 30,
  "salary": 120000,
  "expenses": 40000,
  "savings": 20000,
  "investments": 300000,
  "debt": 50000
}
```

**Response:**
```json
{
  "net_worth": 250000,
  "savings_rate": 0.167,
  "fi_number": 1000000,
  "annual_expenses": 40000,
  "years_remaining": null,
  "fi_date_estimate": null
}
```

```
GET /api/v1/financial-freedom/assumptions
```

### Savings Rate

```
POST /api/v1/savings-rate/analyze
```

Analyzes savings rate with tier classification and FI projections.

**Request:**
```json
{
  "income": 120000,
  "expenses": 90000,
  "current_investments": 10000,
  "target_savings_rate": 0.30
}
```

**Response:**
```json
{
  "savings_rate": 0.25,
  "annual_savings": 30000,
  "tier": "Healthy",
  "target_savings_rate": 0.30,
  "savings_gap": 0.05,
  "years_to_fi_current": 28,
  "years_to_fi_target": 21,
  "years_saved": 7,
  "recommendations": ["..."],
  "assumptions": {}
}
```

### Net Worth

```
POST /api/v1/net-worth/calculate
```

Calculates net worth from assets and liabilities.

**Request:**
```json
{
  "assets": [
    {"name": "Cash", "category": "cash", "value": 50000},
    {"name": "Stocks", "category": "investments", "value": 200000}
  ],
  "liabilities": [
    {"name": "Mortgage", "category": "mortgage", "amount": 150000}
  ]
}
```

### FI Projection

```
POST /api/v1/fi-project/project
```

Full FI projection with year-by-year table, sensitivity analysis, and recommendations.

**Request:**
```json
{
  "age": 30,
  "income": 120000,
  "expenses": 40000,
  "savings": 20000,
  "investments": 300000,
  "debt": 50000,
  "withdrawal_rate": 0.04,
  "annual_investment_growth": 0.08
}
```

### Scenario Simulator

```
POST /api/v1/simulations/what-if
```

Simulates multiple what-if scenarios.

**Request:**
```json
{
  "income": 100000,
  "expenses": 60000,
  "investments": 100000,
  "savings": 40000,
  "debt": 0,
  "scenarios": [
    {"type": "increase_sip", "label": "SIP+5000", "parameters": {"monthly_increase": 5000}}
  ]
}
```

```
GET /api/v1/simulations/scenario-types
```

Returns supported scenario types.

### Tax Engine

```
POST /api/v1/tax/calculate
```

Calculates India income tax.

**Request:**
```json
{
  "annual_income": 1200000,
  "regime": "new",
  "age": 30,
  "section_80c": 150000,
  "section_80d": 25000,
  "section_80ccd_1b": 50000,
  "section_24b": 200000,
  "hra_exemption": 0
}
```

```
POST /api/v1/tax/compare-regimes
```

Compares old vs new tax regime and recommends the better option.

### Wealth Allocation

```
POST /api/v1/allocation/recommend
```

Recommends asset allocation based on risk profile.

**Request:**
```json
{
  "risk_profile": "balanced",
  "total_investable": 1000000,
  "age": 35,
  "goals": ["retirement"]
}
```

### Expense Audit

```
POST /api/v1/expenses/audit
```

Audits expenses for subscriptions and spending leaks.

**Request:**
```json
{
  "monthly_income": 50000,
  "expenses": [
    {"name": "Rent", "category": "housing", "monthly_amount": 15000, "is_essential": true, "is_recurring": true}
  ]
}
```

### Freedom Roadmap

```
POST /api/v1/roadmap/generate
```

Generates personalized 6-phase financial freedom roadmap.

**Request:**
```json
{
  "monthly_income": 100000,
  "monthly_expenses": 60000,
  "current_savings": 50000,
  "current_investments": 200000,
  "total_debt": 100000,
  "age": 30,
  "has_emergency_fund": false
}
```

### AI Advisors

```
POST /api/v1/advisor/finance
POST /api/v1/advisor/budget
POST /api/v1/advisor/wealth
POST /api/v1/advisor/retirement
```

All accept common `AdvisorPayload` format.

**Request:**
```json
{
  "monthly_income": 100000,
  "monthly_expenses": 60000,
  "current_savings": 50000,
  "current_investments": 200000,
  "total_debt": 50000,
  "age": 30,
  "risk_profile": "balanced",
  "emergency_fund_months": 3
}
```

### Financial Freedom Coach

```
POST /api/v1/coach
```

Comprehensive coaching combining all engines.

**Request:** Same as AdvisorPayload.

## Response Principles

- return transparent assumptions
- include calculation formulas where relevant
- avoid unsupported or speculative claims
- all projections include disclaimers
- all values rounded for readability