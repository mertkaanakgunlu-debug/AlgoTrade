Low-Latency AlgoTrade Yazılımı — Kapsamlı Analiz ve Roadmap

1. Proje Tanımı

Bu projenin hedefi gerçek HFT değil; düşük gecikmeli, event-driven, risk kontrollü, test edilebilir ve modüler bir algoritmik trading platformu geliştirmektir.

Hedef sistem:

- Gerçek zamanlı piyasa verisi alacak.
- Veriyi normalize edip event olarak işleyecek.
- Strateji motorunda sinyal üretecek.
- Risk motorundan geçirmeden emir göndermeyecek.
- Paper trading ve testnet üzerinde doğrulanacak.
- Canlı işlem moduna ancak tüm güvenlik kontrollerinden sonra geçecek.
- Her emri, sinyali, gecikmeyi, hatayı ve PnL’i loglayacak.
- Dashboard/launcher üzerinden izlenebilir ve durdurulabilir olacak.
- Başlangıçta Python ağırlıklı olacak, ölçülen darboğazlara göre Rust execution katmanı eklenecek.

Projenin doğru adı:

Low-Latency Event-Driven Algorithmic Trading Platform

Bu sistemin amacı “hemen para kazandıran bot” yapmak değil; önce güvenli, ölçülebilir ve genişletilebilir trading altyapısı kurmaktır.

---

2. HFT ile Aradaki Sınır

Bu proje şu anda HFT değildir.

HFT için gerekenler:

- Colocation
- Direct market access
- Exchange-native binary protocol
- Mikrosaniye seviyesinde latency budget
- Profesyonel piyasa verisi
- Sertifikasyon
- Broker/borsa üyeliği
- Büyük sermaye
- Çok ciddi operasyonel risk yönetimi

Bu projenin hedefi:

- Retail API / testnet / broker API üzerinden düşük gecikmeli algoritmik işlem
- WebSocket tabanlı gerçek zamanlı veri işleme
- Order book/tick verisiyle strateji geliştirme
- Paper trading ve canlı küçük sermaye testi
- İleride Rust/C++ execution engine’e evrilebilecek modüler altyapı

Yani bu proje “HFT’ye hazırlık altyapısı” olarak düşünülebilir ama ilk hedef HFT olmamalı.

---

3. Başlangıç Varsayımı

Başlangıç pazarı olarak en pratik seçenek:

Crypto testnet / Binance testnet / BTC-USDT

Neden?

- API erişimi kolay.
- Testnet mevcut.
- 7/24 veri var.
- WebSocket ile gerçek zamanlı akış alınabiliyor.
- Paper trading ve canlı düşük sermaye testi hızlı yapılabiliyor.
- Mevcut proje düşüncene uygun: BTC/USDT, Binance, ccxt, Python backtest/strategy/dashboard çizgisi.

Ancak önemli not:

ccxt prototipleme için iyidir ama düşük gecikmeli execution için ileride native exchange API veya özel yazılmış adapter daha doğru olur.

---

4. Ana Tasarım İlkeleri

4.1 Güvenlik önce gelir

Trading sistemlerinde en büyük risk “strateji kötüydü” değil, çoğu zaman “yazılım kontrolden çıktı” problemidir.

Bu yüzden:

- Risk engine stratejiden bağımsız olacak.
- Her emir risk kontrolünden geçecek.
- Kill switch merkezi olacak.
- Canlı işlem varsayılan olarak kapalı olacak.
- API key’lerde withdrawal izni olmayacak.
- Pozisyon, emir ve bakiye sürekli reconcile edilecek.
- Bot hiçbir zaman “emin değilse devam et” mantığıyla çalışmayacak.
- Sistem belirsizlikte işlem durduracak.

4.2 Önce doğruluk, sonra hız

Yanlış çalışan hızlı sistem tehlikelidir.

Sıralama:

1. Doğru veri
2. Doğru emir durumu
3. Doğru risk kontrolü
4. Doğru backtest
5. Doğru paper trading
6. Ölçülen latency
7. Optimizasyon
8. Rust/C++ migration

4.3 Her şey ölçülecek

Latency ölçülmeden optimize edilmeyecek.

Ölçülecek temel metrikler:

- Market data receive latency
- Parse latency
- Strategy decision latency
- Risk check latency
- Order submit latency
- Exchange acknowledgment latency
- Fill latency
- Reconnect süresi
- Event loop gecikmesi
- CPU/RAM kullanımı
- Error rate
- Reject rate
- Fill ratio
- Slippage
- Net PnL
- Max drawdown

4.4 Event-driven mimari kullanılacak

Sistem polling ağırlıklı değil, event-driven olacak.

Temel event akışı:

Market Data Event
        ↓
Normalizer
        ↓
Event Bus
        ↓
Strategy Engine
        ↓
Signal Event
        ↓
Risk Engine
        ↓
Order Intent
        ↓
Order Manager
        ↓
Execution Adapter
        ↓
Exchange / Broker
        ↓
Execution Report
        ↓
Portfolio / Accounting / Logs / Dashboard

---

5. Önerilen Teknoloji Stack’i

5.1 İlk aşama stack

