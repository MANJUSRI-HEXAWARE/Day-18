from datetime import datetime


class BookingDAO:
    def available_seats(self, trip_id):
        raise NotImplementedError

    def save(self, trip_id, seats, payment_id):
        raise NotImplementedError


class PaymentGateway:
    def charge(self, amount):
        raise NotImplementedError

    def refund(self, payment_id):
        raise NotImplementedError


class BookingError(Exception):
    pass


class BookingService:
    def __init__(self, dao: BookingDAO, gateway: PaymentGateway):
        self.dao = dao
        self.gateway = gateway

    def book(self, trip_id, seats, price, departure):
        if seats <= 0 or price <= 0:
            raise ValueError('Seats and price must be positive')
        if departure <= datetime.now():
            raise BookingError('Departure must be in the future')
        if self.dao.available_seats(trip_id) < seats:
            raise BookingError('Not enough seats')

        try:
            payment_id = self.gateway.charge(seats * price)
        except Exception as error:
            raise BookingError('Payment failed') from error
        if not payment_id:
            raise BookingError('Payment declined')

        # Refund the payment if saving the booking fails.
        try:
            return self.dao.save(trip_id, seats, payment_id)
        except Exception as error:
            self.gateway.refund(payment_id)
            raise BookingError('Booking could not be saved') from error
