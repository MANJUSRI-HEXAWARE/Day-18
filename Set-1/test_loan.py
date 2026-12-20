import os
import sys
from pathlib import Path
from dataclasses import replace
import pytest


# Module fixture: immutable baseline shared by tests.
@pytest.fixture(scope='module')
def baseline():
    from loan import Applicant
    return Applicant(35, 40000, 750, 24, 0.30, 300000)


# Function fixture: a fresh applicant for each test.
@pytest.fixture(scope='function')
def applicant(baseline):
    return replace(baseline)


@pytest.mark.smoke
def test_approved(applicant):
    from loan import is_eligible
    assert is_eligible(applicant)


@pytest.mark.smoke
def test_rejected(applicant):
    from loan import is_eligible
    assert not is_eligible(replace(applicant, credit_score=649))


@pytest.mark.regression
@pytest.mark.parametrize('score, expected', [
    (300, 'poor'), (649, 'poor'), (650, 'fair'),
    (749, 'fair'), (750, 'good'), (850, 'good'),
])
def test_credit_bands(score, expected):
    from loan import credit_band
    assert credit_band(score) == expected


@pytest.mark.regression
@pytest.mark.parametrize('field, value, rule, expected', [
    ('age', 20, 'age', False), ('age', 21, 'age', True),
    ('age', 60, 'age', True), ('age', 61, 'age', False),
    ('income', 24999, 'income', False), ('income', 25000, 'income', True),
    ('income', 0, 'income', False),
    ('credit_score', 650, 'credit', True), ('credit_score', 649, 'credit', False),
    ('employment_months', 11, 'employment', False),
    ('employment_months', 12, 'employment', True),
    ('employment_months', 0, 'employment', False),
    ('debt_ratio', 0.40, 'debt', True), ('debt_ratio', 0.4001, 'debt', False),
    ('debt_ratio', 0, 'debt', True),
    ('loan_amount', 800000, 'amount', True), ('loan_amount', 800001, 'amount', False),
])
def test_rule_boundaries(applicant, field, value, rule, expected):
    from loan import check_rules, is_eligible
    changed = replace(applicant, **{field: value})
    assert check_rules(changed)[rule] is expected
    assert is_eligible(changed) is expected


@pytest.mark.regression
@pytest.mark.parametrize('field, value', [
    ('age', -1), ('age', 21.5), ('employment_months', -1),
    ('credit_score', 299), ('credit_score', 851), ('credit_score', '750'),
    ('income', -1), ('income', None), ('income', float('nan')),
    ('debt_ratio', 1.01), ('debt_ratio', -0.1), ('loan_amount', 0),
])
def test_invalid_input(applicant, field, value):
    from loan import is_eligible
    with pytest.raises(ValueError):
        is_eligible(replace(applicant, **{field: value}))


@pytest.mark.regression
@pytest.mark.skipif(os.getenv('RUN_OPTIONAL') != '1', reason='Optional policy check is disabled')
def test_optional_maximum_score(applicant):
    from loan import is_eligible
    assert is_eligible(replace(applicant, credit_score=850))


def pytest_configure(config):
    config.addinivalue_line('markers', 'smoke: essential eligibility checks')
    config.addinivalue_line('markers', 'regression: detailed rule checks')


if __name__ == '__main__':
    import subprocess
    folder = Path(__file__).resolve().parent
    args = sys.argv[1:]
    command = [sys.executable, '-m', 'pytest', '-p', 'test_loan',
               '-p', 'no:cacheprovider', '-v', '--cov=loan', '--cov-report=term-missing']
    if not args:
        command.append('--cov-fail-under=91')
    command += ['test_loan.py'] + args
    result = subprocess.run(command, cwd=folder, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    print(result.stdout, end='')
    if not args:
        (folder / 'coverage.txt').write_text(result.stdout + '\nCoverage limitations: Coverage measures executed statements, not correctness of rules, completeness of assertions or all possible inputs.\n', encoding='utf-8')
    sys.exit(result.returncode)
