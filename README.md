# Extended DEX Python Client

Python wrapper library for the Extended perpetual DEX API on Starknet.

## Features

- ✅ **Complete REST API support** - Market data, account management, trading
- ✅ **WebSocket streaming** - Real-time order books, trades, funding rates
- ✅ **Async/await design** - Built with modern async Python
- ✅ **Rate limiting** - Built-in request rate limiting
- ✅ **Type hints** - Full type annotation support
- ✅ **Data models** - Clean Pythonic data models for all API responses

## Installation

```bash
pip install -e .
```

Or with development dependencies:

```bash
pip install -e ".[dev]"
```

## Quick Start

### Public API (No Authentication)

```python
import asyncio
from extended_client import ExtendedClient

async def main():
    # Initialize client
    client = ExtendedClient(testnet=True)
    
    # Get market information
    markets = await client.public.get_markets(['BTC-USD'])
    for market in markets:
        print(f"{market.name}: ${market.last_price}")
        print(f"  24h Volume: ${market.daily_volume}")
        print(f"  Funding Rate: {market.funding_rate * 100}%")
    
    # Get order book
    orderbook = await client.public.get_orderbook('BTC-USD')
    print(f"Best Bid: ${orderbook.best_bid}")
    print(f"Best Ask: ${orderbook.best_ask}")
    print(f"Spread: ${orderbook.spread}")
    
    # Get recent trades
    trades = await client.public.get_trades('BTC-USD', limit=10)
    for trade in trades:
        print(f"{trade.side} {trade.quantity} @ ${trade.price}")
    
    await client.close()

asyncio.run(main())
```

### Private API (Requires Authentication)

```python
import asyncio
from extended_client import ExtendedClient

async def main():
    # Initialize with API key
    client = ExtendedClient(
        api_key="your_api_key_here",
        testnet=True
    )
    
    # Get account balance
    balance = await client.account.get_balance()
    print(f"Balance: ${balance.balance}")
    print(f"Equity: ${balance.equity}")
    print(f"Available: ${balance.available_for_trade}")
    print(f"Margin Ratio: {balance.margin_ratio}%")
    
    # Get open positions
    positions = await client.account.get_positions()
    for pos in positions:
        print(f"{pos.market} {pos.side}:")
        print(f"  Size: {pos.size}")
        print(f"  Entry: ${pos.open_price}")
        print(f"  Mark: ${pos.mark_price}")
        print(f"  PnL: ${pos.unrealised_pnl}")
        print(f"  Liquidation: ${pos.liquidation_price}")
    
    # Get open orders
    orders = await client.account.get_orders()
    for order in orders:
        print(f"{order.side} {order.qty} {order.market} @ ${order.price}")
        print(f"  Status: {order.status}")
        print(f"  Filled: {order.filled_qty}/{order.qty}")
    
    await client.close()

asyncio.run(main())
```

### WebSocket Streaming

```python
import asyncio
from extended_client import ExtendedClient

async def main():
    client = ExtendedClient(testnet=True)
    ws = client.websocket
    
    await ws.connect()
    
    # Subscribe to trades
    async def on_trade(data):
        trade = data['data']
        print(f"Trade: {trade['S']} {trade['q']} @ ${trade['p']}")
        
        # Check for liquidations
        if trade['tT'] == 'LIQUIDATION':
            print(f"⚠️ LIQUIDATION detected!")
    
    await ws.subscribe_trades('BTC-USD', on_trade)
    
    # Subscribe to funding rates
    async def on_funding(data):
        funding_data = data['data']
        rate = float(funding_data['fundingRate']) * 100
        print(f"Funding Rate: {rate:.4f}%")
    
    await ws.subscribe_funding('BTC-USD', on_funding)
    
    # Start listening
    await ws.listen()

asyncio.run(main())
```

### Advanced: Multiple Subscriptions

```python
import asyncio
from extended_client import ExtendedClient

async def main():
    client = ExtendedClient(testnet=True)
    ws = client.websocket
    
    await ws.connect()
    
    # Monitor multiple markets
    markets = ['BTC-USD', 'ETH-USD', 'SOL-USD']
    
    async def on_trade(data):
        market = data['market']
        trade = data['data']
        size_usd = float(trade['q']) * float(trade['p'])
        
        # Alert on large trades
        if size_usd > 100000:  # $100k+
            print(f"🐋 Large trade on {market}: ${size_usd:,.0f}")
    
    # Subscribe to all markets
    for market in markets:
        await ws.subscribe_trades(market, on_trade)
    
    # Run for 60 seconds
    await asyncio.sleep(60)
    
    await ws.close()
    await client.close()

asyncio.run(main())
```

