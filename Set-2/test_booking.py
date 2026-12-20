from datetime import datetime
from unittest.mock import Mock, MagicMock, patch

import pytest
from booking import BookingDAO, PaymentGateway, BookingService, BookingError


@pytest.fixture
def setup():
    dao = Mock(spec=BookingDAO)
    gateway = MagicMock(spec=PaymentGateway)
    dao.available_seats.return_value = 5
    dao.save.return_value = 'B101'
    gateway.charge.return_value = 'P101'
    return BookingService(dao, gateway), dao, gateway


@pytest.fixture(autouse=True)
def fixed_clock():
    with patch('booking.datetime') as clock:
        clock.now.return_value = datetime(2030, 1, 1, 10)
        yield clock


DEPARTURE = datetime(2030, 1, 2, 10)


def test_success(setup):
    service, dao, gateway = setup
    assert service.book(1, 2, 500, DEPARTURE) == 'B101'
    dao.available_seats.assert_called_once_with(1)
    gateway.charge.assert_called_once_with(1000)
    dao.save.assert_called_once_with(1, 2, 'P101')
    gateway.refund.assert_not_called()


def test_payment_failure(setup):
    service, dao, gateway = setup
    gateway.charge.side_effect = RuntimeError('Gateway unavailable')
    with pytest.raises(BookingError, match='Payment failed'):
        service.book(1, 2, 500, DEPARTURE)
    gateway.charge.assert_called_once_with(1000)
    dao.save.assert_not_called()
    gateway.refund.assert_not_called()


def test_payment_declined(setup):
    service, dao, gateway = setup
    gateway.charge.return_value = None
    with pytest.raises(BookingError, match='Payment declined'):
        service.book(1, 2, 500, DEPARTURE)
    dao.save.assert_not_called()
    gateway.refund.assert_not_called()


def test_database_failure(setup):
    service, dao, gateway = setup
    dao.save.side_effect = RuntimeError('Database unavailable')
    with pytest.raises(BookingError, match='could not be saved'):
        service.book(1, 2, 500, DEPARTURE)
    dao.save.assert_called_once_with(1, 2, 'P101')
    gateway.refund.assert_called_once_with('P101')


@pytest.mark.parametrize('departure', [datetime(2030, 1, 1, 9), datetime(2030, 1, 1, 10)])
def test_departure_rule(setup, departure):
    service, dao, gateway = setup
    with pytest.raises(BookingError, match='future'):
        service.book(1, 2, 500, departure)
    dao.available_seats.assert_not_called()
    gateway.charge.assert_not_called()


@pytest.mark.parametrize('available, requested, allowed', [
    (5, 2, True), (5, 5, True), (5, 6, False),
    (0, 1, False), (1, 1, True), (1, 2, False)
])
def test_seat_availability(setup, available, requested, allowed):
    service, dao, gateway = setup
    dao.available_seats.return_value = available
    if allowed:
        assert service.book(1, requested, 500, DEPARTURE) == 'B101'
        gateway.charge.assert_called_once_with(requested * 500)
        dao.save.assert_called_once_with(1, requested, 'P101')
    else:
        with pytest.raises(BookingError, match='Not enough seats'):
            service.book(1, requested, 500, DEPARTURE)
        gateway.charge.assert_not_called()
        dao.save.assert_not_called()


@pytest.mark.parametrize('seats, price', [(0, 500), (-1, 500), (1, 0), (1, -500)])
def test_invalid_input(setup, seats, price):
    service, dao, gateway = setup
    with pytest.raises(ValueError):
        service.book(1, seats, price, DEPARTURE)
    dao.available_seats.assert_not_called()
    gateway.charge.assert_not_called()
