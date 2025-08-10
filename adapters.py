# backend/adapters/binance_adapter.py
import os, json, asyncio, aiohttp, time
from dotenv import load_dotenv
load_dotenv()

BINANCE_WS = "wss://stream.binance.com:9443/ws"

async def run(aggregator):
    # This is a simple example for trades stream for BTCUSDT
    import websockets
    uri = BINANCE_WS + "/btcusdt@trade"  # example single stream; consider aggregated streams for many symbols
    async with websockets.connect(uri) as ws:
        async for msg in ws:
            data = json.loads(msg)
            price = float(data['p'])
            qty = float(data['q'])
            ts = int(data['T']/1000)
            aggregator.push_tick("BINANCE:BTCUSDT", price, qty, ts=ts)