Dil: Python 3.12+
Async: asyncio
API: FastAPI
WebSocket: websockets / aiohttp
Data validation: Pydantic
Config: pydantic-settings / YAML
Storage: Parquet + SQLite/PostgreSQL
Data analysis: pandas / polars / numpy
Visualization: FastAPI dashboard veya Streamlit başlangıçta
Testing: pytest
Logging: structlog / loguru
Packaging: uv veya poetry
Container: Docker
OS: Geliştirme Windows, production/test için Linux önerilir

5.2 Orta aşama stack

Execution engine: Rust
Rust async runtime: Tokio
Python-Rust bridge: REST/gRPC/ZeroMQ/NATS veya local process IPC
Monitoring: Prometheus + Grafana
Database: PostgreSQL / TimescaleDB
Event log: Parquet / NDJSON
Message bus: NATS / Redis Streams / ZeroMQ

5.3 Neden başlangıçta Python?

Python:

- Hızlı geliştirilir.
- Claude/Sonnet ile iteratif kodlamaya uygundur.
- Backtest ve veri analizi için güçlüdür.
- Hata ayıklaması kolaydır.
- İlk hedef olan paper trading/testnet için yeterlidir.

5.4 Neden ileride Rust?

Rust:

- Düşük gecikme için uygundur.
- Memory safety sağlar.
- C++’a göre daha güvenli geliştirme sağlar.
- Execution engine gibi kritik parçalarda Python’dan daha deterministik davranır.
- Tokio ile async network işleri güçlüdür.

5.5 C++ gerekli mi?

İlk 6-9 ay için hayır.

C++ ancak şu durumda gündeme gelmeli:

- Rust yetersiz kalırsa
- Exchange-native binary protocol entegrasyonu gerekirse
- Çok düşük latency hedeflenirse
- Colocation/direct market access aşamasına geçilirse

Bu proje için mantıklı sıra:

Python MVP
→ Python paper trading
→ Python canlı küçük sermaye
→ Rust execution engine
→ Rust/Python hybrid platform
→ Gerekirse C++/FPGA araştırması

---

6. Sistem Modülleri

6.1 Market Data Collector

Görevleri:

- WebSocket bağlantısı kurmak
- Order book, trade, kline, ticker verisi almak
- Heartbeat kontrolü yapmak
- Reconnect yönetmek
- Gelen veriyi timestamp’lemek
- Ham veriyi kaydetmek
- Normalize edilmiş event üretmek

Örnek event türleri:

TradeEvent
OrderBookSnapshot
OrderBookDelta
TickerEvent
CandleEvent
ConnectionStatusEvent

Kritik noktalar:

- Local receive timestamp alınmalı.
- Exchange timestamp ile local timestamp ayrı tutulmalı.
- Clock drift izlenmeli.
- Bağlantı koparsa sistem otomatik risk-safe moda geçmeli.
- Order book delta kaçırılırsa snapshot reload yapılmalı.

---

6.2 Data Normalizer

Görevleri:

- Farklı exchange formatlarını ortak modele çevirmek
- Symbol formatlarını normalize etmek
- Decimal precision yönetmek
- Timestamp formatlarını standartlaştırmak
- Event sequence kontrolü yapmak

Örnek normalize edilmiş trade event:

class TradeEvent(BaseModel):
    exchange: str
    symbol: str
    trade_id: str
    price: Decimal
    quantity: Decimal
    side: Literal["buy", "sell"]
    exchange_ts: datetime
    received_ts: datetime

Decimal kullanımı önemlidir. Para ve miktar hesaplarında float hatası risklidir.

---

6.3 Event Bus

Görevleri:

- Market data eventlerini ilgili modüllere dağıtmak
- Strategy engine’e veri iletmek
- Risk, OMS, logger, dashboard gibi bileşenleri bağlamak
- Event sırasını korumak
- Backpressure yönetmek

Başlangıçta basit in-process event bus yeterlidir.

İlk sürüm:

asyncio.Queue tabanlı event bus

İleride:

NATS / Redis Streams / ZeroMQ

---

6.4 Strategy Engine

Görevleri:

- Veriyi almak
- Strateji durumunu güncellemek
- Sinyal üretmek
- Emir göndermeye karar vermek
- Pozisyon bilgisini dikkate almak
- Risk motorunu bypass etmemek

Strateji motoru doğrudan exchange’e emir gönderemez.

Sadece şunu üretir:

SignalEvent
OrderIntent

Örnek order intent:

class OrderIntent(BaseModel):
    strategy_id: str
    symbol: str
    side: Literal["buy", "sell"]
    order_type: Literal["market", "limit"]
    quantity: Decimal
    limit_price: Decimal | None
    reason: str
    confidence: float | None
    created_ts: datetime

---

6.5 Risk Engine

Bu sistemin en kritik modülüdür.

Risk engine olmadan canlı işlem moduna geçilmemeli.

Minimum risk kuralları:

Maksimum günlük zarar
Maksimum toplam pozisyon
Maksimum sembol bazlı pozisyon
Maksimum açık emir sayısı
Maksimum emir/saniye
Maksimum kaldıraç
Maksimum trade başına risk
Maksimum slippage
Maksimum ardışık zarar
Minimum bakiye
Maksimum API hata sayısı
Maksimum reconnect sayısı
Veri gecikirse trade durdurma
Order book bozulursa trade durdurma
PnL sapması varsa trade durdurma
Manual kill switch

Risk engine kararları:

