"""Trading API endpoints (requires authentication and Stark key)."""

from typing import List, Optional, Dict, Any

from ..models import Order


class TradingAPI:
    """Order management endpoints."""
    
    def __init__(self, client):
        """
        Initialize Trading API.
        
        Args:
            client: ExtendedClient instance
        """
        self.client = client
    
    async def place_order(
        self,
        market: str,
        side: str,
        order_type: str,
        qty: str,
        price: str,
        external_id: str,
        fee: str,
        time_in_force: str,
        expiry_epoch_millis: int,
        nonce: str,
        settlement: Dict[str, Any],
        reduce_only: bool = False,
        post_only: bool = False,
        self_trade_protection_level: Optional[str] = None,
        trigger: Optional[Dict[str, Any]] = None,
        take_profit: Optional[Dict[str, Any]] = None,
        stop_loss: Optional[Dict[str, Any]] = None,
        cancel_id: Optional[str] = None,
        builder_fee: Optional[str] = None,
        builder_id: Optional[int] = None,
    ) -> Order:
        """
        Place a new order.
        
        Note: This method requires proper Stark signature generation.
        Please use the official Extended Python SDK for order placement:
        https://github.com/x10xchange/python_sdk/tree/starknet
        
        Args:
            market: Market name (e.g., 'BTC-USD')
            side: Order side (BUY, SELL)
            order_type: Order type (LIMIT, MARKET, CONDITIONAL, TPSL)
            qty: Order quantity
            price: Order price (required even for MARKET orders)
            external_id: User-defined order ID
            fee: Fee rate in decimal format (e.g., "0.00025" for 0.025%)
            time_in_force: Time in force (GTT, IOC)
            expiry_epoch_millis: Expiry timestamp in milliseconds
            nonce: Nonce (1 to 2^31)
            settlement: Settlement signature object with:
                - signature: {r, s}
                - starkKey: Stark public key
                - collateralPosition: Collateral position ID
            reduce_only: Reduce-only order (default: False)
            post_only: Post-only order (default: False)
            self_trade_protection_level: Self-trade protection (DISABLED, ACCOUNT, CLIENT)
            trigger: Trigger configuration for conditional orders
            take_profit: Take profit configuration for TPSL orders
            stop_loss: Stop loss configuration for TPSL orders
            cancel_id: External ID of order to cancel and replace
            builder_fee: Builder fee (optional)
            builder_id: Builder ID (optional)
        
        Returns:
            Order object
        """
        order_data = {
            'id': external_id,
            'market': market,
            'type': order_type,
            'side': side,
            'qty': qty,
            'price': price,
            'fee': fee,
            'timeInForce': time_in_force,
            'expiryEpochMillis': expiry_epoch_millis,
            'nonce': nonce,
            'settlement': settlement,
            'reduceOnly': reduce_only,
            'postOnly': post_only,
        }
        
        if self_trade_protection_level:
            order_data['selfTradeProtectionLevel'] = self_trade_protection_level
        
        if trigger:
            order_data['trigger'] = trigger
        
        if take_profit:
            order_data['takeProfit'] = take_profit
        
        if stop_loss:
            order_data['stopLoss'] = stop_loss
        
        if cancel_id:
            order_data['cancelId'] = cancel_id
        
        if builder_fee:
            order_data['builderFee'] = builder_fee
        
        if builder_id:
            order_data['builderId'] = builder_id
        
        response = await self.client.request(
            'POST',
            '/user/order',
            json=order_data
        )
        
        return Order.from_dict(response['data'])
    
    async def cancel_order(
        self,
        order_id: Optional[int] = None,
        external_id: Optional[str] = None
    ) -> dict:
        """
        Cancel an order by ID or external ID.
        
        Args:
            order_id: Extended order ID
            external_id: External order ID
        
        Returns:
            Cancellation confirmation
        """
        if order_id:
            response = await self.client.request(
                'DELETE',
                f'/user/order/{order_id}'
            )
        elif external_id:
            response = await self.client.request(
                'DELETE',
                '/user/order',
                params={'externalId': external_id}
            )
        else:
            raise ValueError("Either order_id or external_id must be provided")
        
        return response['data']
    
    async def mass_cancel(
        self,
        order_ids: Optional[List[int]] = None,
        external_order_ids: Optional[List[str]] = None,
        markets: Optional[List[str]] = None,
        cancel_all: bool = False
    ) -> dict:
        """
        Cancel multiple orders at once.
        
        Args:
            order_ids: List of Extended order IDs
            external_order_ids: List of external order IDs
            markets: List of markets to cancel orders in
            cancel_all: Cancel all orders (default: False)
        
        Returns:
            Mass cancellation confirmation
        """
        cancel_data = {}
        
        if order_ids:
            cancel_data['orderIds'] = order_ids
        
        if external_order_ids:
            cancel_data['externalOrderIds'] = external_order_ids
        
        if markets:
            cancel_data['markets'] = markets
        
        if cancel_all:
            cancel_data['cancelAll'] = True
        
        response = await self.client.request(
            'POST',
            '/user/order/massCancel',
            json=cancel_data
        )
        
        return response['data']
    
    async def set_dead_mans_switch(
        self,
        countdown_time: int
    ) -> dict:
        """
        Set Dead Man's Switch to automatically cancel all orders.
        
        Args:
            countdown_time: Seconds until auto-cancel (0 to disable)
        
        Returns:
            Dead Man's Switch confirmation
        """
        response = await self.client.request(
            'POST',
            '/user/deadmanswitch',
            params={'countdownTime': countdown_time}
        )
        
        return response['data']
