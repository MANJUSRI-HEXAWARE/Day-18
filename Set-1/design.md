# Loan rules – test design

The Day 11 rules were not supplied. The following six rules define the business module used in this suite. All six must pass for approval.

| Rule | Positive | Negative | Boundary | Edge |
|---|---|---|---|---|
| Age 21–60 | 35: pass | 20: fail | 21, 60: pass; 61: fail | -1: invalid |
| Monthly income >= 25000 | 40000: pass | 20000: fail | 25000: pass | 0: fail |
| Credit score >= 650 | 750: pass | 649: fail | 650: pass | 300: fail; 850: pass; 851: invalid |
| Employment >= 12 months | 24: pass | 6: fail | 12: pass; 11: fail | 0: fail |
| Debt ratio <= 40% | 30%: pass | 50%: fail | 40%: pass | 0%: pass; 101%: invalid |
| Loan amount <= 20 times monthly income | 300000: pass at income 40000 | 900000: fail | 800000: pass; 800001: fail | 0: invalid |

Credit bands: 300–649 poor, 650–749 fair, 750–850 good. Invalid input raises ValueError. All numeric fields must be finite; age, score and employment months must be integers.

## Coverage and execution

Run `python test_loan.py` to execute the suite, register smoke/regression markers and write coverage.txt. To run only smoke tests, use `python test_loan.py -m smoke`; use `-m regression` for regression tests. The full suite enforces coverage above 90%. The optional policy test is skipped unless RUN_OPTIONAL=1 is set.

Coverage tells us which statements ran, not whether every possible input, requirement or combination was tested. High coverage does not guarantee correct business rules or absence of defects. The assertions and boundary cases matter as much as the percentage.
