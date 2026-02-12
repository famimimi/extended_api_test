"""Account and balance data models."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class Balance:
    """Account balance information."""
    
    collateral_name: str
    balance: Decimal  # Wallet Balance
    equity: Decimal
    available_for_trade: Decimal
    available_for_withdrawal: Decimal
    unrealised_pnl: Decimal
    initial_margin: Decimal
    margin_ratio: Decimal  # 100% = liquidation
    exposure: Decimal
    leverage: Decimal
    updated_time: int
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Balance':
        """Create Balance from API response."""
        return cls(
            collateral_name=data['collateralName'],
            balance=Decimal(data['balance']),
            equity=Decimal(data['equity']),
            available_for_trade=Decimal(data['availableForTrade']),
            available_for_withdrawal=Decimal(data['availableForWithdrawal']),
            unrealised_pnl=Decimal(data['unrealisedPnl']),
            initial_margin=Decimal(data['initialMargin']),
            margin_ratio=Decimal(data['marginRatio']),
            exposure=Decimal(data['exposure']),
            leverage=Decimal(data['leverage']),
            updated_time=int(data['updatedTime'])
        )


@dataclass
class Position:
    """Position information."""
    
    id: int
    account_id: int
    market: str
    side: str  # LONG, SHORT
    leverage: Decimal
    size: Decimal
    value: Decimal
    open_price: Decimal
    mark_price: Decimal
    liquidation_price: Decimal
    margin: Decimal
    unrealised_pnl: Decimal
    realised_pnl: Decimal
    adl: Decimal  # 0-100 percentile
    
    # TP/SL (optional)
    tp_trigger_price: Optional[Decimal] = None
    tp_limit_price: Optional[Decimal] = None
    sl_trigger_price: Optional[Decimal] = None
    sl_limit_price: Optional[Decimal] = None
    
    created_time: int = 0
    updated_time: int = 0
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Position':
        """Create Position from API response."""
        return cls(
            id=data['id'],
            account_id=data['accountId'],
            market=data['market'],
            side=data['side'],
            leverage=Decimal(data['leverage']),
            size=Decimal(data['size']),
            value=Decimal(data['value']),
            open_price=Decimal(data['openPrice']),
            mark_price=Decimal(data['markPrice']),
            liquidation_price=Decimal(data['liquidationPrice']),
            margin=Decimal(data['margin']),
            unrealised_pnl=Decimal(data['unrealisedPnl']),
            realised_pnl=Decimal(data['realisedPnl']),
            adl=Decimal(data['adl']),
            tp_trigger_price=Decimal(data['tpTriggerPrice']) if data.get('tpTriggerPrice') else None,
            tp_limit_price=Decimal(data['tpLimitPrice']) if data.get('tpLimitPrice') else None,
            sl_trigger_price=Decimal(data['slTriggerPrice']) if data.get('slTriggerPrice') else None,
            sl_limit_price=Decimal(data['slLimitPrice']) if data.get('slLimitPrice') else None,
            created_time=int(data.get('createdTime', 0)),
            updated_time=int(data.get('updatedTime', 0))
        )


@dataclass
class AssetOperation:
    """Asset operation (deposit/withdrawal/transfer)."""
    
    id: int
    account_id: int
    type: str  # DEPOSIT, WITHDRAWAL, TRANSFER, CLAIM
    status: str  # CREATED, IN_PROGRESS, COMPLETED, REJECTED
    amount: Decimal
    asset: str
    created_time: int
    updated_time: int
    tx_hash: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'AssetOperation':
        """Create AssetOperation from API response."""
        return cls(
            id=data['id'],
            account_id=data['accountId'],
            type=data['type'],
            status=data['status'],
            amount=Decimal(data['amount']),
            asset=data['asset'],
            created_time=int(data['createdTime']),
            updated_time=int(data['updatedTime']),
            tx_hash=data.get('txHash')
        )


@dataclass
class AccountInfo:
    """Account information."""
    
    id: int
    client_id: int
    sub_account_id: int
    stark_key: str
    created_time: int
    
    @classmethod
    def from_dict(cls, data: dict) -> 'AccountInfo':
        """Create AccountInfo from API response."""
        return cls(
            id=data['id'],
            client_id=data['clientId'],
            sub_account_id=data['subAccountId'],
            stark_key=data['starkKey'],
            created_time=int(data['createdTime'])
        )


@dataclass
class FeeInfo:
    """Fee information."""
    
    maker_fee: Decimal
    taker_fee: Decimal
    builder_fee: Optional[Decimal] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'FeeInfo':
        """Create FeeInfo from API response."""
        return cls(
            maker_fee=Decimal(data['makerFee']),
            taker_fee=Decimal(data['takerFee']),
            builder_fee=Decimal(data['builderFee']) if data.get('builderFee') else None
        )