APPROVE
REJECT
MODIFY
HALT_STRATEGY
HALT_SYMBOL
KILL_SYSTEM

---

6.6 Order Management System — OMS

OMS, canlı trading sisteminin kalbidir.

Görevleri:

- Order intent almak
- Risk onayını kontrol etmek
- Emir oluşturmak
- Client order id üretmek
- Emir durumunu takip etmek
- Partial fill yönetmek
- Cancel/replace yönetmek
- Duplicate order engellemek
- Execution report işlemek
- Pozisyon güncellemek
- Reconciliation yapmak

Order state machine:

CREATED
RISK_APPROVED
SUBMITTED
ACKNOWLEDGED
PARTIALLY_FILLED
FILLED
CANCEL_REQUESTED
CANCELED
REJECTED
EXPIRED
UNKNOWN

En tehlikeli durum:

UNKNOWN

Eğer emir durumu bilinmiyorsa sistem yeni emir göndermemeli, önce exchange/broker’dan durum doğrulamalı.

---

6.7 Execution Adapter

Görevleri:

- Exchange/broker API’ye emir göndermek
- Cancel emri göndermek
- Emir sorgulamak
- Bakiye/pozisyon çekmek
- API hatalarını normalize etmek
- Rate limit yönetmek
- Retry politikasını uygulamak

Execution adapter strateji bilmez.

Sadece şunu yapar:

OMS → Exchange
Exchange → OMS

Başlangıç adapterleri:

BinanceTestnetAdapter
PaperExchangeAdapter
ReplayExchangeAdapter

İleride:

BinanceLiveAdapter
BybitAdapter
OKXAdapter
BISTBrokerAdapter

---

6.8 Portfolio / Accounting Engine

Görevleri:

- Pozisyon hesaplamak
- Ortalama maliyet hesaplamak
- Realized PnL hesaplamak
- Unrealized PnL hesaplamak
- Fee hesaplamak
- Bakiye güncellemek
- Exchange verisiyle reconcile etmek

Bu modül backtest, paper trading ve canlı trading için ortak kullanılmalı.

---

6.9 Backtesting Engine

İlk backtest basit olabilir ama sonradan event-driven hale gelmelidir.

Seviye 1 backtest:

OHLCV candle
Signal
Position
PnL

Seviye 2 backtest:

Tick data
Spread
Fee
Slippage
Order simulation
Partial fill

Seviye 3 backtest:

Order book replay
Queue approximation
Latency model
Execution simulation

Bu proje için hedef:

Önce Seviye 1
Sonra Seviye 2
Sonra order book replay

---

6.10 Paper Trading Engine

Paper trading engine gerçek piyasa verisini kullanır ama gerçek emir göndermez.

Görevleri:

- Sanal emir oluşturmak
- Emir dolumunu simüle etmek
- Pozisyon/PnL hesaplamak
- Stratejinin canlı veriyle davranışını test etmek
- Risk engine’i gerçekçi şekilde çalıştırmak

Paper trading, backtestten daha önemlidir çünkü sistemin canlı veri, reconnect, gecikme ve sıra dışı durumlarda nasıl davrandığını gösterir.

---

6.11 Dashboard / Launcher

Senin mevcut yaklaşımına uygun olarak launcher tarzı bir kontrol paneli mantıklı olur.

Minimum butonlar:

Health Check
Dashboard Başlat
Market Data Başlat
Paper Trading Başlat
Backtest Çalıştır
Emergency Stop
Logs Aç
Config Aç

Dashboard metrikleri:

Bot durumu
Exchange bağlantısı
Son veri zamanı
Açık pozisyonlar
Açık emirler
PnL
Günlük zarar limiti
Latency p50/p95/p99
Son hatalar
Reject sayısı
Fill ratio
Slippage
CPU/RAM

Emergency Stop gerçek olmalı:

- Yeni emirleri durdurmalı.
- Açık emirleri iptal etmeli.
- Konfigürasyona göre pozisyonu korumalı veya kapatmalı.
- Sistem state’ini "KILLED" yapmalı.
- Yeniden başlatma için manuel onay istemeli.

---

7. Önerilen Repo Yapısı

algotrade/
│
├── CLAUDE.md
├── AlgoTakip.md
├── README.md
├── pyproject.toml
├── .env.example
├── .gitignore
├── docker-compose.yml
│
├── configs/
│   ├── default.yaml
│   ├── paper.yaml
│   ├── testnet.yaml
│   └── live.example.yaml
│
├── apps/
│   ├── dashboard/
│   └── launcher/
│
├── src/
│   └── algotrade/
│       ├── main.py
│       ├── config/
│       ├── common/
│       ├── events/
│       ├── market_data/
│       ├── strategies/
│       ├── risk/
│       ├── oms/
│       ├── execution/
│       ├── portfolio/
│       ├── backtest/
│       ├── paper/
│       ├── storage/
│       ├── monitoring/
│       └── utils/
│
├── rust/
│   └── execution_engine/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── replay/
│   └── e2e/
│
├── data/
│   ├── raw/
│   ├── normalized/
│   ├── backtest/
│   └── reports/
│
├── logs/
│
├── scripts/
│   ├── health_check.py
│   ├── run_dashboard.py
│   ├── run_market_data.py
│   ├── run_paper.py
│   └── emergency_stop.py
│
└── docs/
    ├── architecture.md
    ├── risk_model.md
    ├── order_state_machine.md
    ├── strategy_research.md
    ├── testing_plan.md
    └── deployment.md

