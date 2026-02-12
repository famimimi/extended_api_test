"""
Example: Monitor your positions on Extended DEX (requires API key).
"""

import asyncio
import os
from extended_client import ExtendedClient


async def main():
    # Get API key from environment variable
    api_key = os.getenv('EXTENDED_API_KEY')
    if not api_key:
        print("❌ Error: EXTENDED_API_KEY environment variable not set")
        print("   Export your API key: export EXTENDED_API_KEY='your_key_here'")
        return
    
    client = ExtendedClient(
        api_key=api_key,
        testnet=True
    )
    
    print("=" * 60)
    print("💼 Extended DEX - Position Monitor")
    print("=" * 60)
    
    # Get account balance
    print("\n📊 Account Balance:")
    balance = await client.account.get_balance()
    
    print(f"  Balance: ${balance.balance:,.2f}")
    print(f"  Equity: ${balance.equity:,.2f}")
    print(f"  Unrealized PnL: ${balance.unrealised_pnl:,.2f}")
    print(f"  Available for Trade: ${balance.available_for_trade:,.2f}")
    print(f"  Available for Withdrawal: ${balance.available_for_withdrawal:,.2f}")
    print(f"  Margin Ratio: {balance.margin_ratio:.2f}%")
    print(f"  Account Leverage: {balance.leverage:.2f}x")
    
    # Risk assessment
    if balance.margin_ratio > 80:
        print("  ⚠️  HIGH RISK - Close to liquidation!")
    elif balance.margin_ratio > 50:
        print("  ⚡ MEDIUM RISK")
    else:
        print("  ✅ LOW RISK")
    
    # Get open positions
    print("\n\n📍 Open Positions:")
    positions = await client.account.get_positions()
    
    if not positions:
        print("  No open positions")
    else:
        for pos in positions:
            pnl_emoji = "🟢" if pos.unrealised_pnl > 0 else "🔴"
            side_emoji = "📈" if pos.side == "LONG" else "📉"
            
            print(f"\n{side_emoji} {pos.market} {pos.side} ({pos.leverage}x)")
            print(f"   Size: {pos.size}")
            print(f"   Entry Price: ${pos.open_price:,.2f}")
            print(f"   Mark Price: ${pos.mark_price:,.2f}")
            print(f"   {pnl_emoji} Unrealized PnL: ${pos.unrealised_pnl:,.2f}")
            print(f"   Liquidation Price: ${pos.liquidation_price:,.2f}")
            
            # Distance to liquidation
            if pos.side == "LONG":
                distance_pct = (pos.mark_price - pos.liquidation_price) / pos.mark_price * 100
            else:
                distance_pct = (pos.liquidation_price - pos.mark_price) / pos.mark_price * 100
            
            print(f"   Distance to Liq: {distance_pct:.2f}%")
            print(f"   ADL Percentile: {pos.adl:.1f}%")
            
            # Show TP/SL if set
            if pos.tp_trigger_price:
                print(f"   ✅ Take Profit: ${pos.tp_trigger_price:,.2f}")
            if pos.sl_trigger_price:
                print(f"   🛑 Stop Loss: ${pos.sl_trigger_price:,.2f}")
    
    # Get open orders
    print("\n\n📋 Open Orders:")
    orders = await client.account.get_orders()
    
    if not orders:
        print("  No open orders")
    else:
        for order in orders:
            print(f"\n  {order.type} {order.side} {order.market}")
            print(f"   Price: ${order.price:,.2f}")
            print(f"   Quantity: {order.qty}")
            print(f"   Filled: {order.filled_qty}/{order.qty}")
            print(f"   Status: {order.status}")
    
    await client.close()
    print("\n\n✅ Done!")


if __name__ == "__main__":
    asyncio.run(main())
