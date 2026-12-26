"""What does a USDT transfer on TRON cost now, and when was it cheapest this week?

Run: python3 examples/price.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sdk"))
from tronergy import Tronergy  # noqa: E402

tronergy = Tronergy()
price = tronergy.price(65000)
window = tronergy.cheapest_hours()["cheapest_window"]

print(f"Now: {price['priceTrx']} TRX for 65,000 energy ({price['quotedAt']})")
if window:
    print(f"Cheapest this week: {window['from_utc']} to {window['to_utc']} UTC, {window['avg_trx']} TRX on average")
