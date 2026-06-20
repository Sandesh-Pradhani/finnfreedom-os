# Changelog

## [0.3.0] - 2026-06-17

### Added
- Net worth tracker with asset/liability management, debt ratios, and history tracking
- FI Projection Engine with year-by-year projections, sensitivity analysis, and configurable assumptions
- Scenario Simulator supporting 8 scenario types (increase SIP, decrease SIP, large purchase, salary increase, expense reduction, career change, debt repayment, windfall)
- Wealth Allocation Engine with conservative/balanced/aggressive profiles and age-based adjustments
- Expense Auditor with subscription detection, spending leak identification, health scoring
- Tax Engine for India supporting both old and new tax regimes, Section 80C/80D/NPS/HRA deductions, senior citizen brackets, regime comparison, and optimization suggestions
- AI Advisors: Finance Advisor, Budget Advisor (50/30/20 rule), Wealth Advisor, Retirement Advisor
- Financial Freedom Coach combining all engines into a unified coaching experience
- Freedom Roadmap Engine generating personalized 6-phase roadmaps
- 18+ REST API endpoints covering all calculators, simulators, advisors, and coaching
- 71 automated tests covering all modules and API endpoints
- Frontend dashboard (HTML/CSS/JS with dark mode)
- Comprehensive documentation updates

### Changed
- Enhanced backend/main.py with modular API structure, Pydantic models, and proper error handling
- Updated README with complete feature list and API documentation
- Completed all roadmap phases (1-6)
- All documentation synchronized with current implementation state

## [0.2.0] - 2026-06-17

### Added
- Savings rate analyzer in `calculators/savings_rate.py` supporting configurable thresholds, safety tiers, FI timeline acceleration projections, and actionable recommendations.
- New REST API endpoint `POST /api/v1/savings-rate/analyze` in `backend/main.py` with type-safe request payload validation.
- Unit and API integration test suite covering savings rate analyzer logic and HTTP endpoints.

## [0.1.0] - 2026-06-17

### Added
- repository scaffolding for FreedomOS
- documentation structure
- starter backend and frontend folders
- initial architecture and roadmap docs