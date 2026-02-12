# Extended DEX API 完全ガイド - 実装して分かったノウハウ集

このドキュメントは、Extended DEX APIを実際に使ってクライアントライブラリを実装する過程で得られた知見をまとめたものです。

---

## 目次

1. [API基本仕様](#api基本仕様)
2. [認証の仕組み](#認証の仕組み)
3. [注文システムの罠](#注文システムの罠)
4. [WebSocketの注意点](#websocketの注意点)
5. [レート制限対策](#レート制限対策)
6. [エラーハンドリング](#エラーハンドリング)
7. [本番環境での注意](#本番環境での注意)
8. [パフォーマンス最適化](#パフォーマンス最適化)
9. [トラブルシューティング](#トラブルシューティング)
10. [ベストプラクティス](#ベストプラクティス)

---

## API基本仕様

### エンドポイント構造

```
Mainnet REST: https://api.starknet.extended.exchange/api/v1
Testnet REST: https://api.starknet.sepolia.extended.exchange/api/v1
Mainnet WS:   wss://api.starknet.extended.exchange/stream.extended.exchange/v1
Testnet WS:   wss://starknet.sepolia.extended.exchange/stream.extended.exchange/v1
```

**重要な発見:**
- REST APIとWebSocket APIは別のサブドメイン
- WebSocketのURLパスに `/stream.extended.exchange/v1` が含まれる（注意）
- TestnetとMainnetでドメインが大きく異なる

### レスポンス形式

すべてのREST APIレスポンスは以下の形式：

```json
{
  "status": "SUCCESS",  // or "ERROR"
  "data": { ... },      // 実際のデータ
  "error": { ... }      // エラー時のみ
}
```

**実装ポイント:**
- `status` フィールドで成否を判定
- `data` フィールドに実際のレスポンスが入る
- エラー時も200 OKが返ることがある（`status: "ERROR"` で判定）

---

##認証の仕組み

### 3段階の認証レベル

#### 1. Public API（認証不要）
```python
# ヘッダー不要（User-Agentのみ推奨）
headers = {
    'User-Agent': 'your-client/1.0.0'
}
```

**使えるエンドポイント:**
- `/info/markets` - マーケット情報
- `/info/markets/{market}/orderbook` - オーダーブック
- `/info/markets/{market}/trades` - 取引履歴
- `/info/candles/{market}/{type}` - ローソク足
- `/info/{market}/funding` - Funding Rate履歴

#### 2. Private API（API Key必要）
```python
headers = {
    'User-Agent': 'your-client/1.0.0',
    'X-Api-Key': 'your_api_key_here'
}
```

**使えるエンドポイント:**
- `/user/balance` - 残高照会
- `/user/positions` - ポジション照会
- `/user/orders` - 注文照会
- `/user/trades` - 取引履歴
- `/user/leverage` - レバレッジ管理

#### 3. Trading API（API Key + Stark署名）
```python
# リクエストボディに署名を含める
{
  "id": "order-123",
  "market": "BTC-USD",
  // ... その他のパラメータ
  "settlement": {
    "signature": {
      "r": "0x...",  // Stark署名のr値
      "s": "0x..."   // Stark署名のs値
    },
    "starkKey": "0x...",           // Stark公開鍵
    "collateralPosition": "12345"  // Vault ID
  }
}
```

**署名が必要なエンドポイント:**
- `POST /user/order` - 注文作成
- `DELETE /user/order/{id}` - 注文キャンセル
- `POST /user/order/massCancel` - 一括キャンセル

### User-Agentは必須！

**重要:** すべてのリクエストに `User-Agent` ヘッダーが必要です。

```python
headers = {
    'User-Agent': 'your-bot-name/1.0.0'  # 必須
}
```

設定しないと以下のエラーが返る可能性があります：
```json
{
  "status": "ERROR",
  "error": {
    "message": "User-Agent header is required"
  }
}
```

---

## 注文システムの罠

### 1. Market Orderでも価格が必須！

**驚きの仕様:** Extended DEXには**ネイティブなMarket Orderが存在しません**。

```python
# ❌ これは受け付けられない
{
  "type": "MARKET",
  "side": "BUY",
  "qty": "0.1"
  # price がない！
}

# ✅ Market Orderは IOC + 緩い価格制限 で実装
{
  "type": "MARKET",
  "side": "BUY",
  "qty": "0.1",
  "price": "40000",      # 必須！（Mark Price × 1.05 推奨）
  "timeInForce": "IOC"   # Immediate or Cancel
}
```

**推奨価格設定:**
```python
# Long（買い）の場合
market_order_price = mark_price * 1.05  # +5%

# Short（売り）の場合
market_order_price = mark_price * 0.95  # -5%
```

### 2. 有効期限は必須

すべての注文に `expiryEpochMillis` が必要：

```python
import time

# 最大有効期限
expiry = int(time.time() * 1000) + (90 * 24 * 60 * 60 * 1000)  # 90日後（Mainnet）
expiry = int(time.time() * 1000) + (28 * 24 * 60 * 60 * 1000)  # 28日後（Testnet）

order = {
    "expiryEpochMillis": expiry,  # ミリ秒単位
    "timeInForce": "GTT",          # Good Till Time
    # ...
}
```

**注意点:**
- Mainnet: 最大90日
- Testnet: 最大28日
- これを超えるとリジェクトされる

### 3. Fee（手数料率）も必須

注文時に予想される手数料率を指定する必要があります：

```python
# 現在の手数料（2026年2月時点）
maker_fee = 0.000   # 0%
taker_fee = 0.00025 # 0.025%

order = {
    "fee": "0.00025",  # Decimal形式の文字列
    # ...
}
```

**実装ポイント:**
- `/user/fees` エンドポイントで現在の手数料を取得
- Post-only注文ならMaker Fee、それ以外はTaker Fee
- 文字列で指定（`"0.00025"` のように）

### 4. Nonceの管理

各注文に一意のnonceが必要：

```python
import random

nonce = str(random.randint(1, 2**31 - 1))  # 1 から 2^31 の範囲

order = {
    "nonce": nonce,
    # ...
}
```

**注意点:**
- 同じnonceは再利用できない
- 範囲: 1 ≤ nonce ≤ 2^31
- 文字列で指定

### 5. TP/SL注文の複雑さ

Take Profit / Stop Loss注文は**それぞれ個別の署名が必要**：

```json
{
  "type": "TPSL",
  "tpSlType": "ORDER",
  "takeProfit": {
    "triggerPrice": "45000",
    "price": "44500",
    "settlement": {
      "signature": { "r": "...", "s": "..." }  // TP用の署名
    }
  },
  "stopLoss": {
    "triggerPrice": "38000",
    "price": "37500",
    "settlement": {
      "signature": { "r": "...", "s": "..." }  // SL用の署名
    }
  }
}
```

**つまり:** 1つのTP/SL注文に**3つの署名**が必要（メイン注文 + TP + SL）

### 6. 価格制限の罠

各注文タイプで異なる価格制限があります：

#### Limit Order
```python
# Long
order_price <= mark_price * (1 + limit_price_cap)

# Short
order_price >= mark_price * (1 - limit_price_floor)
```

#### Market Order
```python
# Long
order_price <= mark_price * 1.05

# Short  
order_price >= mark_price * 0.95
```

#### Conditional Order
```python
# Short
order_price >= trigger_price * (1 - limit_price_floor)

# Long
order_price <= trigger_price * (1 + limit_price_cap)
```

**実装のコツ:**
- `/info/markets` から `limitPriceCap` と `limitPriceFloor` を取得
- 注文前に価格をバリデーション
- エラーを減らすため、少し余裕を持たせる

---

## WebSocketの注意点

### 1. 接続方式が特殊

Extended DEXのWebSocketは**subscribe型ではなくURL接続型**（公式SDKを調べて判明）：

```python
# ❌ 一般的なWebSocket方式（動かない）
ws = await websockets.connect("wss://api.../v1")
await ws.send(json.dumps({
    "type": "subscribe",
    "channel": "trades",
    "market": "BTC-USD"
}))

# ✅ Extended DEXの方式（URL直接接続）
# 公式SDKより
ws_url = f"{base_url}/publicTrades/BTC-USD"
ws = await websockets.connect(ws_url)
data = await ws.recv()  # 自動でデータが流れてくる
```

**重要な発見:**
- チャンネル購読メッセージを送る必要がない
- URLに市場名を含める
- 接続するだけでデータが流れ始める

### 2. WebSocketのURL構造

```python
# オーダーブック
f"{base_url}/orderbooks/{market}"
f"{base_url}/orderbooks/{market}?depth=10"

# 取引
f"{base_url}/publicTrades/{market}"

# Funding Rate
f"{base_url}/funding/{market}"

# ローソク足
f"{base_url}/candles/{market}/{candle_type}?interval={interval}"

# アカウント更新（認証必要）
f"{base_url}/account"  # ヘッダーにAPI Key
```

### 3. メッセージフォーマット

```json
{
  "type": "snapshot",     // or "update"
  "seq": 123456,          // シーケンス番号
  "data": {
    // 実際のデータ
  }
}
```

**実装ポイント:**
- `type` で初期スナップショットと更新を区別
- `seq` で順序性を保証
- オーダーブックの場合、`snapshot` で全体、`update` で差分

### 4. 再接続処理は必須

WebSocketは頻繁に切断されることがあります：

```python
async def listen_with_reconnect(self, max_retries=5):
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            async for message in self.ws:
                data = json.loads(message)
                await self._handle_message(data)
        
        except websockets.ConnectionClosed:
            retry_count += 1
            wait_time = 2 ** retry_count  # Exponential backoff
            
            await asyncio.sleep(wait_time)
            await self.reconnect()  # 再接続 + 再購読
```

**ベストプラクティス:**
- Exponential backoff（1秒、2秒、4秒...）
- 最大リトライ回数を設定
- 再接続時に購読状態を復元

### 5. 清算検知の方法

取引ストリームで `tradeType` をチェック：

```python
async def on_trade(data):
    trade = data['data']
    
    if trade['tT'] == 'LIQUIDATION':
        size_usd = float(trade['q']) * float(trade['p'])
        print(f"清算検知: {trade['S']} {size_usd:,.0f} USD")
    
    elif trade['tT'] == 'DELEVERAGE':
        print(f"ADL発動: {trade}")
```

**tradeType の種類:**
- `TRADE` - 通常の取引
- `LIQUIDATION` - 清算
- `DELEVERAGE` - ADL（Auto-Deleveraging）

---

## レート制限対策

### 制限値

| ユーザータイプ | 制限 |
|--------------|-----|
| 通常ユーザー | 1,000 リクエスト/分 |
| Market Maker | 60,000 リクエスト/5分 |

### 実装例: Token Bucket Rate Limiter

```python
import asyncio
import time
from collections import deque

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = deque()
        self.lock = asyncio.Lock()
    
    async def acquire(self):
        async with self.lock:
            now = time.time()
            
            # 古いリクエストを削除
            while self.requests and self.requests[0] < now - self.window_seconds:
                self.requests.popleft()
            
            # 制限チェック
            if len(self.requests) >= self.max_requests:
                # 待機時間を計算
                oldest_request = self.requests[0]
                sleep_time = oldest_request + self.window_seconds - now
                
                if sleep_time > 0:
                    await asyncio.sleep(sleep_time)
                    return await self.acquire()  # 再帰的に再試行
            
            # リクエストを記録
            self.requests.append(now)
```

### 429エラーの処理

```python
async def request_with_retry(self, method, endpoint, **kwargs):
    max_retries = 3
    base_delay = 1.0
    
    for attempt in range(max_retries):
        try:
            response = await self.session.request(method, endpoint, **kwargs)
            
            if response.status_code == 429:
                # Rate limit exceeded
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)  # 1s, 2s, 4s
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise RateLimitError("Rate limit exceeded after retries")
            
            return response.json()
        
        except httpx.HTTPError as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(base_delay * (2 ** attempt))
            else:
                raise
```

### ベストプラクティス

1. **WebSocketを優先的に使う**
   - リアルタイムデータはWebSocketで
   - RESTはアカウント情報など必要最小限に

2. **バッチ処理を活用**
   ```python
   # ❌ 悪い例
   for market in markets:
       data = await client.get_market_stats(market)
   
   # ✅ 良い例
   data = await client.get_markets(markets)  # 一括取得
   ```

3. **キャッシュを使う**
   ```python
   from functools import lru_cache
   from time import time
   
   @lru_cache(maxsize=128)
   def get_market_info_cached(market: str, timestamp: int):
       # timestamp は 60秒ごとに更新
       return get_market_info(market)
   
   # 使用時
   current_minute = int(time() / 60)
   info = get_market_info_cached("BTC-USD", current_minute)
   ```

---

## エラーハンドリング

### 注文エラーの種類

```python
class OrderStatusReason:
    NOT_ENOUGH_FUNDS = "NOT_ENOUGH_FUNDS"          # 残高不足
    NO_LIQUIDITY = "NO_LIQUIDITY"                  # 流動性不足
    INVALID_PRICE = "INVALID_PRICE"                # 無効な価格
    SELF_TRADE_PROTECTION = "SELF_TRADE_PROTECTION"# Self-trade防止
    POST_ONLY_FAILED = "POST_ONLY_FAILED"          # Post-only失敗
    REDUCE_ONLY_FAILED = "REDUCE_ONLY_FAILED"      # Reduce-only失敗
    POSITION_TPSL_CONFLICT = "POSITION_TPSL_CONFLICT" # TP/SL競合
    REDUCE_ONLY_MODE = "REDUCE_ONLY_MODE"          # 市場がReduce-onlyモード
    ACCOUNT_LIQUIDATION = "ACCOUNT_LIQUIDATION"    # アカウント清算中
```

### エラーハンドリング戦略

```python
async def place_order_with_retry(self, order_params):
    try:
        order = await self.client.trading.place_order(**order_params)
        return order
    
    except ExtendedAPIError as e:
        error_data = e.response.get('error', {})
        reason = error_data.get('reason')
        
        # リトライ可能なエラー
        if reason in ['NO_LIQUIDITY', 'INVALID_PRICE']:
            # 価格を調整して再試行
            adjusted_params = self.adjust_price(order_params)
            return await self.place_order_with_retry(adjusted_params)
        
        # リトライ不可能なエラー
        elif reason == 'NOT_ENOUGH_FUNDS':
            raise InsufficientFundsError("残高不足です")
        
        elif reason == 'ACCOUNT_LIQUIDATION':
            raise AccountLiquidatedError("アカウントが清算されています")
        
        else:
            raise
```

### APIエラーのパターン

```python
# パターン1: HTTP 200 + status: ERROR
{
  "status": "ERROR",
  "error": {
    "message": "Invalid order price",
    "code": "INVALID_PRICE"
  }
}

# パターン2: HTTP 429
{
  "status": "ERROR",
  "error": {
    "message": "Rate limit exceeded",
    "code": "RATE_LIMIT_EXCEEDED"
  }
}

# パターン3: HTTP 401
{
  "status": "ERROR",
  "error": {
    "message": "Invalid API key",
    "code": "UNAUTHORIZED"
  }
}
```

---

## 本番環境での注意

### 1. API Keyの管理

```python
import os
from pathlib import Path

# ❌ 絶対にやってはいけない
API_KEY = "sk_live_abcdefgh12345678"  # ハードコード

# ✅ 環境変数から読み込む
API_KEY = os.getenv('EXTENDED_API_KEY')

# ✅ 設定ファイルから読み込む（.gitignoreに追加）
from configparser import ConfigParser
config = ConfigParser()
config.read('.env.local')
API_KEY = config.get('extended', 'api_key')
```

**.gitignore に必ず追加:**
```gitignore
.env
.env.local
.env.production
config.ini
secrets.json
```

### 2. 秘密鍵の保護

Stark秘密鍵は**絶対に**リポジトリにコミットしない：

```python
# ✅ 安全な管理方法
from cryptography.fernet import Fernet

# 暗号化して保存
key = Fernet.generate_key()
cipher = Fernet(key)
encrypted_key = cipher.encrypt(stark_private_key.encode())

# 使用時に復号化
stark_private_key = cipher.decrypt(encrypted_key).decode()
```

### 3. ロギング

本番環境では詳細なログを：

```python
import logging

# 構造化ログ
logger = logging.getLogger(__name__)

logger.info(
    "Order placed",
    extra={
        "order_id": order.id,
        "market": order.market,
        "side": order.side,
        "price": str(order.price),
        "qty": str(order.qty),
        "timestamp": time.time()
    }
)

# ❌ 秘密情報をログに出力しない
logger.info(f"API Key: {api_key}")  # 危険！
logger.info(f"Private Key: {private_key}")  # 絶対ダメ！
```

### 4. Dead Man's Switch

取引botが停止したときの安全装置：

```python
async def enable_dead_mans_switch(client, countdown_seconds=300):
    """
    5分以内にリクエストがなければ全注文を自動キャンセル
    """
    await client.trading.set_dead_mans_switch(countdown_seconds)

# 定期的に更新
async def heartbeat():
    while True:
        await enable_dead_mans_switch(client, 300)
        await asyncio.sleep(60)  # 1分ごとに更新
```

### 5. ヘルスチェック

```python
async def health_check(client):
    try:
        # API接続確認
        markets = await client.public.get_markets(['BTC-USD'])
        
        # 残高確認
        balance = await client.account.get_balance()
        
        # WebSocket接続確認
        if not client.websocket.is_connected():
            await client.websocket.reconnect()
        
        return {
            "status": "healthy",
            "api": "ok",
            "websocket": "ok",
            "balance": float(balance.equity)
        }
    
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }

# 定期実行
async def periodic_health_check():
    while True:
        status = await health_check(client)
        if status["status"] == "unhealthy":
            # アラート送信
            await send_alert(status)
        await asyncio.sleep(60)
```

---

## パフォーマンス最適化

### 1. 接続プーリング

```python
import httpx

# ❌ 毎回新しい接続を作る
async def get_data():
    async with httpx.AsyncClient() as client:
        return await client.get(url)

# ✅ 接続を再利用
class ExtendedClient:
    def __init__(self):
        self.session = httpx.AsyncClient(
            timeout=30.0,
            limits=httpx.Limits(
                max_keepalive_connections=10,
                max_connections=20
            )
        )
    
    async def close(self):
        await self.session.aclose()
```

### 2. 並列リクエスト

```python
import asyncio

# ❌ 順次実行
markets = []
for market_name in ['BTC-USD', 'ETH-USD', 'SOL-USD']:
    market = await client.public.get_market_stats(market_name)
    markets.append(market)

# ✅ 並列実行
market_names = ['BTC-USD', 'ETH-USD', 'SOL-USD']
tasks = [client.public.get_market_stats(m) for m in market_names]
markets = await asyncio.gather(*tasks)
```

### 3. データキャッシュ

```python
from datetime import datetime, timedelta

class MarketDataCache:
    def __init__(self, ttl_seconds=60):
        self.cache = {}
        self.ttl = timedelta(seconds=ttl_seconds)
    
    def get(self, key):
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now() - timestamp < self.ttl:
                return data
        return None
    
    def set(self, key, value):
        self.cache[key] = (value, datetime.now())

# 使用例
cache = MarketDataCache(ttl_seconds=30)

async def get_market_cached(market_name):
    cached = cache.get(market_name)
    if cached:
        return cached
    
    data = await client.public.get_markets([market_name])
    cache.set(market_name, data)
    return data
```

### 4. Decimal型の最適化

```python
from decimal import Decimal, getcontext

# 精度を設定（デフォルトは28桁）
getcontext().prec = 18  # 金融計算には十分

# 文字列から直接Decimal作成（高速）
price = Decimal('40000.50')  # ✅ 高速

# floatからDecimal作成（避ける）
price = Decimal(40000.50)  # ❌ 精度が落ちる

# 計算の最適化
def round_price(price: Decimal, tick_size: Decimal) -> Decimal:
    return (price / tick_size).quantize(Decimal('1')) * tick_size
```

---

## トラブルシューティング

### よくある問題と解決方法

#### 1. 「signature verification failed」

**原因:**
- Stark署名が間違っている
- ハッシュ計算が間違っている
- 秘密鍵が間違っている

**解決方法:**
```python
# 公式SDKの署名機能を使う
from x10.perpetual.order_object import create_order_object

order = create_order_object(
    account=stark_account,
    # ...
)
```

#### 2. 「price out of range」

**原因:**
- 価格が許容範囲外

**解決方法:**
```python
# 市場情報から価格制限を取得
market = await client.public.get_markets(['BTC-USD'])[0]

limit_price_cap = market.limit_price_cap      # 例: 0.10 (10%)
limit_price_floor = market.limit_price_floor  # 例: 0.10 (10%)

# 価格をバリデーション
if order_side == "BUY":
    max_price = mark_price * (1 + limit_price_cap)
    order_price = min(order_price, max_price)
else:
    min_price = mark_price * (1 - limit_price_floor)
    order_price = max(order_price, min_price)
```

#### 3. WebSocketが切断される

**原因:**
- ネットワークの不安定
- アイドルタイムアウト
- サーバー側のメンテナンス

**解決方法:**
```python
# Ping/Pong でキープアライブ
async def keep_alive(ws):
    while True:
        try:
            await ws.ping()
            await asyncio.sleep(30)
        except:
            break

# 自動再接続
async def connect_with_retry():
    while True:
        try:
            await ws.connect()
            await asyncio.gather(
                ws.listen(),
                keep_alive(ws)
            )
        except Exception as e:
            logger.error(f"Connection error: {e}")
            await asyncio.sleep(5)
```

#### 4. 「insufficient margin」

**原因:**
- 証拠金不足
- 他のポジション/注文で証拠金が使われている

**解決方法:**
```python
# 残高を確認
balance = await client.account.get_balance()

print(f"Equity: {balance.equity}")
print(f"Available: {balance.available_for_trade}")
print(f"Initial Margin: {balance.initial_margin}")
print(f"Margin Ratio: {balance.margin_ratio}%")

# ポジションサイズを調整
max_position_value = balance.available_for_trade / leverage
order_qty = max_position_value / price
```

#### 5. レート制限エラー

**原因:**
- リクエストが多すぎる

**解決方法:**
```python
# 1. レート制限を実装
rate_limiter = RateLimiter(max_requests=1000, window_seconds=60)
await rate_limiter.acquire()

# 2. WebSocketを使う
# REST APIの代わりにWebSocketでリアルタイムデータを取得

# 3. バッチ処理
# 複数の市場情報を一括取得
markets = await client.public.get_markets(['BTC-USD', 'ETH-USD', 'SOL-USD'])
```

---

## ベストプラクティス

### 1. エラーハンドリングは必須

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10)
)
async def place_order_safe(client, **kwargs):
    try:
        return await client.trading.place_order(**kwargs)
    except ExtendedAPIError as e:
        logger.error(f"Order failed: {e}")
        raise
```

### 2. ロギングを充実させる

```python
import logging
import json

# 構造化ログ
class StructuredLogger:
    def __init__(self, name):
        self.logger = logging.getLogger(name)
    
    def log_order(self, action, order):
        self.logger.info(json.dumps({
            "action": action,
            "order_id": order.id,
            "market": order.market,
            "side": order.side,
            "price": str(order.price),
            "qty": str(order.qty),
            "timestamp": time.time()
        }))
```

### 3. テストは必須

```python
import pytest
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_place_order():
    client = ExtendedClient(api_key="test_key", testnet=True)
    
    # モックレスポンス
    mock_response = {
        "status": "SUCCESS",
        "data": {
            "id": 123,
            "status": "NEW",
            # ...
        }
    }
    
    with patch.object(client, 'request', new=AsyncMock(return_value=mock_response)):
        order = await client.trading.place_order(...)
        assert order.id == 123
        assert order.status == "NEW"
```

### 4. 設定を外部化

```yaml
# config.yaml
extended:
  testnet: true
  rate_limit: 1000
  timeout: 30.0
  
trading:
  max_position_size: 10000  # USD
  max_leverage: 10
  default_slippage: 0.001  # 0.1%
  
monitoring:
  health_check_interval: 60
  alert_webhook: "https://discord.com/api/webhooks/..."
```

```python
import yaml

with open('config.yaml') as f:
    config = yaml.safe_load(f)

client = ExtendedClient(
    testnet=config['extended']['testnet'],
    rate_limit=config['extended']['rate_limit']
)
```

### 5. Graceful Shutdown

```python
import signal

class TradingBot:
    def __init__(self):
        self.running = True
        signal.signal(signal.SIGINT, self.shutdown)
        signal.signal(signal.SIGTERM, self.shutdown)
    
    def shutdown(self, signum, frame):
        logger.info("Shutdown signal received")
        self.running = False
    
    async def run(self):
        try:
            while self.running:
                await self.main_loop()
        finally:
            await self.cleanup()
    
    async def cleanup(self):
        logger.info("Cleaning up...")
        
        # 全注文をキャンセル
        await self.client.trading.mass_cancel(cancel_all=True)
        
        # 接続を閉じる
        await self.client.websocket.close()
        await self.client.close()
        
        logger.info("Shutdown complete")
```

---

## まとめ

### 重要な発見

1. **Extended DEXのAPIは標準的**
   - REST API（普通のHTTP）
   - WebSocket（標準的なWS）
   - 特別なプロトコルは不要

2. **署名がすべて**
   - 取引にはStark署名が必須
   - 公式SDKの `fast-stark-crypto` が最も確実
   - 署名さえあれば誰でもAPI利用可能

3. **Market Orderは存在しない**
   - IOC注文として実装
   - 価格パラメータは必須

4. **WebSocketは直接接続型**
   - URLに市場名を含める
   - 購読メッセージは不要
   - 接続すれば自動でデータ配信

5. **レート制限は厳格**
   - 1,000 req/min（通常ユーザー）
   - WebSocketを積極的に活用
   - バッチ処理とキャッシュが重要

### 推奨構成

```python
# 監視・分析用
extended_client (このプロジェクト)
- 軽量
- WebSocket監視
- マーケットデータ取得

# 取引用
x10-python-trading-starknet (公式SDK)
- Stark署名生成
- 注文発注
- 入出金機能
```

### 次のステップ

1. **Testnetで徹底的にテスト**
   - 注文フロー
   - エラーハンドリング
   - WebSocket安定性

2. **本番環境準備**
   - API Key管理
   - ロギング設定
   - モニタリング

3. **リスク管理実装**
   - ポジションサイズ制限
   - ストップロス必須
   - Dead Man's Switch

---

## リファレンス

- **API Documentation**: https://api.docs.extended.exchange/
- **公式SDK**: https://github.com/x10xchange/python_sdk/tree/starknet
- **このプロジェクト**: `/Users/fami/Documents/PyWS/extended_api_test`

---

**作成日**: 2026-02-13  
**作成者**: API実装プロジェクトチーム  
**バージョン**: 1.0.0
