"""Market data models."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class Market:
    """Market information and statistics."""
    
    name: str
    asset_name: str
    asset_precision: int
    collateral_asset_name: str
    active: bool
    status: str
    
    # Statistics
    daily_volume: Decimal
    daily_volume_base: Optional[Decimal]
    daily_price_change_percentage: Decimal
    last_price: Decimal
    mark_price: Decimal
    index_price: Decimal
    funding_rate: Decimal
    next_funding_time: int
    open_interest: Decimal
    open_interest_base: Optional[Decimal]
    
    # Trading Configuration
    min_order_size: Decimal
    max_leverage: Decimal
    max_position_value: Decimal
    max_num_orders: int
    limit_price_cap: Optional[Decimal] = None
    limit_price_floor: Optional[Decimal] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Market':
        """Create Market from API response."""
        stats = data.get('marketStats', {})
        config = data.get('tradingConfig', {})
        
        return cls(
            name=data['name'],
            asset_name=data['assetName'],
            asset_precision=data['assetPrecision'],
            collateral_asset_name=data['collateralAssetName'],
            active=data['active'],
            status=data['status'],
            daily_volume=Decimal(stats.get('dailyVolume', 0)),
            daily_volume_base=Decimal(stats['dailyVolumeBase']) if stats.get('dailyVolumeBase') else None,
            daily_price_change_percentage=Decimal(stats.get('dailyPriceChangePercentage', 0)),
            last_price=Decimal(stats.get('lastPrice', 0)),
            mark_price=Decimal(stats.get('markPrice', 0)),
            index_price=Decimal(stats.get('indexPrice', 0)),
            funding_rate=Decimal(stats.get('fundingRate', 0)),
            next_funding_time=int(stats.get('nextFundingTime', 0)),
            open_interest=Decimal(stats.get('openInterest', 0)),
            open_interest_base=Decimal(stats['openInterestBase']) if stats.get('openInterestBase') else None,
            min_order_size=Decimal(config.get('minOrderSize', 0)),
            max_leverage=Decimal(config.get('maxLeverage', 0)),
            max_position_value=Decimal(config.get('maxPositionValue', 0)),
            max_num_orders=int(config.get('maxNumOrders', 0)),
            limit_price_cap=Decimal(config['limitPriceCap']) if config.get('limitPriceCap') else None,
            limit_price_floor=Decimal(config['limitPriceFloor']) if config.get('limitPriceFloor') else None,
        )


@dataclass
class OrderBook:
    """Order book data."""
    
    market: str
    bids: list[tuple[Decimal, Decimal]]  # [(price, qty), ...]
    asks: list[tuple[Decimal, Decimal]]
    
    @property
    def best_bid(self) -> Optional[Decimal]:
        """Get the best bid price."""
        return self.bids[0][0] if self.bids else None
    
    @property
    def best_ask(self) -> Optional[Decimal]:
        """Get the best ask price."""
        return self.asks[0][0] if self.asks else None
    
    @property
    def spread(self) -> Optional[Decimal]:
        """Calculate the spread between best bid and ask."""
        if self.best_bid and self.best_ask:
            return self.best_ask - self.best_bid
        return None
    
    @classmethod
    def from_dict(cls, data: dict, market: str) -> 'OrderBook':
        """Create OrderBook from API response."""
        bids = [(Decimal(price), Decimal(qty)) for price, qty in data.get('bids', [])]
        asks = [(Decimal(price), Decimal(qty)) for price, qty in data.get('asks', [])]
        
        return cls(
            market=market,
            bids=bids,
            asks=asks
        )


@dataclass
class Trade:
    """Trade data."""
    
    id: int
    market: str
    side: str
    trade_type: str
    timestamp: int
    price: Decimal
    quantity: Decimal
    
    @classmethod
    def from_dict(cls, data: dict, market: str = None) -> 'Trade':
        """Create Trade from API response."""
        return cls(
            id=data['i'],
            market=market or data.get('m'),
            side=data['S'],
            trade_type=data.get('tT', 'TRADE'),
            timestamp=data['T'],
            price=Decimal(data['p']),
            quantity=Decimal(data['q'])
        )


@dataclass
class Candle:
    """Candlestick data."""
    
    timestamp: int
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Candle':
        """Create Candle from API response."""
        return cls(
            timestamp=data['T'],
            open=Decimal(data['o']),
            high=Decimal(data['h']),
            low=Decimal(data['l']),
            close=Decimal(data['c']),
            volume=Decimal(data['v'])
        )


@dataclass
class FundingRate:
    """Funding rate data."""
    
    market: str
    funding_rate: Decimal
    next_funding_time: int
    timestamp: Optional[int] = None
    
    @classmethod
    def from_dict(cls, data: dict, market: str = None) -> 'FundingRate':
        """Create FundingRate from API response."""
        return cls(
            market=market or data.get('market'),
            funding_rate=Decimal(data.get('fundingRate', 0)),
            next_funding_time=int(data.get('nextFundingTime', 0)),
            timestamp=data.get('timestamp')
        )
