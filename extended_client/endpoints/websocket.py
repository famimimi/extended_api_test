"""WebSocket client for real-time data streaming."""

import asyncio
import json
import logging
from typing import Callable, Dict, Optional, Any

import websockets

from ..constants import (
    MAINNET_WS_URL,
    TESTNET_WS_URL,
    WS_CHANNEL_ORDERBOOK,
    WS_CHANNEL_TRADES,
    WS_CHANNEL_FUNDING,
    WS_CHANNEL_CANDLES,
    WS_CHANNEL_MARK_PRICE,
    WS_CHANNEL_INDEX_PRICE,
    WS_CHANNEL_ACCOUNT,
)
from ..exceptions import ExtendedWebSocketError

logger = logging.getLogger(__name__)


class ExtendedWebSocket:
    """WebSocket client for Extended DEX real-time data."""
    
    def __init__(self, client, testnet: bool = False):
        """
        Initialize WebSocket client.
        
        Args:
            client: ExtendedClient instance
            testnet: Use testnet WebSocket URL
        """
        self.client = client
        self.ws_url = TESTNET_WS_URL if testnet else MAINNET_WS_URL
        self.ws = None
        self.subscriptions: Dict[str, Callable] = {}
        self._running = False
        self._listen_task = None
    
    async def connect(self):
        """Establish WebSocket connection."""
        try:
            self.ws = await websockets.connect(self.ws_url)
            logger.info(f"Connected to WebSocket: {self.ws_url}")
        except Exception as e:
            logger.error(f"Failed to connect to WebSocket: {e}")
            raise ExtendedWebSocketError(f"WebSocket connection failed: {e}")
    
    async def close(self):
        """Close WebSocket connection."""
        self._running = False
        
        if self._listen_task:
            self._listen_task.cancel()
            try:
                await self._listen_task
            except asyncio.CancelledError:
                pass
        
        if self.ws:
            await self.ws.close()
            logger.info("WebSocket connection closed")
    
    async def subscribe(
        self,
        channel: str,
        callback: Callable[[Dict[str, Any]], None],
        market: Optional[str] = None,
        interval: Optional[str] = None
    ):
        """
        Subscribe to a WebSocket channel.
        
        Args:
            channel: Channel name (orderbook, trades, funding, etc.)
            callback: Async callback function to handle messages
            market: Market name (required for most channels)
            interval: Interval for candles channel
        """
        if not self.ws:
            await self.connect()
        
        # Build subscription message
        sub_message = {
            'type': 'subscribe',
            'channel': channel
        }
        
        if market:
            sub_message['market'] = market
        
        if interval:
            sub_message['interval'] = interval
        
        # Send subscription
        await self.ws.send(json.dumps(sub_message))
        
        # Store callback
        key = f"{channel}:{market or 'global'}:{interval or ''}"
        self.subscriptions[key] = callback
        
        logger.info(f"Subscribed to {channel} for {market or 'all markets'}")
    
    async def unsubscribe(
        self,
        channel: str,
        market: Optional[str] = None,
        interval: Optional[str] = None
    ):
        """
        Unsubscribe from a WebSocket channel.
        
        Args:
            channel: Channel name
            market: Market name
            interval: Interval for candles channel
        """
        if not self.ws:
            return
        
        # Build unsubscribe message
        unsub_message = {
            'type': 'unsubscribe',
            'channel': channel
        }
        
        if market:
            unsub_message['market'] = market
        
        if interval:
            unsub_message['interval'] = interval
        
        # Send unsubscription
        await self.ws.send(json.dumps(unsub_message))
        
        # Remove callback
        key = f"{channel}:{market or 'global'}:{interval or ''}"
        if key in self.subscriptions:
            del self.subscriptions[key]
        
        logger.info(f"Unsubscribed from {channel} for {market or 'all markets'}")
    
    async def listen(self):
        """Listen for WebSocket messages and dispatch to callbacks."""
        if not self.ws:
            await self.connect()
        
        self._running = True
        
        try:
            async for message in self.ws:
                if not self._running:
                    break
                
                try:
                    data = json.loads(message)
                    await self._handle_message(data)
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to decode WebSocket message: {e}")
                except Exception as e:
                    logger.error(f"Error handling WebSocket message: {e}")
        
        except websockets.exceptions.ConnectionClosed:
            logger.warning("WebSocket connection closed")
            if self._running:
                # Attempt to reconnect
                await self._reconnect()
        
        except Exception as e:
            logger.error(f"WebSocket error: {e}")
            raise ExtendedWebSocketError(f"WebSocket error: {e}")
    
    async def _handle_message(self, data: Dict[str, Any]):
        """Handle incoming WebSocket message."""
        channel = data.get('channel')
        market = data.get('market')
        interval = data.get('interval')
        
        # Find matching callback
        key = f"{channel}:{market or 'global'}:{interval or ''}"
        
        if key in self.subscriptions:
            callback = self.subscriptions[key]
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)
            except Exception as e:
                logger.error(f"Error in callback for {key}: {e}")
    
    async def _reconnect(self, max_retries: int = 5):
        """Attempt to reconnect to WebSocket."""
        for attempt in range(max_retries):
            try:
                logger.info(f"Reconnecting... (attempt {attempt + 1}/{max_retries})")
                await self.connect()
                
                # Resubscribe to all channels
                for key, callback in list(self.subscriptions.items()):
                    parts = key.split(':')
                    channel = parts[0]
                    market = parts[1] if parts[1] != 'global' else None
                    interval = parts[2] if len(parts) > 2 and parts[2] else None
                    
                    await self.subscribe(channel, callback, market, interval)
                
                logger.info("Reconnected successfully")
                return
            
            except Exception as e:
                logger.error(f"Reconnection attempt {attempt + 1} failed: {e}")
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        logger.error("Failed to reconnect after maximum retries")
        raise ExtendedWebSocketError("Failed to reconnect to WebSocket")
    
    # Convenience methods for common subscriptions
    
    async def subscribe_orderbook(
        self,
        market: str,
        callback: Callable[[Dict[str, Any]], None]
    ):
        """Subscribe to order book updates."""
        await self.subscribe(WS_CHANNEL_ORDERBOOK, callback, market)
    
    async def subscribe_trades(
        self,
        market: str,
        callback: Callable[[Dict[str, Any]], None]
    ):
        """Subscribe to trade updates."""
        await self.subscribe(WS_CHANNEL_TRADES, callback, market)
    
    async def subscribe_funding(
        self,
        market: str,
        callback: Callable[[Dict[str, Any]], None]
    ):
        """Subscribe to funding rate updates."""
        await self.subscribe(WS_CHANNEL_FUNDING, callback, market)
    
    async def subscribe_candles(
        self,
        market: str,
        interval: str,
        callback: Callable[[Dict[str, Any]], None]
    ):
        """Subscribe to candlestick updates."""
        await self.subscribe(WS_CHANNEL_CANDLES, callback, market, interval)
    
    async def subscribe_mark_price(
        self,
        market: str,
        callback: Callable[[Dict[str, Any]], None]
    ):
        """Subscribe to mark price updates."""
        await self.subscribe(WS_CHANNEL_MARK_PRICE, callback, market)
    
    async def subscribe_index_price(
        self,
        market: str,
        callback: Callable[[Dict[str, Any]], None]
    ):
        """Subscribe to index price updates."""
        await self.subscribe(WS_CHANNEL_INDEX_PRICE, callback, market)
    
    async def subscribe_account(
        self,
        callback: Callable[[Dict[str, Any]], None]
    ):
        """Subscribe to account updates (requires authentication)."""
        await self.subscribe(WS_CHANNEL_ACCOUNT, callback)
