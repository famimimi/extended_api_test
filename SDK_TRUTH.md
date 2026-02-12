# 🔍 公式SDKの真実：実はこのプロジェクトと同じラッパーだった！

## 衝撃の事実

**公式SDK（x10-python-trading-starknet）も、内部的にはREST APIとWebSocketを使っている普通のラッパーライブラリです！**

つまり：
- ✅ REST APIでHTTPリクエストを送信
- ✅ WebSocketで接続してストリーミング
- ✅ 署名だけをローカルで生成

**このプロジェクトと本質的には同じアーキテクチャです！**

---

## 📊 実装の詳細比較

### 注文発注の仕組み

#### 公式SDK
```python
# 1. 注文オブジェクトを作成（署名を生成）
order = create_order_object(
    account=stark_account,  # ← 秘密鍵を持っている
    market=market,
    amount_of_synthetic=Decimal("1.0"),
    price=Decimal("63000.1"),
    side=OrderSide.BUY,
    # ...
)

# 2. REST APIに送信
# x10/perpetual/trading_client/order_management_module.py
url = self._get_url("/user/order")
response = await send_post_request(
    session,
    url,
    PlacedOrderModel,
    json=order.to_api_request_json(),  # ← 署名済みJSONを送信
    api_key=self._get_api_key(),
)
```

**つまり：**
1. **ローカルで署名生成**（Rustライブラリ `fast-stark-crypto` 使用）
2. **署名をJSONに含めてREST APIにPOST**
3. サーバーが署名を検証して注文を受理

#### このプロジェクト
```python
# APIエンドポイントは実装済み
await client.trading.place_order(
    market="BTC-USD",
    side="BUY",
    # ...
    settlement={
        "signature": {"r": "...", "s": "..."},  # ← 自分で署名を用意
        "starkKey": "...",
        "collateralPosition": "..."
    }
)
```

**つまり：**
1. ❌ **署名生成機能がない**
2. ✅ **でもREST APIエンドポイントは同じ**
3. 署名さえ用意できれば同じように注文できる

---

## 🔑 唯一の違いは「署名生成機能」だけ！

### 公式SDK が持っている追加機能

#### 1. Stark署名生成（`fast-stark-crypto`）
```python
# x10/perpetual/accounts.py
from fast_stark_crypto import sign

class StarkPerpetualAccount:
    def sign(self, msg_hash: int) -> Tuple[int, int]:
        return sign(private_key=self.__private_key, msg_hash=msg_hash)
```

#### 2. Ethereumウォレット統合
```python
from eth_account import Account

# Ethereumウォレットから自動的にStarkキーを生成
```

#### 3. 便利な注文作成ヘルパー
```python
# x10/perpetual/order_object.py
def create_order_object(...):
    # 1. 注文データを構築
    # 2. ハッシュを計算
    # 3. 署名を生成
    # 4. 署名付き注文オブジェクトを返す
    return NewOrderModel(...)
```

---

## 📡 REST APIとWebSocketの使い方

### REST API（どちらも同じ）

#### 公式SDK
```python
# x10/perpetual/trading_client/order_management_module.py
url = self._get_url("/user/order")
response = await send_post_request(
    session,
    url,
    PlacedOrderModel,
    json=order.to_api_request_json(),
    api_key=self._get_api_key(),
)
```

#### このプロジェクト
```python
# extended_client/client.py
response = await self.session.request(
    'POST',
    '/user/order',
    headers=headers,
    json=order_data
)
```

**→ 同じREST APIエンドポイント `/user/order` を叩いている！**

---

### WebSocket（どちらも同じ）

#### 公式SDK
```python
# x10/perpetual/stream_client/stream_client.py
import websockets

def subscribe_to_orderbooks(self, market_name: str):
    url = f"{self.__api_url}/orderbooks/{market_name}"
    return PerpetualStreamConnection(url, OrderbookUpdateModel)

# x10/perpetual/stream_client/perpetual_stream_connection.py
self.__websocket = await websockets.connect(stream_url)
data = await self.__websocket.recv()
```

#### このプロジェクト
```python
# extended_client/endpoints/websocket.py
import websockets

async def connect(self):
    self.ws = await websockets.connect(self.ws_url)

async def subscribe_orderbook(self, market: str, callback):
    await self.ws.send(json.dumps({
        'type': 'subscribe',
        'channel': 'orderbook',
        'market': market
    }))
```

**→ 同じWebSocket接続を使っている！**

---

## 🎯 結論：このプロジェクトでも取引できる！

### 必要なのは署名生成機能だけ

このプロジェクトに**署名生成機能を追加すれば、公式SDKと同じことができます**！

### オプション1: 公式SDKの署名部分だけ借りる