---

8. Fazlara Ayrılmış Roadmap

Phase 0 — Proje Tanımı, Güvenlik Kuralları ve Repo Hazırlığı

Amaç

Kod yazmadan önce proje sınırlarını, güvenlik kurallarını ve Claude çalışma disiplinini belirlemek.

Çıktılar

README.md
CLAUDE.md
AlgoTakip.md
docs/architecture.md
docs/risk_model.md
.env.example
.gitignore
configs/default.yaml

Kritik kararlar

Varsayılan mod: paper
Live trading: kapalı
API key: .env
Withdrawal izni: yasak
Leverage: başlangıçta kapalı
Tek sembol: BTC/USDT
Tek exchange: Binance testnet

Acceptance Criteria

- Repo açıldı.
- "CLAUDE.md" içinde canlı işlem güvenlik kuralları yazıldı.
- ".env.example" var ama gerçek key yok.
- "LIVE_TRADING=false" varsayılan.
- "AlgoTakip.md" içinde faz takibi başladı.
- Risk kuralları dokümanda tanımlandı.

Fable 5 görevi

- Mimariyi gözden geçir.
- Eksik güvenlik kurallarını çıkar.
- Phase 1 için teknik spesifikasyon üret.

Sonnet 5 görevi

- Repo skeleton oluştur.
- Config loader yaz.
- Health check scriptini oluştur.
- İlk testleri yaz.

---

Phase 1 — Core Types, Config ve Logging

Amaç

Tüm sistemin kullanacağı ortak veri tiplerini, config yapısını ve log altyapısını kurmak.

Modüller

config/
common/
events/
logging/

Geliştirilecek tipler

TradeEvent
OrderBookSnapshot
OrderBookDelta
SignalEvent
OrderIntent
RiskDecision
Order
ExecutionReport
Position
Balance
PnLReport

Teknik gereksinimler

- Pydantic modelleri
- Decimal tabanlı fiyat/miktar
- UTC timestamp
- Local received timestamp
- Event id
- Strategy id
- Correlation id

Acceptance Criteria

- Tüm modeller unit testten geçer.
- Decimal precision korunur.
- Config dosyası yüklenir.
- Environment variable override çalışır.
- Structured logging çalışır.
- Loglarda API key görünmez.

Sonnet 5 prompt özeti

Core Pydantic event modellerini, config loader'ı ve structured logging altyapısını oluştur.
Canlı trading varsayılan olarak kapalı olsun.
API secret hiçbir logda görünmesin.
Unit testleri yaz ve pytest ile doğrula.

---

Phase 2 — Market Data Collector

Amaç

Binance testnet veya canlı public stream üzerinden veri alıp normalize etmek.

İlk veri türleri

Trade stream
Ticker stream
Kline stream
Order book top-of-book

Sonraki veri türleri

Depth snapshot
Depth delta
Full order book replay

Gereksinimler

- Async WebSocket bağlantısı
- Auto reconnect
- Heartbeat
- Raw event logging
- Normalized event output
- Latency timestamp
- Sequence kontrolü

Acceptance Criteria

- 1 saat boyunca veri kopmadan alınır.
- Bağlantı koparsa reconnect olur.
- Gelen veri raw olarak kaydedilir.
- Normalize edilmiş eventler testten geçer.
- Dashboard/health check son veri zamanını gösterir.
- Veri 5 saniyeden eskiyse sistem status "STALE_DATA" olur.

Risk

- WebSocket kopabilir.
- Veri sırası bozulabilir.
- Exchange timestamp ile local timestamp farklı olabilir.
- Order book delta kaçırılabilir.

Çözüm

- Snapshot reload mekanizması
- Heartbeat monitor
- Sequence kontrolü
- Local timestamp

---

Phase 3 — Storage Layer

Amaç

Ham ve normalize edilmiş veriyi tekrar oynatılabilir şekilde kaydetmek.

Başlangıç formatı

NDJSON
Parquet
SQLite metadata

İleride

PostgreSQL
TimescaleDB
Object storage

Veri dizini

data/raw/binance/BTCUSDT/yyyy-mm-dd/
data/normalized/binance/BTCUSDT/yyyy-mm-dd/
data/backtest/
data/reports/

Acceptance Criteria

- Market data diske yazılır.
- Yazılan veri tekrar okunabilir.
- Replay scripti aynı eventleri aynı sırada üretir.
- Bozuk dosya sistemi çökertmez.
- Disk doluluk oranı izlenir.

---

Phase 4 — Basit Backtester

Amaç

İlk stratejileri hızlı test edebilecek basit backtest altyapısı kurmak.

İlk backtest seviyesi

OHLCV candle
Signal
Position
Fee
Slippage
PnL
Report

Rapor metrikleri

Total return
Net PnL
Gross PnL
Fee
Win rate
Average win
Average loss
Max drawdown
Sharpe
Trade count
Exposure time

Acceptance Criteria

- CSV/Parquet veriyle backtest çalışır.
- Fee ve slippage modele dahildir.
- Sonuç raporu üretilir.
- Grafik veya HTML rapor alınır.
- Aynı veri + aynı config = aynı sonuç.

