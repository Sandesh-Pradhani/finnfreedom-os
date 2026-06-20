# FreedomOS Architecture

## High-Level Design

FreedomOS separates the product into five layers:

1. **Frontend** — dashboard, calculators, and simulator experiences
2. **Backend API** — orchestration, calculations, and storage
3. **Core Engines** — FI, tax, simulation, and allocation logic
4. **AI Agents** — advisor workflows with evidence-backed outputs
5. **Data & Docs** — reference datasets, docs, and roadmap artifacts

## Core Modules

- Financial Freedom Calculator
- Freedom Score Engine
- Life Decision Simulator
- Wealth Allocation Engine
- Tax Optimization Engine
- Expense Auditor
- Skill ROI Engine
- Financial Freedom Roadmap

## Design Rules

- calculators before AI
- systems before dashboards
- open source first
- privacy-first handling of financial data
- no hallucinated numbers

---

# How To Run FreedomOS

## Prerequisites

- **Python 3.10+** — [Download Python](https://www.python.org/downloads/)
- **Node.js 18+** — [Download Node.js](https://nodejs.org/)
- **Git** — [Download Git](https://git-scm.com/downloads)

Verify installations:

```bash
python --version
node --version
npm --version
git --version
```

## Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the API server (from backend/ directory)
uvicorn main:app --reload
```

### Alternative (run from project root)

```bash
# Activate virtual environment first
backend\.venv\Scripts\activate  # Windows

# Start with full module path
uvicorn backend.main:app --reload
```

The backend will start at **http://127.0.0.1:8000**.

## Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at **http://localhost:5173** (or the port shown in the console).

If no build tool is configured, open `frontend/index.html` directly in a browser or serve it with:

```bash
npx serve frontend/
```

## Full Project Structure

```
FreedomOS/
├── backend/                    # FastAPI REST API server
│   ├── main.py                 # API entry point (FastAPI app, routes)
│   ├── requirements.txt        # Python dependencies
│   ├── agents/                 # AI Advisors
│   │   ├── finance_advisor.py  # Finance, Budget, Wealth, Retirement advisors
│   │   └── financial_freedom_coach.py  # Unified coaching engine
│   ├── calculators/            # Core financial calculators
│   │   ├── financial_freedom.py  # Basic FI calculator
│   │   ├── savings_rate.py       # Savings rate analysis
│   │   ├── net_worth.py          # Net worth tracking
│   │   └── fi_projection.py      # Full FI projection with sensitivity
│   ├── financial_rules/        # Financial behavior rules
│   │   ├── wealth_allocation.py # Asset allocation engine
│   │   └── expense_auditor.py   # Expense auditing and leak detection
│   ├── freedom_engine/         # Freedom roadmap engine
│   │   └── freedom_roadmap.py   # 6-phase personalized roadmap
│   ├── simulation_engine/      # What-if scenario modeling
│   │   └── scenario_simulator.py # 8 scenario types
│   └── tax_engine/             # India tax calculations
│       └── india_tax.py         # Old & new regime, deductions, optimization
├── frontend/                   # Web application dashboard
│   └── index.html              # Main dashboard HTML
├── tests/                      # Automated test suite (pytest)
│   ├── test_api.py             # API endpoint integration tests
│   ├── test_financial_freedom.py
│   ├── test_savings_rate.py
│   ├── test_net_worth.py
│   ├── test_fi_projection.py
│   ├── test_scenario_simulator.py
│   ├── test_tax_engine.py
│   ├── test_expense_auditor.py
│   └── test_wealth_allocation.py
├── datasets/                   # Sample inputs and reference data
├── docs/                       # Documentation
├── roadmap/                    # Roadmap artifacts
├── API_DOCUMENTATION.md        # Full API reference
├── ARCHITECTURE.md             # This file
├── CHANGELOG.md                # Version history
├── CONTRIBUTING.md             # Contribution guidelines
└── README.md                   # Project overview
```

### Major Folder Descriptions

| Directory | Purpose |
|-----------|---------|
| `backend/` | FastAPI application with all calculators, engines, and API routes |
| `backend/calculators/` | Core financial formulas (FI number, savings rate, net worth, projections) |
| `backend/simulation_engine/` | What-if scenario modeling (8 scenario types like salary increase, windfall) |
| `backend/tax_engine/` | India-specific tax calculations (old and new regime, Section 80C/80D/NPS) |
| `backend/financial_rules/` | Wealth allocation strategies and expense auditing |
| `backend/freedom_engine/` | 6-phase personalized financial freedom roadmap generator |
| `backend/agents/` | AI advisors providing structured financial guidance |
| `frontend/` | Web-based dashboard for interacting with the API |
| `tests/` | Comprehensive pytest test suite (71+ tests) |
| `datasets/` | Reference financial datasets |
| `docs/` | Additional documentation files |

## API Access

Once the backend is running:

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc
- **Health Check**: http://127.0.0.1:8000/health

### Example API Call

```bash
curl -X POST http://127.0.0.1:8000/api/v1/savings-rate/analyze \
  -H "Content-Type: application/json" \
  -d '{"income": 120000, "expenses": 90000, "current_investments": 10000}'
```

## Running Tests

```bash
# From the backend/ directory (with virtual environment activated)

# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_tax_engine.py -v

# Run with coverage report
pip install pytest-cov
python -m pytest tests/ --cov=. --cov-report=term
```

## Troubleshooting

### ModuleNotFoundError: No module named 'backend'

**Cause**: Incorrect import paths. Some files previously used `from backend.calculators...` which only works when running from the project root.

**Fix**: All imports in `backend/` use package-relative paths (e.g., `from calculators.financial_freedom import ...`). Run `uvicorn` from the `backend/` directory:
```bash
cd backend
uvicorn main:app --reload
```

### Missing dependencies

**Solution**: Ensure the virtual environment is activated and dependencies are installed:
```bash
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Port conflicts

If port 8000 is already in use:
```bash
uvicorn main:app --reload --port 8001
```

### Environment variables

FreedomOS currently uses sensible defaults and does not require environment variables. Optional future variables may include:
- `DATABASE_URL` — for persistent storage
- `REDIS_URL` — for caching
- `LOG_LEVEL` — logging verbosity

### Virtual environment not activating

**Windows (PowerShell)**: If script execution is blocked, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then retry: `.venv\Scripts\activate`

**Windows (CMD)**: Use:
```cmd
.venv\Scripts\activate.bat