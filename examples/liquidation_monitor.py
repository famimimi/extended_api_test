"""
Example: Monitor liquidations on Extended DEX via WebSocket.
"""

import asyncio
from decimal import Decimal
from extended_client import ExtendedClient


async def main():
    client = ExtendedClient(testnet=True)
    ws = client.websocket
    
    print("=" * 60)
    print("🔍 Extended DEX - Liquidation Monitor")
    print("=" * 60)
    print("\nMonitoring BTC-USD, ETH-USD, and SOL-USD for liquidations...")
    print("Press Ctrl+C to stop\n")
    
    liquidation_count = 0
    total_liquidated_value = Decimal('0')
    
    async def on_trade(data):
        nonlocal liquidation_count, total_liquidated_value
        
        market = data['market']
        trade = data['data']
        
        # Check if this is a liquidation
        if trade['tT'] == 'LIQUIDATION':
            liquidation_count += 1
            
            price = Decimal(trade['p'])
            qty = Decimal(trade['q'])
            value = price * qty
            total_liquidated_value += value
            
            side = trade['S']
            emoji = "📉" if side == "SELL" else "📈"
            
            print(f"{emoji} LIQUIDATION #{liquidation_count}")
            print(f"   Market: {market}")
            print(f"   Side: {side}")
            print(f"   Size: {qty} @ ${price:,.2f}")
            print(f"   Value: ${value:,.2f}")
            print(f"   Total Liquidated: ${total_liquidated_value:,.2f}")
            print()
    
    # Connect and subscribe to multiple markets
    await ws.connect()
    
    markets = ['BTC-USD', 'ETH-USD', 'SOL-USD']
    for market in markets:
        await ws.subscribe_trades(market, on_trade)
        print(f"✅ Subscribed to {market}")
    
    print()
    
    # Listen for events
    try:
        await ws.listen()
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopping monitor...")
        print(f"\nTotal liquidations detected: {liquidation_count}")
        print(f"Total value liquidated: ${total_liquidated_value:,.2f}")
    
    await ws.close()
    await client.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