İlk stratejiler

Moving average crossover
Mean reversion
Breakout
Volatility filter

Önemli kural

Bu fazdaki stratejiler para kazanmak için değil, sistemin doğruluğunu test etmek için yazılacak.

---

Phase 5 — Event-Driven Paper Trading Engine

Amaç

Canlı piyasa verisi üzerinde gerçek emir göndermeden paper trading yapmak.

Gereksinimler

- Gerçek zamanlı market data kullanımı
- Sanal order book / fill simulation
- Fee modeli
- Slippage modeli
- Partial fill simülasyonu
- Pozisyon/PnL takibi
- Risk engine entegrasyonu

Acceptance Criteria

- Paper trading gerçek zamanlı çalışır.
- Strateji sinyal üretir.
- Risk engine order intentleri onaylar/reddeder.
- OMS sanal emir oluşturur.
- Portfolio engine pozisyonu günceller.
- Dashboard PnL ve pozisyon gösterir.
- Emergency stop paper trading’i durdurur.

---

Phase 6 — Risk Engine v1

Amaç

Canlı işlemden önce merkezi risk motoru oluşturmak.

Risk kuralları v1

max_daily_loss
max_position_notional
max_order_notional
max_open_orders
max_orders_per_minute
max_consecutive_losses
min_account_balance
max_data_staleness_ms
max_exchange_errors
kill_switch_enabled

Acceptance Criteria

- Risk engine her order intenti kontrol eder.
- Reddedilen emir loglanır.
- Günlük zarar limiti aşılırsa sistem durur.
- Veri bayatsa emir reddedilir.
- Kill switch aktifse emir reddedilir.
- Unit testlerle tüm risk kuralları doğrulanır.

Kritik not

Risk engine stratejiden bağımsız olacak. Strateji “çok eminim” dese bile risk engine reddedebilir.

---

Phase 7 — OMS v1

Amaç

Order lifecycle yönetimini kurmak.

Order state machine

CREATED
RISK_APPROVED
SUBMITTED
ACKNOWLEDGED
PARTIALLY_FILLED
FILLED
CANCEL_REQUESTED
CANCELED
REJECTED
EXPIRED
UNKNOWN

Gereksinimler

- Client order id
- Idempotency
- Duplicate prevention
- Partial fill handling
- Cancel handling
- Unknown state handling
- Reconciliation hook

Acceptance Criteria

- Order state machine unit testlerden geçer.
- Duplicate order engellenir.
- Partial fill doğru hesaplanır.
- Cancel sonrası durum doğru güncellenir.
- Unknown state durumunda yeni emir durdurulur.

---

Phase 8 — Execution Adapter v1: Testnet

Amaç

Testnet üzerinde gerçek API’ye emir gönderebilen adapter yazmak.

Ön koşul

Live trading hâlâ kapalı. Sadece testnet.

Gereksinimler

- API key .env’den alınır.
- Order submit
- Cancel order
- Query order
- Get balance
- Get position
- Rate limit handling
- Error normalization

Acceptance Criteria

- Testnet market/limit emir gönderilir.
- Emir iptal edilir.
- Emir durumu sorgulanır.
- API hataları normalize edilir.
- Rate limit aşılırsa sistem kontrollü bekler.
- Testnet adapter OMS ile entegre çalışır.

Güvenlik

- Gerçek API key ile test yapılmaz.
- Config içinde "exchange_mode=testnet" zorunlu.
- "LIVE_TRADING=false" iken live endpoint çağrılamaz.

---

Phase 9 — Dashboard ve Launcher

Amaç

Sistemin görünür, izlenebilir ve kontrol edilebilir hale getirilmesi.

Dashboard ekranları

Overview
Market Data
Strategies
Orders
Positions
PnL
Risk
Latency
Logs
Settings

Launcher aksiyonları

Health Check
Dashboard Başlat
Market Data Başlat
Paper Trading Başlat
Backtest Çalıştır
Testnet Bot Başlat
Emergency Stop

Acceptance Criteria

- Dashboard localhost üzerinde açılır.
- Market data status görünür.
- Son event zamanı görünür.
- Açık emirler görünür.
- Pozisyonlar görünür.
- PnL görünür.
- Emergency Stop çalışır.
- Launcher server başlamadan browser açmaya çalışmaz.

---

Phase 10 — Latency Instrumentation

Amaç

Sistemin gecikmesini gerçek metriklerle ölçmek.

Ölçülecek noktalar

market_data_received_ts
event_normalized_ts
strategy_started_ts
strategy_finished_ts
risk_started_ts
risk_finished_ts
order_created_ts
order_submitted_ts
exchange_ack_ts
fill_received_ts

Rapor

p50 latency
p95 latency
p99 latency
max latency
event loop lag
orders per second
events per second
dropped events
queue depth

Acceptance Criteria

- Her event correlation id taşır.
- Latency loglanır.
- Dashboard latency gösterir.
- p95/p99 raporu alınır.
- Queue depth izlenir.
- Darboğaz raporu üretilir.

Önemli karar

Rust’a geçiş ancak bu fazdan sonra gündeme gelmeli. Ölçmeden migration yapılmamalı.

---

Phase 11 — Strategy Research v2

Amaç

