"""
Example: Track funding rates across multiple markets.
"""

import asyncio
from extended_client import ExtendedClient


async def main():
    client = ExtendedClient(testnet=True)
    ws = client.websocket
    
    print("=" * 60)
    print("💰 Extended DEX - Funding Rate Tracker")
    print("=" * 60)
    print("\nMonitoring funding rates for major markets...")
    print("Press Ctrl+C to stop\n")
    
    # Store current funding rates
    funding_rates = {}
    
    async def on_funding(data):
        market = data['market']
        funding_data = data['data']
        
        rate = float(funding_data['fundingRate'])
        funding_rates[market] = rate
        
        # Calculate annualized rate (assuming 8-hour funding period)
        annualized_rate = rate * 3 * 365 * 100  # Convert to percentage
        
        emoji = "🟢" if rate > 0 else "🔴" if rate < 0 else "⚪"
        
        print(f"{emoji} {market}")
        print(f"   Current Rate: {rate * 100:+.4f}%")
        print(f"   Annualized: {annualized_rate:+.2f}%")
        
        # Alert on extreme rates
        if abs(rate) > 0.01:  # > 1%
            print(f"   ⚠️  EXTREME FUNDING RATE!")
        
        print()
        
        # Show summary of all markets
        if len(funding_rates) > 0:
            print("📊 Current Summary:")
            sorted_markets = sorted(
                funding_rates.items(),
                key=lambda x: x[1],
                reverse=True
            )
            for mkt, r in sorted_markets:
                print(f"   {mkt:10s} {r * 100:+.4f}%")
            print()
    
    # Connect and subscribe
    await ws.connect()
    
    markets = ['BTC-USD', 'ETH-USD', 'SOL-USD', 'ARB-USD', 'OP-USD']
    for market in markets:
        await ws.subscribe_funding(market, on_funding)
        print(f"✅ Subscribed to {market}")
    
    print()
    
    # Listen for events
    try:
        await ws.listen()
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopping tracker...")
    
    await ws.close()
    await client.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
