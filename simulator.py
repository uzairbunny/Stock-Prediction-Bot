# backend/adapters/simulator.py
import asyncio, random, time
from datetime import datetime
# Simulated ticker stream that produces a tick every 0.2s (for demo)
async def run_simulator(aggregator):
    symbol = "DEMO:BTCUSD"
    price = 50000.0
    while True:
        # small random walk
        price += random.uniform(-5, 5)
        qty = random.uniform(0.01, 2)
        aggregator.push_tick(symbol, price, qty, ts=time.time())
        await asyncio.sleep(0.2)