Basit stratejilerden daha gerçekçi mikro yapı stratejilerine geçmek.

Strateji adayları

Order book imbalance
Spread mean reversion
Short-term momentum
Volatility breakout
VWAP deviation
Funding rate observer
Liquidity gap detector

İlk ciddi strateji önerisi

Order Book Imbalance + Spread Filter + Volatility Guard

Sinyal fikri:

Bid volume / Ask volume oranı belirli eşik üstündeyse
Spread makulse
Volatilite anormal değilse
Veri bayat değilse
Pozisyon limiti aşılmıyorsa
Limit order gönder

Acceptance Criteria

- Strateji backtestte çalışır.
- Paper trading’de en az 2 hafta izlenir.
- Komisyon sonrası PnL raporlanır.
- Slippage hesaplanır.
- Emirlerin ne kadarı doluyor ölçülür.
- Aşırı optimize edilmiş parametreler reddedilir.

---

Phase 12 — Canlı Küçük Sermaye Testi

Amaç

Sistemi kontrollü şekilde gerçek piyasada test etmek.

Ön koşullar

Paper trading minimum 2 hafta stabil
Risk engine aktif
Emergency stop aktif
Dashboard aktif
API key withdrawal disabled
Maksimum günlük zarar çok düşük
Tek sembol
Düşük sermaye
Düşük emir frekansı

Live mode güvenlikleri

Canlı mod açılırken sistem şunları istemeli:

1. Config live mı?
2. API key live mı?
3. Withdrawal kapalı mı?
4. Günlük zarar limiti tanımlı mı?
5. Maksimum pozisyon tanımlı mı?
6. Emergency stop erişilebilir mi?
7. Son market data güncel mi?
8. Reconciliation başarılı mı?
9. Kullanıcı manuel onay verdi mi?

Acceptance Criteria

- Canlı mod varsayılan olarak kapalıdır.
- Live açmak için manuel config gerekir.
- Sistem ilk canlı testte minimum sermaye ile çalışır.
- Her emir loglanır.
- Günlük zarar limiti aşılırsa sistem durur.
- Emir durumu bilinmiyorsa sistem yeni emir göndermez.

---

Phase 13 — Rust Execution Engine

Amaç

Python tarafında ölçülen latency/kararlılık sınırlarından sonra execution katmanını Rust’a taşımak.

Rust’a taşınacak parçalar

Execution adapter
Order state machine
Risk pre-check subset
Latency-critical event parser
Rate limit handler

Python’da kalacak parçalar

Research
Backtest raporları
Dashboard
Strategy prototyping
Config management
Analysis notebooks

Python-Rust iletişim seçenekleri

HTTP/FastAPI
gRPC
ZeroMQ
NATS
Local TCP
STDIN/STDOUT protocol

Başlangıç önerisi

İlk Rust entegrasyonu ayrı process olarak çalışsın.

Python Strategy/Risk
        ↓
Rust Execution Service
        ↓
Exchange API

Acceptance Criteria

- Rust service testnet emir gönderebilir.
- Python OMS ile haberleşir.
- Idempotency korunur.
- Latency ölçülür.
- Python adapter ile karşılaştırmalı test yapılır.
- Rust service crash olursa Python sistemi trade durdurur.

---

Phase 14 — Hardening, Deployment ve Operasyon

Amaç

Sistemi daha sağlam, izlenebilir ve uzun süre çalışabilir hale getirmek.

Gereksinimler

Docker
systemd service veya Windows service alternatifi
Log rotation
Crash recovery
Alert sistemi
Telegram/Discord bildirimleri
Automated daily report
Config versioning
Database backup
API key rotation
Dependency audit

Acceptance Criteria

- Sistem restart sonrası state reconcile eder.
- Açık emirleri exchange’den doğrular.
- Crash sonrası kör şekilde trade’e devam etmez.
- Günlük rapor üretir.
- Loglar düzenli döndürülür.
- Alarm sistemi çalışır.

---

9. Claude Code Çalışma Planı

9.1 Model rolleri

Fable 5

Kullanım alanı:

Mimari kararlar
Faz planı
Risk modeli
Order state machine tasarımı
Uzun bağlamlı refactor planı
Kod tabanı denetimi
Acceptance criteria yazımı
Güvenlik review

Fable 5’e büyük görev verilebilir ama doğrudan geniş kod değişikliği yaptırılmamalı. Önce plan, sonra küçük PR görevleri çıkarmalı.

Sonnet 5

Kullanım alanı:

Kod yazma
Unit test
Integration test
Refactor
Bug fix
CLI script
Dashboard geliştirme
Adapter implementation

Sonnet 5’e küçük, net, testli görevler verilmeli.

Haiku / küçük model opsiyonel

Kullanım alanı:

Log okuma
Doküman özetleme
Test çıktısı sınıflandırma
Dosya tarama

---

9.2 Claude Code için ana geliştirme disiplini

Her görev şu sırayla yapılmalı:

1. Dosyaları oku
2. Mevcut mimariyi özetle
3. Değişiklik planı yaz
4. Test planı yaz
5. Küçük değişiklik yap
6. Test çalıştır
7. Hata varsa düzelt
8. AlgoTakip.md güncelle
9. Commit önerisi yaz

Claude’a verilecek genel kural:

