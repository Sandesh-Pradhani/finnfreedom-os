# FreedomOS

FreedomOS is an open source financial freedom operating system designed to help people answer one question:

> How can I achieve financial freedom as quickly as possible?

## Mission

FreedomOS focuses on:
- understanding current financial position
- calculating financial independence goals
- optimizing spending and investing
- simulating life decisions
- reducing tax burden
- increasing income and tracking progress

## Repository Layout

```
freedom_engine/     — FI scoring and roadmap logic
calculators/        — formulas and financial models
backend/            — REST API server (FastAPI)
frontend/           — web application dashboard
agents/             — AI advisors and planning agents
tax_engine/         — India tax calculations
simulation_engine/  — what-if scenario modeling
financial_rules/    — wealth allocation and expense auditing
datasets/           — sample inputs and reference data
docs/               — documentation
tests/              — automated tests
```

## Quick Start

### Installation & Setup

**Prerequisites**: Python 3.10+, Node.js 18+, Git

```bash
# Clone the repository
git clone https://github.com/yourusername/FreedomOS.git
cd FreedomOS

# Backend setup
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux / Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run backend
uvicorn main:app --reload
```

### Running Backend

```bash
cd backend
.venv\Scripts\activate  # Windows
uvicorn main:app --reload
```

The API will be available at **http://127.0.0.1:8000**.
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Running Frontend

```bash
cd frontend
npm install
npm run dev
```

Or simply open `frontend/index.html` in a browser.

### Running Tests

```bash
cd backend
.venv\Scripts\activate  # Windows
python -m pytest ../tests/ -v
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /health` | Health check |
| `GET /api/v1/assumptions` | Default calculation assumptions |
| `POST /api/v1/financial-freedom/calculate` | Basic FI calculator |
| `POST /api/v1/savings-rate/analyze` | Savings rate analysis |
| `POST /api/v1/net-worth/calculate` | Net worth calculation |
| `POST /api/v1/fi-project/project` | Full FI projection with sensitivity analysis |
| `POST /api/v1/simulations/what-if` | Scenario simulator |
| `POST /api/v1/tax/calculate` | India tax calculation |
| `POST /api/v1/tax/compare-regimes` | Compare old vs new tax regime |
| `POST /api/v1/allocation/recommend` | Wealth allocation recommendations |
| `POST /api/v1/expenses/audit` | Expense audit |
| `POST /api/v1/roadmap/generate` | Personalized FI roadmap |
| `POST /api/v1/advisor/finance` | Financial health assessment |
| `POST /api/v1/advisor/budget` | Budget optimization |
| `POST /api/v1/advisor/wealth` | Wealth allocation advice |
| `POST /api/v1/advisor/retirement` | Retirement planning |
| `POST /api/v1/coach` | Comprehensive coaching session |

## Current Status

- [x] Phase 1 — Repository foundation
- [x] Phase 2 — Core calculators (FI, savings rate, net worth)
- [x] Phase 3 — Decision engines (scenarios, allocation, expense audit)
- [x] Phase 4 — Tax engine (India old & new regime)
- [x] Phase 5 — AI advisors (finance, budget, wealth, retirement)
- [x] Phase 6 — Freedom roadmap engine & coach
- [x] API layer with 18+ endpoints
- [x] 71 automated tests (all passing)
- [x] Comprehensive documentation

## Features

### Core Calculators
- Financial Freedom Calculator — net worth, savings rate, FI number, FI date
- Savings Rate Analyzer — tier classification, FI projections, recommendations
- Net Worth Tracker — asset/liability management, debt ratios, history tracking
- FI Projection Engine — sensitivity analysis, year-by-year projections

### Decision Engines
- Scenario Simulator — what-if modeling (8 scenario types)
- Wealth Allocation Engine — conservative/balanced/aggressive profiles
- Expense Auditor — subscription detection, spending leaks, health scoring

### Tax Engine (India)
- Old and new regime calculations
- Section 80C, 80D, NPS, HRA support
- Senior citizen brackets
- Regime comparison and optimization suggestions

### AI Advisors
- Finance Advisor — comprehensive health assessment
- Budget Advisor — 50/30/20 rule optimization
- Wealth Advisor — asset allocation guidance
- Retirement Advisor — corpus projection and gap analysis
- Financial Freedom Coach — unified coaching experience

### Freedom Roadmap
- 6-phase personalized roadmap
- Emergency Fund → Debt Reduction → Investment Automation → Income Expansion → Financial Independence → Wealth Preservation
- Progress tracking and actionable steps

## Design Principles

- calculators before AI
- systems before dashboards
- open source first
- privacy-first handling of financial data
- no hallucinated numbers
- all assumptions visible and configurable
- tested calculations before shipping features

## Testing

Tests are located in the `tests/` directory at the project root. Run them from the `backend/` directory:

```bash
cd backend

# Run all tests
python -m pytest ../tests/ -v

# Run specific test file
python -m pytest ../tests/test_tax_engine.py -v

# Run with coverage
pip install pytest-cov
python -m pytest ../tests/ --cov=. --cov-report=term
```

## Assumptions

All financial calculations use configurable assumptions:

| Assumption | Default | Configurable |
|------------|---------|-------------|
| Withdrawal Rate | 4% | Yes |
| Annual Investment Growth | 8% | Yes |
| Annual Income Growth | 5% | Yes |
| Annual Expense Growth | 3% | Yes |
| Emergency Fund Months | 6 | Yes |

## License

Open source. See LICENSE file.

## Contributing

See CONTRIBUTING.md for guidelines.