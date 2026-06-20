# Getting Started

## Setup

1. Create a virtual environment
2. Install dependencies
3. Run the calculator tests

## Example

```python
from calculators.financial_freedom import FinancialFreedomCalculator

calculator = FinancialFreedomCalculator(withdrawal_rate=0.04)
result = calculator.calculate(
    age=30,
    salary=120000,
    expenses=40000,
    savings=20000,
    investments=300000,
    debt=50000,
)

print(result)
```
