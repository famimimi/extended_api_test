"""
Example: Fetching basic market data from Extended DEX.
"""

import asyncio
from extended_client import ExtendedClient


async def main():
    # Initialize client (testnet)
    client = ExtendedClient(testnet=True)
    
    print("=" * 50)
    print("Extended DEX - Market Data Example")
    print("=" * 50)
    
    # Get all markets
    print("\n📊 Fetching all markets...")
    markets = await client.public.get_markets()
    
    print(f"\nFound {len(markets)} markets:")
    for market in markets[:5]:  # Show first 5
        print(f"\n{market.name}:")
        print(f"  Last Price: ${market.last_price:,.2f}")
        print(f"  24h Volume: ${market.daily_volume:,.2f}")
        print(f"  24h Change: {market.daily_price_change_percentage:.2f}%")
        print(f"  Funding Rate: {market.funding_rate * 100:.4f}%")
        print(f"  Open Interest: ${market.open_interest:,.2f}")
        print(f"  Status: {market.status}")
    
    # Get BTC-USD order book
    print("\n\n📖 BTC-USD Order Book:")
    orderbook = await client.public.get_orderbook('BTC-USD')
    
    print(f"\nBest Bid: ${orderbook.best_bid:,.2f}")
    print(f"Best Ask: ${orderbook.best_ask:,.2f}")
    print(f"Spread: ${orderbook.spread:.2f}")
    
    print("\nTop 5 Bids:")
    for price, qty in orderbook.bids[:5]:
        print(f"  ${price:,.2f} - {qty} BTC")
    
    print("\nTop 5 Asks:")
    for price, qty in orderbook.asks[:5]:
        print(f"  ${price:,.2f} - {qty} BTC")
    
    # Get recent trades
    print("\n\n💹 Recent BTC-USD Trades:")
    trades = await client.public.get_trades('BTC-USD', limit=10)
    
    for trade in trades:
        emoji = "🟢" if trade.side == "BUY" else "🔴"
        print(f"{emoji} {trade.side:4s} {trade.quantity:8.4f} @ ${trade.price:,.2f}")
    
    # Get funding rate history
    print("\n\n💰 BTC-USD Funding Rate History:")
    funding_rates = await client.public.get_funding_rates('BTC-USD', limit=5)
    
    for fr in funding_rates:
        rate_pct = fr.funding_rate * 100
        print(f"  {rate_pct:+.4f}%")
    
    await client.close()
    print("\n✅ Done!")


if __name__ == "__main__":
    asyncio.run(main())