Canlı trading güvenliklerini gevşetme.
API key veya secret loglama.
Risk engine’i bypass etme.
Test yazmadan kritik modül değiştirme.
Büyük refactor yapmadan önce plan çıkar.
Her faz sonunda acceptance criteria kontrolü yap.

---

10. CLAUDE.md İçeriği İçin Öneri

# AlgoTrade Project Rules

This is a low-latency algorithmic trading platform, not an HFT system.

## Safety Rules

- Live trading must remain disabled by default.
- Never log API keys, secrets, tokens, or private credentials.
- Never bypass the risk engine.
- Every order must pass risk checks before reaching execution.
- If order state is UNKNOWN, stop new order submission.
- If market data is stale, reject new orders.
- If emergency stop is active, reject all orders.
- Withdrawal-enabled API keys must never be used.
- Do not change live trading safeguards without explicit human approval.

## Development Rules

- Make small, reviewable changes.
- Add or update tests for every critical module.
- Update AlgoTakip.md after each phase.
- Prefer deterministic behavior.
- Use Decimal for price and quantity.
- Use UTC timestamps.
- Keep strategy, risk, OMS, and execution separated.
- Do not mix research notebooks with production execution code.

## Verification

Before marking a task complete, run:

```bash
pytest
python scripts/health_check.py

If tests fail, do not proceed to the next phase.


---

# 11. İlk Fable 5 Master Prompt

```text
You are the architect for a low-latency event-driven algorithmic trading platform.

Goal:
Design a safe, testable, modular AlgoTrade system for crypto testnet first, with future Rust execution engine migration.

Non-goals:
- Do not design real HFT.
- Do not bypass risk controls.
- Do not assume live trading is enabled.
- Do not optimize before latency is measured.

Current desired stack:
- Python first
- FastAPI dashboard
- asyncio event-driven core
- Pydantic models
- Parquet/SQLite/PostgreSQL storage
- Binance testnet first
- Rust execution engine later only after latency instrumentation

Please produce:
1. Phase-by-phase implementation plan
2. Repository structure
3. Core data models
4. Risk engine specification
5. OMS state machine specification
6. Testing strategy
7. Acceptance criteria for each phase
8. Sonnet-sized implementation tasks

Each implementation task must be small enough for a coding agent to complete safely with tests.

---

12. İlk Sonnet 5 Implementation Prompt

Implement Phase 0 and Phase 1 skeleton for the low-latency AlgoTrade project.

Requirements:
- Create the repository structure.
- Add README.md, CLAUDE.md, AlgoTakip.md.
- Add .env.example without real secrets.
- Add configs/default.yaml.
- Implement Python package skeleton under src/algotrade.
- Implement config loader.
- Implement core Pydantic event models.
- Use Decimal for price and quantity.
- Use UTC timestamps.
- Add structured logging with secret redaction.
- Add pytest unit tests.
- Add scripts/health_check.py.
- Do not implement live trading.
- Keep LIVE_TRADING disabled by default.
- Do not add real API keys.
- Update AlgoTakip.md with completed work.

After implementation:
- Run pytest.
- Run health_check.py.
- Report changed files and verification results.

---

13. Test Stratejisi

13.1 Unit testler

Test edilecekler:

Event models
Config loader
Risk rules
Order state transitions
Fee calculation
PnL calculation
Decimal precision
Secret redaction
Timestamp handling

13.2 Integration testler

Test edilecekler:

Market data → event bus
Strategy → risk
Risk → OMS
OMS → paper execution
Paper execution → portfolio
Portfolio → dashboard

13.3 Replay testleri

Amaç:

Aynı market data dosyası tekrar oynatıldığında aynı sonuç alınmalı.

same input + same config = same output

13.4 Chaos testleri

Simüle edilecek durumlar:

WebSocket kopması
API timeout
Order reject
Partial fill
Duplicate event
Out-of-order event
Stale market data
Exchange unreachable
Disk full
Config missing
Kill switch triggered

13.5 Live-safety testleri

Canlı mod açılmadan önce şu testler zorunlu:

LIVE_TRADING=false iken live endpoint çağrılamaz.
Risk engine kapatılamaz.
Emergency stop aktifken emir gönderilemez.
API key loglanmaz.
Unknown order state yeni emri durdurur.
Stale data yeni emri durdurur.

---

14. Performans ve Latency Hedefleri

Başlangıç hedefleri gerçekçi olmalı.

Retail API ile çalışırken toplam gecikmenin büyük kısmı senin kodundan değil, network ve exchange API’den gelir.

İlk hedefler:

Market data parse: < 5 ms
Strategy decision: < 5 ms
Risk check: < 2 ms
OMS processing: < 5 ms
Dashboard update: < 1000 ms
Reconnect detection: < 5 s
Stale data detection: < 2 s

İleri hedefler:

Strategy + risk + OMS internal latency p95 < 10 ms
Order submit path p95 ölçülebilir ve loglanabilir
Event queue depth kontrol altında
Dropped event = 0

Rust’a geçiş kararı şu verilere göre alınmalı:

Python internal latency p95 sürekli yüksekse
Event queue backlog oluşuyorsa
Order submit path Python tarafında darboğazsa
CPU kullanımı anormal yükseliyorsa
Garbage collection/jitter problemi varsa

---

15. En Büyük Teknik Riskler