## Trading (Requires Stark Signature)

⚠️ **Important**: Order placement requires Stark signature generation according to SNIP12 standard. 

For production trading, please use the official Extended Python SDK:
https://github.com/x10xchange/python_sdk/tree/starknet

This library provides the API wrapper structure, but signature generation is best handled by the official SDK.

## API Documentation

### Public API

- `get_markets(markets=None)` - Get market information
- `get_market_stats(market)` - Get market statistics
- `get_orderbook(market)` - Get order book
- `get_trades(market, limit=100)` - Get recent trades
- `get_candles(market, interval, candle_type, ...)` - Get candlestick data
- `get_funding_rates(market, ...)` - Get funding rate history
- `get_open_interests(market, ...)` - Get open interest history

### Account API

- `get_account_info()` - Get account details
- `get_balance()` - Get balance and margin info
- `get_positions(market=None)` - Get open positions
- `get_position_history(...)` - Get position history
- `get_orders(market=None)` - Get open orders
- `get_order_history(...)` - Get order history
- `get_trades(...)` - Get trade fills
- `get_funding_history(...)` - Get funding payments
- `get_asset_operations(...)` - Get deposits/withdrawals
- `get_fees()` - Get fee rates
- `get_leverage(market)` - Get leverage
- `set_leverage(market, leverage)` - Set leverage

### Trading API

- `place_order(...)` - Place a new order
- `cancel_order(order_id=None, external_id=None)` - Cancel order
- `mass_cancel(...)` - Cancel multiple orders
- `set_dead_mans_switch(countdown_time)` - Set auto-cancel timer

### WebSocket

- `subscribe_orderbook(market, callback)` - Order book updates
- `subscribe_trades(market, callback)` - Trade updates
- `subscribe_funding(market, callback)` - Funding rate updates
- `subscribe_candles(market, interval, callback)` - Candle updates
- `subscribe_mark_price(market, callback)` - Mark price updates
- `subscribe_index_price(market, callback)` - Index price updates
- `subscribe_account(callback)` - Account updates (auth required)

## Configuration

```python
client = ExtendedClient(
    api_key="your_api_key",           # For private endpoints
    stark_private_key="your_key",     # For trading (use official SDK)
    testnet=False,                    # True for testnet
    rate_limit=1000,                  # Requests per minute
    timeout=30.0,                     # Request timeout in seconds
    user_agent="my-bot/1.0",          # Custom user agent
)
```

## Rate Limits

- **Regular users**: 1,000 requests/minute
- **Market makers**: 60,000 requests/5 minutes

Rate limiting is handled automatically by the client.

## Error Handling

```python
from extended_client.exceptions import (
    ExtendedAPIError,
    ExtendedRateLimitError,
    ExtendedAuthenticationError,
)

try:
    markets = await client.public.get_markets()
except ExtendedRateLimitError as e:
    print(f"Rate limit exceeded: {e}")
except ExtendedAPIError as e:
    print(f"API error: {e}")
```

## Data Models

All API responses are returned as typed data models:

- `Market` - Market information and statistics
- `OrderBook` - Order book data
- `Trade` - Trade information
- `Candle` - Candlestick data
- `FundingRate` - Funding rate data
- `Balance` - Account balance
- `Position` - Position information
- `Order` - Order details
- `Fill` - Trade fill
- `FundingPayment` - Funding payment
- `AssetOperation` - Deposit/withdrawal

## Examples

Check the `examples/` directory for more usage examples:

- `basic_market_data.py` - Fetching market data
- `monitor_positions.py` - Monitoring positions and PnL
- `liquidation_monitor.py` - Tracking liquidations
- `funding_tracker.py` - Monitoring funding rates
- `arbitrage_scanner.py` - Cross-exchange arbitrage detection

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black extended_client/

# Type checking
mypy extended_client/
```

## Resources

- **Extended DEX**: https://extended.exchange/
- **API Documentation**: https://api.docs.extended.exchange/
- **User Documentation**: https://docs.extended.exchange/
- **Official Python SDK**: https://github.com/x10xchange/python_sdk/tree/starknet

## License

MIT License

## Disclaimer

This is an unofficial client library. Use at your own risk. Always test thoroughly on testnet before using with real funds.
