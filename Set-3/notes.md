# Test strategy

The reported defect occurs when both a coupon and loyalty reward are used. The combined discount was applied a second time. For an order of 1000 with 10% coupon and 5% loyalty, the incorrect total is 722.50 instead of 850.00. The fix applies the combined discount only once.

The original implementation and discount cap were not supplied. This reproduction uses percentage discounts added together, capped at 30%, and a reward ID that cannot be reused. Amounts are rounded to two decimal places. The before run was executed with an extra `if coupon and loyalty: total *= (1 - discount / 100)` immediately after calculating the total. That block was removed for the after run. Both runs use the same tests.

## Shared state

The autouse fixture clears the used reward IDs before and after every test. Without this, a reward used in one test could cause another test to fail depending on execution order. The fixture does not prevent duplicate reward use within a single test.

## Testing approach

- Manual testing: check the checkout screen, discount breakdown and final amount using a coupon and loyalty reward together.
- Automated testing: run pytest after every change to check the regression, normal purchases, cap boundaries (29%, 30%, 31%), invalid input and reward reuse.
- Performance testing: after functional tests pass, measure checkout latency and throughput under concurrent requests in a test environment. Check that discount calculations remain correct under load. The in-memory reward set here is for unit testing, not a production concurrency mechanism.

Run `python -m pytest -v fix.py` after installing pytest. The recorded before and after outputs are in output.txt.