```python
# 公式SDKから署名機能だけインポート
from x10.perpetual.accounts import StarkPerpetualAccount
from x10.perpetual.order_object import create_order_object

# このプロジェクトのクライアント
from extended_client import ExtendedClient

# 署名用アカウント
stark_account = StarkPerpetualAccount(
    vault=vault,
    private_key=private_key,
    public_key=public_key,
    api_key=api_key,
)

# 注文オブジェクトを作成（署名付き）
order = create_order_object(
    account=stark_account,
    # ...
)

# このプロジェクトのAPIクライアントで送信
client = ExtendedClient(api_key=api_key, testnet=True)
response = await client.request(
    'POST',
    '/user/order',
    json=order.to_api_request_json()
)
```

### オプション2: Rustライブラリを直接使う

```python
from fast_stark_crypto import sign

# 署名を生成
signature = sign(private_key=private_key_int, msg_hash=msg_hash)

# このプロジェクトで注文発注
await client.trading.place_order(
    market="BTC-USD",
    # ...
    settlement={
        "signature": {"r": hex(signature[0]), "s": hex(signature[1])},
        # ...
    }
)
```

### オプション3: このプロジェクトに署名機能を追加

```python
# extended_client/crypto.py を新規作成
from fast_stark_crypto import sign

class StarkSigner:
    def __init__(self, private_key: str):
        self.private_key = int(private_key, 16)
    
    def sign(self, msg_hash: int) -> tuple[int, int]:
        return sign(private_key=self.private_key, msg_hash=msg_hash)

# extended_client/auth.py に統合
class AuthManager:
    def __init__(self, api_key: str, stark_private_key: str):
        self.api_key = api_key
        self.signer = StarkSigner(stark_private_key)
    
    def sign_order(self, order_data: dict) -> dict:
        msg_hash = calculate_order_hash(order_data)
        r, s = self.signer.sign(msg_hash)
        return {"r": hex(r), "s": hex(s)}
```

---

## 💡 重要な気づき

### 公式SDKは「ラッパー + 署名ライブラリ」

```
公式SDK = REST/WebSocketラッパー + Stark署名 + 便利機能
このプロジェクト = REST/WebSocketラッパー
```

**違いは署名生成機能だけ！**

### REST APIとWebSocketは公開されている

Extended DEXのAPIは完全に公開されているので：
- ✅ REST APIでマーケットデータ取得
- ✅ REST APIで注文発注（署名付き）
- ✅ WebSocketでリアルタイムストリーミング

**すべて誰でも使える！**

---

## 🚀 このプロジェクトを取引対応にする方法

### ステップ1: 依存関係を追加

```bash
pip install fast-stark-crypto
```

### ステップ2: 署名モジュールを追加

```python
# extended_client/crypto.py
from fast_stark_crypto import sign
from decimal import Decimal

def calculate_order_hash(order_data: dict) -> int:
    """SNIP12標準で注文のハッシュを計算"""
    # 公式SDKの実装を参考に
    pass

class StarkSigner:
    def __init__(self, private_key: str):
        self.private_key = int(private_key, 16)
    
    def sign_order(self, order_data: dict) -> dict:
        msg_hash = calculate_order_hash(order_data)
        r, s = sign(private_key=self.private_key, msg_hash=msg_hash)
        return {
            "signature": {"r": hex(r), "s": hex(s)},
            "starkKey": hex(self.public_key),
            "collateralPosition": str(self.vault)
        }
```

### ステップ3: TradingAPIを更新

```python
# extended_client/endpoints/trading.py
class TradingAPI:
    async def place_order_simple(
        self,
        market: str,
        side: str,
        qty: Decimal,
        price: Decimal,
        # ...
    ) -> Order:
        # 注文データを構築
        order_data = {...}
        
        # 署名を生成
        settlement = self.client.auth.sign_order(order_data)
        order_data['settlement'] = settlement
        
        # APIに送信
        response = await self.client.request('POST', '/user/order', json=order_data)
        return Order.from_dict(response['data'])
```

---

## 📝 まとめ

### 公式SDKもこのプロジェクトも同じ

どちらも：
- ✅ REST APIを叩いている
- ✅ WebSocketで接続している
- ✅ 同じエンドポイントを使っている

### 唯一の違い

- **公式SDK**: Stark署名を自動生成 (`fast-stark-crypto`)
- **このプロジェクト**: 署名は手動で用意

### つまり

**署名機能を追加すれば、このプロジェクトでも完全に取引できます！**

公式SDKは「便利ラッパー」であって、特別なプロトコルを使っているわけではありません。

---

## 🎓 学習ポイント

1. **DEX APIは標準的なREST + WebSocket**
   - 特別なプロトコルはない
   - 誰でもHTTPリクエストで使える

2. **署名はクライアント側で生成**
   - サーバーには署名済みデータを送る
   - 署名さえ正しければ誰でも注文できる

3. **公式SDKは「便利ツール」**
   - APIラッパー + 署名機能
   - 自分で実装することも可能

4. **このプロジェクトは9割完成している**
   - REST API: ✅ 完全実装
   - WebSocket: ✅ 完全実装
   - 署名機能: ❌ 未実装（でも追加可能）
