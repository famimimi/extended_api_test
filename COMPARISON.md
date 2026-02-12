# 公式SDK vs このプロジェクトの比較

## 📊 概要比較表

| 項目 | 公式SDK (x10-python-trading-starknet) | このプロジェクト (extended-client) |
|------|--------------------------------------|----------------------------------|
| **パッケージ名** | `x10-python-trading-starknet` | `extended-client` |
| **主な目的** | 完全な取引プラットフォーム | APIラッパー・データ取得 |
| **Stark署名** | ✅ 完全サポート (Rustライブラリ使用) | ❌ 未実装（公式SDK使用を推奨） |
| **注文発注** | ✅ 可能 | ⚠️ APIは実装済みだが署名は別途必要 |
| **HTTPライブラリ** | `aiohttp` | `httpx` |
| **依存関係** | 多い（Ethereum統合含む） | 最小限 |
| **Rust拡張** | ✅ `fast-stark-crypto` (高速署名) | ❌ なし |
| **アカウント作成** | ✅ オンボーディング機能あり | ❌ なし |
| **L1/L2ブリッジ** | ✅ 入出金機能あり | ❌ なし |

---

## 🔑 主な違い

### 1. **Stark署名とセキュリティ**

#### 公式SDK
```python
from x10.perpetual.accounts import StarkPerpetualAccount
from fast_stark_crypto import sign  # Rustライブラリ

# アカウント初期化（秘密鍵を保持）
stark_account = StarkPerpetualAccount(
    vault=vault,
    private_key=private_key,  # Stark秘密鍵
    public_key=public_key,
    api_key=api_key,
)

# 署名処理（Rustで高速化）
signature = stark_account.sign(msg_hash)
```

#### このプロジェクト
```python
from extended_client import ExtendedClient

# 認証はAPI Keyのみ
client = ExtendedClient(
    api_key=api_key,  # API Keyだけ
    # stark_private_key は署名実装がないため未対応
)

# 署名は実装されていない（NotImplementedError）
```

**結論**: 公式SDKは暗号署名機能を持つ「トレーディングクライアント」、このプロジェクトは「データ取得ライブラリ」

---

### 2. **注文発注機能**

#### 公式SDK
```python
from x10.perpetual.order_object import create_order_object

# 注文オブジェクトを作成（署名も自動生成）
new_order = create_order_object(
    account=stark_account,
    starknet_domain=ENDPOINT_CONFIG.starknet_domain,
    market=market,
    side=OrderSide.BUY,
    amount_of_synthetic=Decimal("1.0"),
    price=Decimal("63000.1"),
    time_in_force=TimeInForce.GTT,
)

# 注文を発注
placed_order = await trading_client.orders.place_order(order=new_order)
```

#### このプロジェクト
```python
# APIエンドポイントは実装済みだが...
await client.trading.place_order(
    market="BTC-USD",
    side="BUY",
    # ... 多数のパラメータ
    settlement={
        "signature": {"r": "...", "s": "..."},  # ← これを自分で生成する必要あり
        "starkKey": "...",
        "collateralPosition": "..."
    }
)
```

**結論**: 公式SDKは注文発注が簡単、このプロジェクトは署名を別途用意する必要がある

---

### 3. **機能範囲**

#### 公式SDK - 完全な取引プラットフォーム

✅ **オンボーディング**
- Ethereumウォレットから自動アカウント作成
- L2キーペアの自動生成
- サブアカウント管理

✅ **入出金**
- L1→L2ブリッジ（入金）
- L2→L1ブリッジ（出金）
- USDC預金機能

✅ **取引**
- 注文作成・キャンセル
- Stark署名の自動生成
- TP/SL注文
- 条件付き注文

✅ **アカウント管理**
- 残高照会
- ポジション管理
- 注文履歴
- レバレッジ変更

✅ **マーケットデータ**
- 市場情報
- オーダーブック
- 取引履歴

✅ **WebSocket**
- リアルタイムストリーミング

---

#### このプロジェクト - データ取得と監視

✅ **Public API（認証不要）**
- マーケット情報
- オーダーブック
- 取引履歴
- Funding Rate
- ローソク足データ
- Open Interest

✅ **Account API（API Key必要）**
- 残高照会
- ポジション確認
- 注文履歴
- 取引履歴
- Funding支払履歴
- レバレッジ変更

✅ **WebSocket**
- オーダーブック配信
- リアルタイム取引
- Funding Rate更新
- 清算モニタリング
- アカウント更新

⚠️ **Trading API（部分実装）**
- APIエンドポイントは実装済み
- Stark署名生成は未実装
- 実際の取引には公式SDK併用が必要

