"""Public API endpoints (no authentication required)."""

from typing import List, Optional

from ..constants import (
    INTERVAL_1M,
    CANDLE_TRADES,
)
from ..models import Market, OrderBook, Trade, Candle, FundingRate


class PublicAPI:
    """Public market data endpoints."""
    
    def __init__(self, client):
        """
        Initialize Public API.
        
        Args:
            client: ExtendedClient instance
        """
        self.client = client
    
    async def get_markets(
        self,
        markets: Optional[List[str]] = None
    ) -> List[Market]:
        """
        Get market information and statistics.
        
        Args:
            markets: List of market names (e.g., ['BTC-USD', 'ETH-USD'])
                    If None, returns all markets
        
        Returns:
            List of Market objects
        """
        params = {}
        if markets:
            params['market'] = markets
        
        response = await self.client.request(
            'GET',
            '/info/markets',
            params=params
        )
        
        return [Market.from_dict(m) for m in response['data']]
    
    async def get_market_stats(self, market: str) -> Market:
        """
        Get statistics for a specific market.
        
        Args:
            market: Market name (e.g., 'BTC-USD')
        
        Returns:
            Market object with statistics
        """
        response = await self.client.request(
            'GET',
            f'/info/markets/{market}/stats'
        )
        
        return Market.from_dict(response['data'])
    
    async def get_orderbook(self, market: str) -> OrderBook:
        """
        Get order book for a market.
        
        Args:
            market: Market name (e.g., 'BTC-USD')
        
        Returns:
            OrderBook object
        """
        response = await self.client.request(
            'GET',
            f'/info/markets/{market}/orderbook'
        )
        
        return OrderBook.from_dict(response['data'], market)
    
    async def get_trades(
        self,
        market: str,
        limit: int = 100
    ) -> List[Trade]:
        """
        Get recent trades for a market.
        
        Args:
            market: Market name (e.g., 'BTC-USD')
            limit: Number of trades to return (default: 100)
        
        Returns:
            List of Trade objects
        """
        response = await self.client.request(
            'GET',
            f'/info/markets/{market}/trades',
            params={'limit': limit}
        )
        
        return [Trade.from_dict(t, market) for t in response['data']]
    
    async def get_candles(
        self,
        market: str,
        interval: str = INTERVAL_1M,
        candle_type: str = CANDLE_TRADES,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 1000
    ) -> List[Candle]:
        """
        Get candlestick data for a market.
        
        Args:
            market: Market name (e.g., 'BTC-USD')
            interval: Candle interval (1m, 5m, 15m, 30m, 1h, 4h, 1d)
            candle_type: Type of candles (trades, mark-prices, index-prices)
            start_time: Start timestamp in milliseconds
            end_time: End timestamp in milliseconds
            limit: Maximum number of candles (default: 1000, max: 10000)
        
        Returns:
            List of Candle objects
        """
        params = {
            'interval': interval,
            'limit': limit
        }
        
        if start_time:
            params['startTime'] = start_time
        if end_time:
            params['endTime'] = end_time
        
        response = await self.client.request(
            'GET',
            f'/info/candles/{market}/{candle_type}',
            params=params
        )
        
        return [Candle.from_dict(c) for c in response['data']]
    
    async def get_funding_rates(
        self,
        market: str,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 1000
    ) -> List[FundingRate]:
        """
        Get historical funding rates for a market.
        
        Args:
            market: Market name (e.g., 'BTC-USD')
            start_time: Start timestamp in milliseconds
            end_time: End timestamp in milliseconds
            limit: Maximum number of records (default: 1000, max: 10000)
        
        Returns:
            List of FundingRate objects
        """
        params = {'limit': limit}
        
        if start_time:
            params['startTime'] = start_time
        if end_time:
            params['endTime'] = end_time
        
        response = await self.client.request(
            'GET',
            f'/info/{market}/funding',
            params=params
        )
        
        return [FundingRate.from_dict(f, market) for f in response['data']]
    
    async def get_open_interests(
        self,
        market: str,
        interval: str = INTERVAL_1M,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 300
    ) -> List[dict]:
        """
        Get historical open interest data for a market.
        
        Args:
            market: Market name (e.g., 'BTC-USD')
            interval: Data interval (1m, 5m, 15m, 30m, 1h, 4h, 1d)
            start_time: Start timestamp in milliseconds
            end_time: End timestamp in milliseconds
            limit: Maximum number of records (default: 300)
        
        Returns:
            List of open interest data dictionaries
        """
        params = {
            'interval': interval,
            'limit': limit
        }
        
        if start_time:
            params['startTime'] = start_time
        if end_time:
            params['endTime'] = end_time
        
        response = await self.client.request(
            'GET',
            f'/info/{market}/open-interests',
            params=params
        )
        
        return response['data']
