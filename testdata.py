"""GDPR: test data is synthetic. Never copy production/customer records into tests, fixtures or AI prompts."""
import random, string
def _w(n=6): return "".join(random.choices(string.ascii_lowercase, k=n)).capitalize()
def booking_payload(**over):
    p = {"firstname": "QA" + _w(4), "lastname": "Synthetic" + _w(3), "totalprice": random.randint(50, 500),
         "depositpaid": True, "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"}, "additionalneeds": "none"}
    p.update(over); return p
