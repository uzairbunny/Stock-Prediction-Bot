# backend/adapters/twelvedata_adapter.py
# placeholder: TwelveData websocket/adaptor would go here. Use their docs to create streams and push ticks to aggregator.
import asyncio, time
async def run(aggregator):
    # implement WS per TwelveData docs using aiohttp or websockets
    await asyncio.sleep(1)
    # fallback to simulator if not connected
    import adapters.simulator as sim
    await sim.run_simulator(aggregator)