15.1 Emir durumunun yanlış yönetilmesi

Tehlike:

Bot emri gönderdiğini sanır ama exchange reddetmiştir.
Bot emrin iptal olduğunu sanır ama emir dolmuştur.
Bot aynı sinyali iki kez emre çevirmiştir.

Çözüm:

Client order id
Idempotency
Exchange reconciliation
Unknown state handling
Strict OMS state machine

15.2 Backtest ile canlı davranışın farklı olması

Tehlike:

Backtest kârlı görünür, canlıda slippage ve fee yüzünden zarar eder.

Çözüm:

Fee dahil et
Slippage dahil et
Spread dahil et
Partial fill simüle et
Paper trading yap
Forward test yap

15.3 API kopması

Tehlike:

Pozisyon açıkken bot exchange’e erişemez.

Çözüm:

Reconnect policy
Position reconciliation
Emergency stop
Manual intervention mode
Alert system

15.4 Risk engine bypass

Tehlike:

Strateji doğrudan execution adapter çağırır.

Çözüm:

Katmanlı mimari
Code review
Tests
CLAUDE.md kuralı
Execution adapter sadece OMS'den emir kabul eder

15.5 Vibe coding kaynaklı gizli hata

Tehlike:

Claude kodu çalışıyor gibi yazar ama edge-case hatası bırakır.

Çözüm:

Küçük görevler
Test zorunluluğu
Acceptance criteria
Replay test
Property-based test
Manual review
Paper trading

---

16. Canlı İşleme Geçiş Checklist’i

Canlı işlemden önce hepsi “evet” olmalı:

[ ] Paper trading en az 2 hafta stabil çalıştı.
[ ] Risk engine aktif.
[ ] Emergency stop test edildi.
[ ] API key withdrawal disabled.
[ ] Günlük zarar limiti tanımlı.
[ ] Maksimum pozisyon limiti tanımlı.
[ ] Maksimum emir/saniye limiti tanımlı.
[ ] Dashboard çalışıyor.
[ ] Loglar çalışıyor.
[ ] Order state machine testten geçti.
[ ] Partial fill test edildi.
[ ] Reconnect test edildi.
[ ] Stale data durumunda emir reddediliyor.
[ ] Unknown order state durumunda sistem duruyor.
[ ] Reconciliation başarılı.
[ ] İlk canlı sermaye çok düşük.
[ ] Kaldıraç kapalı veya minimum.
[ ] Manuel izleme yapılacak.

---

17. İlk 30 Günlük Uygulama Planı

Gün 1-3

Repo kur
CLAUDE.md yaz
Config yapısı kur
Core event modelleri
Logging
Health check

Gün 4-7

Market data collector
WebSocket bağlantısı
Raw data logging
Normalized event
Reconnect

Gün 8-10

Storage layer
Parquet/NDJSON kayıt
Replay scripti

Gün 11-15

Basit backtester
MA crossover
Mean reversion
Fee/slippage
Backtest raporu

Gün 16-20

Paper trading engine
Portfolio engine
PnL hesaplama
Dashboard başlangıcı

Gün 21-24

Risk engine v1
OMS state machine
Unit/integration testler

Gün 25-27

Binance testnet execution adapter
Testnet emir submit/cancel/query

Gün 28-30

Latency instrumentation
Dashboard latency paneli
Paper trading stabilizasyonu
Phase review

---

18. İlk MVP Tanımı

MVP tamamlandığında sistem şunları yapabilmeli:

BTC/USDT verisini WebSocket ile alır.
Veriyi normalize eder.
Ham ve normalize veriyi kaydeder.
Basit strateji sinyal üretir.
Risk engine sinyali kontrol eder.
Paper trading engine sanal emir oluşturur.
OMS order state takip eder.
Portfolio PnL hesaplar.
Dashboard durumu gösterir.
Emergency stop sistemi durdurur.
Backtest raporu üretir.
Testnet üzerinde güvenli emir denemesi yapabilir.

MVP’nin yapmaması gerekenler:

Gerçek sermayeyle otomatik işlem
Kaldıraçlı agresif işlem
Çok sembollü karmaşık sistem
ML tabanlı karar motoru
Rust migration
HFT optimizasyonu

---

19. Sonuç ve Net Öneri

Bu projeyi şu şekilde yürütmek en sağlıklı yol olur:

1. Python ile güvenli event-driven çekirdeği kur.
2. Backtest + paper trading + risk engine’i tamamla.
3. Binance testnet üzerinde execution adapter yaz.
4. Dashboard ve emergency stop’u erken ekle.
5. En az 2 hafta paper trading ile sistemi izle.
6. Latency instrumentation yapmadan optimizasyon yapma.
7. Canlı küçük sermaye testine ancak checklist tamamlanınca geç.
8. Rust execution engine’i sadece ölçülen ihtiyaç varsa başlat.

Claude görev dağılımı:

Fable 5 = mimar, denetçi, faz planlayıcı, risk reviewer
Sonnet 5 = implementer, test yazıcı, refactor uygulayıcı
Haiku/küçük model = log okuyucu, doküman özetleyici

Bu sistem doğru kurulursa sadece bir trade botu değil, ileride farklı exchange, farklı strateji ve daha düşük gecikmeli execution katmanlarına büyüyebilecek profesyonel bir trading platformu temeli olur.