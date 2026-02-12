# Extended DEX Python Client - Quick Start Guide

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or install in development mode
pip install -e .
```

## Basic Usage

### 1. Public Market Data (No API Key Required)

```python
import asyncio
from extended_client import ExtendedClient

async def main():
    client = ExtendedClient(testnet=True)
    
    # Get BTC market info
    markets = await client.public.get_markets(['BTC-USD'])
    btc = markets[0]
    print(f"BTC Price: ${btc.last_price}")
    print(f"Funding Rate: {btc.funding_rate * 100}%")
    
    # Get order book
    ob = await client.public.get_orderbook('BTC-USD')
    print(f"Best Bid: ${ob.best_bid}")
    print(f"Best Ask: ${ob.best_ask}")
    
    await client.close()

asyncio.run(main())
```

### 2. Account Information (Requires API Key)

Set your API key as an environment variable:

```bash
export EXTENDED_API_KEY="your_api_key_here"
```

Then run:

```python
import asyncio
import os
from extended_client import ExtendedClient

async def main():
    api_key = os.getenv('EXTENDED_API_KEY')
    client = ExtendedClient(api_key=api_key, testnet=True)
    
    # Get balance
    balance = await client.account.get_balance()
    print(f"Equity: ${balance.equity}")
    print(f"Available: ${balance.available_for_trade}")
    
    # Get positions
    positions = await client.account.get_positions()
    for pos in positions:
        print(f"{pos.market} {pos.side}: {pos.size} @ ${pos.open_price}")
    
    await client.close()

asyncio.run(main())
```

### 3. WebSocket Real-Time Data

```python
import asyncio
from extended_client import ExtendedClient

async def main():
    client = ExtendedClient(testnet=True)
    ws = client.websocket
    
    await ws.connect()
    
    # Monitor trades
    async def on_trade(data):
        trade = data['data']
        print(f"Trade: {trade['S']} {trade['q']} @ ${trade['p']}")
    
    await ws.subscribe_trades('BTC-USD', on_trade)
    await ws.listen()

asyncio.run(main())
```

## Running Examples

```bash
# Basic market data
python examples/basic_market_data.py

# Monitor liquidations
python examples/liquidation_monitor.py

# Track funding rates
python examples/funding_tracker.py

# Monitor positions (requires API key)
export EXTENDED_API_KEY="your_key"
python examples/monitor_positions.py
```

## Project Structure

```
extended_api_test/
├── extended_client/          # Main package
│   ├── __init__.py
│   ├── client.py            # Main client class
│   ├── auth.py              # Authentication
│   ├── constants.py         # API constants
│   ├── exceptions.py        # Custom exceptions
│   ├── endpoints/           # API endpoint modules
│   │   ├── public.py        # Public market data
│   │   ├── account.py       # Account management
│   │   ├── trading.py       # Order management
│   │   └── websocket.py     # WebSocket streaming
│   ├── models/              # Data models
│   │   ├── market.py        # Market data models
│   │   ├── account.py       # Account models
│   │   ├── order.py         # Order models
│   │   └── response.py      # API response wrapper
│   └── utils/               # Utilities
│       ├── rate_limiter.py  # Rate limiting
│       └── retry.py         # Retry logic
├── examples/                # Usage examples
├── README.md               # Full documentation
├── requirements.txt        # Dependencies
└── setup.py               # Package setup
```

## Key Features

✅ **Complete REST API Coverage**
- Public market data (no auth required)
- Account management (API key required)
- Trading endpoints (API key + Stark key required)

✅ **WebSocket Support**
- Real-time order book
- Live trades and liquidations
- Funding rate updates
- Account updates

✅ **Built-in Rate Limiting**
- Automatic request throttling
- Respects API limits (1,000 req/min)

✅ **Type-Safe Models**
- All API responses mapped to Python dataclasses
- Decimal precision for financial calculations

✅ **Error Handling**
- Custom exception hierarchy
- Retry logic with exponential backoff

## Important Notes

### Trading (Order Placement)

⚠️ Order placement requires **Stark signature generation** (SNIP12 standard).

This library provides the API wrapper, but for actual trading, use the **official Extended Python SDK**:
- https://github.com/x10xchange/python_sdk/tree/starknet

The official SDK handles:
- Stark key management
- SNIP12 signature generation
- Nonce management
- Settlement proof creation

### Rate Limits

- Regular users: **1,000 requests/minute**
- Market makers: **60,000 requests/5 minutes**

Rate limiting is handled automatically by the client.

### Network Selection

```python
# Testnet (recommended for development)
client = ExtendedClient(testnet=True)

# Mainnet (production)
client = ExtendedClient(testnet=False)
```

## Getting API Keys

1. Visit https://extended.exchange/
2. Create an account
3. Navigate to API settings
4. Generate new API key
5. Store securely (never commit to git)

## Support & Resources

- **Extended DEX**: https://extended.exchange/
- **API Docs**: https://api.docs.extended.exchange/
- **User Guide**: https://docs.extended.exchange/
- **Official SDK**: https://github.com/x10xchange/python_sdk/tree/starknet

## Disclaimer

This is an **unofficial** client library. Always:
- Test on testnet first
- Use at your own risk
- Never commit API keys
- Monitor rate limits
- Implement proper error handling

Happy trading! 🚀
