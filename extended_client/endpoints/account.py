"""Account and balance API endpoints (requires authentication)."""

from typing import List, Optional

from ..models import (
    AccountInfo,
    Balance,
    Position,
    Order,
    Fill,
    FundingPayment,
    AssetOperation,
    FeeInfo,
)


class AccountAPI:
    """Account management endpoints."""
    
    def __init__(self, client):
        """
        Initialize Account API.
        
        Args:
            client: ExtendedClient instance
        """
        self.client = client
    
    async def get_account_info(self) -> AccountInfo:
        """
        Get account information.
        
        Returns:
            AccountInfo object
        """
        response = await self.client.request(
            'GET',
            '/user/account/info'
        )
        
        return AccountInfo.from_dict(response['data'])
    
    async def get_balance(self) -> Balance:
        """
        Get account balance information.
        
        Returns:
            Balance object
        """
        response = await self.client.request(
            'GET',
            '/user/balance'
        )
        
        return Balance.from_dict(response['data'])
    
    async def get_positions(
        self,
        market: Optional[str] = None
    ) -> List[Position]:
        """
        Get open positions.
        
        Args:
            market: Filter by market name (optional)
        
        Returns:
            List of Position objects
        """
        params = {}
        if market:
            params['market'] = market
        
        response = await self.client.request(
            'GET',
            '/user/positions',
            params=params
        )
        
        return [Position.from_dict(p) for p in response['data']]
    
    async def get_position_history(
        self,
        market: Optional[str] = None,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 1000
    ) -> List[Position]:
        """
        Get position history.
        
        Args:
            market: Filter by market name (optional)
            start_time: Start timestamp in milliseconds
            end_time: End timestamp in milliseconds
            limit: Maximum number of records (default: 1000, max: 10000)
        
        Returns:
            List of Position objects
        """
        params = {'limit': limit}
        
        if market:
            params['market'] = market
        if start_time:
            params['startTime'] = start_time
        if end_time:
            params['endTime'] = end_time
        
        response = await self.client.request(
            'GET',
            '/user/positions/history',
            params=params
        )
        
        return [Position.from_dict(p) for p in response['data']]
    
    async def get_orders(
        self,
        market: Optional[str] = None
    ) -> List[Order]:
        """
        Get open orders.
        
        Args:
            market: Filter by market name (optional)
        
        Returns:
            List of Order objects
        """
        params = {}
        if market:
            params['market'] = market
        
        response = await self.client.request(
            'GET',
            '/user/orders',
            params=params
        )
        
        return [Order.from_dict(o) for o in response['data']]
    
    async def get_order_history(
        self,
        market: Optional[str] = None,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 1000
    ) -> List[Order]:
        """
        Get order history.
        
        Args:
            market: Filter by market name (optional)
            start_time: Start timestamp in milliseconds
            end_time: End timestamp in milliseconds
            limit: Maximum number of records (default: 1000, max: 10000)
        
        Returns:
            List of Order objects
        """
        params = {'limit': limit}
        
        if market:
            params['market'] = market
        if start_time:
            params['startTime'] = start_time
        if end_time:
            params['endTime'] = end_time
        
        response = await self.client.request(
            'GET',
            '/user/orders/history',
            params=params
        )
        
        return [Order.from_dict(o) for o in response['data']]
    
    async def get_order_by_id(self, order_id: int) -> Order:
        """
        Get order by Extended ID.
        
        Args:
            order_id: Extended order ID
        
        Returns:
            Order object
        """
        response = await self.client.request(
            'GET',
            f'/user/orders/{order_id}'
        )
        
        return Order.from_dict(response['data'])
    
    async def get_order_by_external_id(self, external_id: str) -> Order:
        """
        Get order by external ID.
        
        Args:
            external_id: External order ID
        
        Returns:
            Order object
        """
        response = await self.client.request(
            'GET',
            f'/user/orders/external/{external_id}'
        )
        
        return Order.from_dict(response['data'])
    
    async def get_trades(
        self,
        market: Optional[str] = None,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 1000
    ) -> List[Fill]:
        """
        Get trade history (fills).
        
        Args:
            market: Filter by market name (optional)
            start_time: Start timestamp in milliseconds
            end_time: End timestamp in milliseconds
            limit: Maximum number of records (default: 1000, max: 10000)
        
        Returns:
            List of Fill objects
        """
        params = {'limit': limit}
        
        if market:
            params['market'] = market
        if start_time:
            params['startTime'] = start_time
        if end_time:
            params['endTime'] = end_time
        
        response = await self.client.request(
            'GET',
            '/user/trades',
            params=params
        )
        
        return [Fill.from_dict(f) for f in response['data']]
    
    async def get_funding_history(
        self,
        market: Optional[str] = None,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 1000
    ) -> List[FundingPayment]:
        """
        Get funding payment history.
        
        Args:
            market: Filter by market name (optional)
            start_time: Start timestamp in milliseconds
            end_time: End timestamp in milliseconds
            limit: Maximum number of records (default: 1000, max: 10000)
        
        Returns:
            List of FundingPayment objects
        """
        params = {'limit': limit}
        
        if market:
            params['market'] = market
        if start_time:
            params['startTime'] = start_time
        if end_time:
            params['endTime'] = end_time
        
        response = await self.client.request(
            'GET',
            '/user/funding/history',
            params=params
        )
        
        return [FundingPayment.from_dict(f) for f in response['data']]
    
    async def get_asset_operations(
        self,
        operation_type: Optional[str] = None,
        status: Optional[str] = None,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 1000
    ) -> List[AssetOperation]:
        """
        Get asset operations (deposits, withdrawals, transfers).
        
        Args:
            operation_type: Filter by type (DEPOSIT, WITHDRAWAL, TRANSFER, CLAIM)
            status: Filter by status (CREATED, IN_PROGRESS, COMPLETED, REJECTED)
            start_time: Start timestamp in milliseconds
            end_time: End timestamp in milliseconds
            limit: Maximum number of records
        
        Returns:
            List of AssetOperation objects
        """
        params = {'limit': limit}
        
        if operation_type:
            params['type'] = operation_type
        if status:
            params['status'] = status
        if start_time:
            params['startTime'] = start_time
        if end_time:
            params['endTime'] = end_time
        
        response = await self.client.request(
            'GET',
            '/user/assetOperations',
            params=params
        )
        
        return [AssetOperation.from_dict(a) for a in response['data']]
    
    async def get_fees(self) -> FeeInfo:
        """
        Get current fee rates.
        
        Returns:
            FeeInfo object
        """
        response = await self.client.request(
            'GET',
            '/user/fees'
        )
        
        return FeeInfo.from_dict(response['data'])
    
    async def get_leverage(self, market: str) -> dict:
        """
        Get current leverage for a market.
        
        Args:
            market: Market name (e.g., 'BTC-USD')
        
        Returns:
            Dictionary with leverage information
        """
        response = await self.client.request(
            'GET',
            '/user/leverage',
            params={'market': market}
        )
        
        return response['data']
    
    async def set_leverage(
        self,
        market: str,
        leverage: float
    ) -> dict:
        """
        Set leverage for a market.
        
        Args:
            market: Market name (e.g., 'BTC-USD')
            leverage: Desired leverage (e.g., 10 for 10x)
        
        Returns:
            Updated leverage information
        """
        response = await self.client.request(
            'PATCH',
            '/user/leverage',
            json={
                'market': market,
                'leverage': str(leverage)
            }
        )
        
        return response['data']
