import os
from decimal import Decimal, InvalidOperation
import pytest

CAP = Decimal('30')
used_rewards = set()


def price(value):
    try:
        value = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError('Invalid number') from None
    if not value.is_finite() or value < 0:
        raise ValueError('Expected a non-negative finite number')
    return value


def calculate_total(amount, coupon=0, loyalty=0, reward_id=None):
    amount, coupon, loyalty = map(price, (amount, coupon, loyalty))
    if coupon > 100 or loyalty > 100:
        raise ValueError('Discount percentage cannot exceed 100')
    if reward_id is not None and reward_id in used_rewards:
        raise ValueError('Reward already used')
    discount = min(coupon + loyalty, CAP)
    # Apply the combined, capped discount exactly once.
    total = amount * (1 - discount / 100)
    if reward_id is not None:
        used_rewards.add(reward_id)
    return total.quantize(Decimal('0.01'))


@pytest.fixture(autouse=True)
def reset_rewards():
    used_rewards.clear()
    yield
    used_rewards.clear()


def test_coupon_and_loyalty():
    assert calculate_total(1000, 10, 5) == Decimal('850.00')


@pytest.mark.parametrize('coupon,loyalty,expected', [
    (0, 0, '1000.00'), (10, 0, '900.00'), (0, 5, '950.00'),
    (29, 0, '710.00'), (30, 0, '700.00'), (31, 0, '700.00'),
    (20, 20, '700.00'), (15, 15, '700.00'),
])
def test_discount_cap(coupon, loyalty, expected):
    assert calculate_total(1000, coupon, loyalty) == Decimal(expected)


@pytest.mark.parametrize('amount,coupon,loyalty', [
    (-1, 0, 0), (100, -1, 0), (100, 0, -1), (100, 101, 0),
    (100, 0, 101), ('bad', 0, 0), ('NaN', 0, 0),
])
def test_invalid_input(amount, coupon, loyalty):
    with pytest.raises(ValueError):
        calculate_total(amount, coupon, loyalty)


def test_reward_reuse():
    calculate_total(100, loyalty=5, reward_id='R1')
    with pytest.raises(ValueError, match='Reward already used'):
        calculate_total(100, loyalty=5, reward_id='R1')


def test_reward_available_in_new_test():
    assert calculate_total(100, loyalty=5, reward_id='R1') == Decimal('95.00')


def test_zero_amount():
    assert calculate_total(0, 10, 5) == Decimal('0.00')
