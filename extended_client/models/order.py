"""Order data models."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class Order:
    """Order information."""
    
    id: int
    external_id: str
    account_id: int
    market: str
    type: str  # LIMIT, MARKET, CONDITIONAL, TPSL
    side: str  # BUY, SELL
    status: str  # NEW, FILLED, CANCELLED, etc.
    status_reason: Optional[str]
    
    price: Decimal
    average_price: Optional[Decimal]
    qty: Decimal
    filled_qty: Decimal
    payed_fee: Decimal
    
    reduce_only: bool
    post_only: bool
    time_in_force: str  # GTT, IOC
    expire_time: int
    
    # Conditional order
    trigger: Optional[dict] = None
    
    # TPSL order
    tpsl_type: Optional[str] = None  # ORDER, POSITION
    take_profit: Optional[dict] = None
    stop_loss: Optional[dict] = None
    
    created_time: int = 0
    updated_time: int = 0
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Order':
        """Create Order from API response."""
        return cls(
            id=data['id'],
            external_id=data['externalId'],
            account_id=data['accountId'],
            market=data['market'],
            type=data['type'],
            side=data['side'],
            status=data['status'],
            status_reason=data.get('statusReason'),
            price=Decimal(data['price']),
            average_price=Decimal(data['averagePrice']) if data.get('averagePrice') else None,
            qty=Decimal(data['qty']),
            filled_qty=Decimal(data['filledQty']),
            payed_fee=Decimal(data['payedFee']),
            reduce_only=data.get('reduceOnly', False),
            post_only=data.get('postOnly', False),
            time_in_force=data['timeInForce'],
            expire_time=int(data['expireTime']),
            trigger=data.get('trigger'),
            tpsl_type=data.get('tpslType'),
            take_profit=data.get('takeProfit'),
            stop_loss=data.get('stopLoss'),
            created_time=int(data.get('createdTime', 0)),
            updated_time=int(data.get('updatedTime', 0))
        )


@dataclass
class Fill:
    """Trade fill information."""
    
    id: int
    order_id: int
    market: str
    side: str
    price: Decimal
    qty: Decimal
    fee: Decimal
    timestamp: int
    liquidity: str  # MAKER, TAKER
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Fill':
        """Create Fill from API response."""
        return cls(
            id=data['id'],
            order_id=data['orderId'],
            market=data['market'],
            side=data['side'],
            price=Decimal(data['price']),
            qty=Decimal(data['qty']),
            fee=Decimal(data['fee']),
            timestamp=int(data['timestamp']),
            liquidity=data['liquidity']
        )


@dataclass
class FundingPayment:
    """Funding payment information."""
    
    id: int
    market: str
    position_id: int
    funding_rate: Decimal
    payment: Decimal
    timestamp: int
    
    @classmethod
    def from_dict(cls, data: dict) -> 'FundingPayment':
        """Create FundingPayment from API response."""
        return cls(
            id=data['id'],
            market=data['market'],
            position_id=data['positionId'],
            funding_rate=Decimal(data['fundingRate']),
            payment=Decimal(data['payment']),
            timestamp=int(data['timestamp'])
        )