❌ **未実装**
- オンボーディング
- L1/L2ブリッジ
- アカウント作成
- Stark署名生成

---

### 4. **依存関係の違い**

#### 公式SDK
```toml
aiohttp = ">=3.10.11"
eth-account = ">=0.12.0"           # Ethereum統合
fast-stark-crypto = "==0.3.8"      # Rustベースの署名ライブラリ
pydantic = ">=2.9.0"
websockets = ">=12.0,<14.0"
sortedcontainers = ">=2.4.0"
tenacity = "^9.1.2"                # リトライロジック
# ... 他多数
```

#### このプロジェクト
```txt
httpx>=0.27.0                      # HTTPクライアント
websockets>=12.0                   # WebSocket
# 開発用
pytest>=8.0.0
black>=24.0.0
```

**結論**: 公式SDKは重量級（Ethereum統合・Rust拡張含む）、このプロジェクトは軽量

---

## 🎯 どちらを使うべきか？

### 公式SDK (x10-python-trading-starknet) を使うべき場合

✅ **実際に取引したい**
- 注文を発注する
- 自動取引botを作る
- ポジションを管理する

✅ **フル機能が必要**
- アカウント作成から取引まで全て
- 入出金機能が必要
- セキュアな署名処理

✅ **公式サポートが必要**
- 本番環境で使う
- 保証された実装

**インストール:**
```bash
pip install x10-python-trading-starknet
```

**使用例:**
```python
from x10.perpetual.accounts import StarkPerpetualAccount
from x10.perpetual.configuration import TESTNET_CONFIG
from x10.perpetual.trading_client import PerpetualTradingClient

stark_account = StarkPerpetualAccount(
    vault=vault,
    private_key=private_key,
    public_key=public_key,
    api_key=api_key,
)

trading_client = PerpetualTradingClient.create(TESTNET_CONFIG, stark_account)

# 注文発注
placed_order = await trading_client.place_order(
    market_name="BTC-USD",
    amount_of_synthetic=Decimal("1"),
    price=Decimal("63000.1"),
    side=OrderSide.SELL,
)
```

---

### このプロジェクト (extended-client) を使うべき場合

✅ **データ分析・監視がメイン**
- マーケットデータの収集
- 価格モニタリング
- Funding Rate追跡
- 清算モニタリング

✅ **取引はしない（見るだけ）**
- 自分のポジション確認
- 市場分析
- アービトラージ検出
- Whale監視

✅ **軽量なライブラリが欲しい**
- Ethereum統合不要
- Rust拡張不要
- シンプルなAPI

✅ **カスタマイズしたい**
- 自分でコードを改造
- 特定機能だけ使う

**インストール:**
```bash
pip install -r requirements.txt
```

**使用例:**
```python
from extended_client import ExtendedClient

client = ExtendedClient(testnet=True)

# マーケットデータ取得
markets = await client.public.get_markets()
orderbook = await client.public.get_orderbook('BTC-USD')

# WebSocket監視
ws = client.websocket
await ws.subscribe_trades('BTC-USD', on_trade_callback)
await ws.listen()
```

---

## 🔄 併用パターン

両方のライブラリを組み合わせることも可能です：

```python
# このプロジェクトでデータ監視
from extended_client import ExtendedClient

# 公式SDKで取引実行
from x10.perpetual.trading_client import PerpetualTradingClient

# データ監視用
monitor_client = ExtendedClient(testnet=True)

# 取引用
trading_client = PerpetualTradingClient.create(config, stark_account)

# 例: 清算を検知したら取引実行
async def on_liquidation(data):
    if data['tT'] == 'LIQUIDATION':
        # 大きな清算を検知
        if float(data['q']) * float(data['p']) > 100000:
            # 公式SDKで注文発注
            await trading_client.place_order(...)

await monitor_client.websocket.subscribe_trades('BTC-USD', on_liquidation)
```

---

## 📝 まとめ

| ユースケース | 推奨ライブラリ |
|------------|--------------|
| **実際に取引する** | 公式SDK |
| **自動取引bot** | 公式SDK |
| **マーケットデータ分析** | このプロジェクト |
| **清算・Funding監視** | このプロジェクト |
| **アービトラージ検出** | このプロジェクト（複数DEX比較） |
| **ポジション確認のみ** | このプロジェクト |
| **軽量な実装** | このプロジェクト |
| **入出金機能** | 公式SDK |
| **アカウント作成** | 公式SDK |
| **学習・教育目的** | このプロジェクト（コードが読みやすい） |

**ベストプラクティス**: 
- 監視・分析 → このプロジェクト
- 実際の取引 → 公式SDK
- 本格的なbot → 両方を組み合わせる
