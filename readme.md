1. vectorbt 是什麼？適合你嗎？

定位：Python 的量化回測 / 分析庫，用 pandas + NumPy + Numba 向量化 做回測，主打「同時測上千種參數組合也不慢」。
vectorbt.dev

常見用途

技術指標運算（MA、RSI、MACD…）

產生進出場訊號（entries / exits）

用 vbt.Portfolio 做回測（手續費、滑價、槓桿、TP/SL 等）

做 parameter sweep / grid search 找策略組合

你習慣 pandas / NumPy 的話，vectorbt 的思維會很順。


2. 安裝 & 基本環境
```commandline

pip install vectorbt yfinance
# 若你是 Jupyter / VSCode Notebook 記得也裝 matplotlib
pip install matplotlib

```

官方文件：
vectorbt.dev
https://vectorbt.dev/?utm_source=chatgpt.com

快速入門頁：
vectorbt.dev
https://vectorbt.dev/getting-started/usage/?utm_source=chatgpt.com


3. 第一步：下載資料 & 看價差
以下範例：回測 BTC-USD 的簡單均線交叉策略。

```python
import vectorbt as vbt

# 1) 用內建的 YFData 下載資料
price = vbt.YFData.download('BTC-USD').get('Close')  # 收盤價 Series
print(price.head())


```

4. 最基礎：買入持有（buy & hold）回測

```python

# 假設 2014 年用 100 美金一路持有 BTC 到現在
pf_hold = vbt.Portfolio.from_holding(price, init_cash=100)

print("總獲利：", pf_hold.total_profit())
print("總報酬率：", pf_hold.total_return())


```

這就是官方 usage 範例之一。
vectorbt.dev

常用的 Portfolio 指標（以 pf_hold 為例）：
vectorbt.dev
+1

pf_hold.stats()         # 回傳一個 summary DataFrame
pf_hold.total_return()
pf_hold.max_drawdown()
pf_hold.sharpe_ratio()


畫圖：

pf_hold.plot().show()

5. 入門重點：from_signals 策略回測核心

關鍵概念：

price：價格序列 (Series / DataFrame)

entries：布林值，同樣 index，哪一天要「進場」

exits：布林值，哪一天要「出場」

Portfolio.from_signals(price, entries, exits, ...)：根據訊號自動建倉 / 平倉、處理 TP/SL、避免重複進場等。
vectorbt.dev
+1

5.1 建一個 MA Cross 策略

策略：

fast_ma(10) 上穿 slow_ma(50) → 進場

fast_ma 下穿 slow_ma → 出場

import numpy as np

# 1) 計算技術指標
fast_ma = vbt.MA.run(price, 10)   # 10 日均線
slow_ma = vbt.MA.run(price, 50)   # 50 日均線

# 2) 產生訊號 (布林 Series)
entries = fast_ma.ma_crossed_above(slow_ma)
exits   = fast_ma.ma_crossed_below(slow_ma)

# 3) 用 from_signals 來回測
pf_ma = vbt.Portfolio.from_signals(
    price,
    entries,
    exits,
    init_cash=10000,
    fees=0.001,        # 手續費 (0.1%)
    slippage=0.0005,   # 滑價 (0.05%)
    freq='1D',         # 資料頻率，給年化指標用
)

print(pf_ma.stats())
pf_ma.plot().show()


這整個邏輯與官方 usage 的 MA 範例幾乎相同，只是加上了 fee / slippage / freq。
vectorbt.dev
+1

6. 多商品、多參數同時回測（vectorbt 強項）
6.1 多商品：BTC/ETH 同時回測同一個策略
symbols = ["BTC-USD", "ETH-USD"]
price = vbt.YFData.download(symbols, missing_index='drop').get('Close')
# price 會是一個 DataFrame，columns = ['BTC-USD', 'ETH-USD']

fast_ma = vbt.MA.run(price, 10)
slow_ma = vbt.MA.run(price, 50)

entries = fast_ma.ma_crossed_above(slow_ma)
exits   = fast_ma.ma_crossed_below(slow_ma)

pf_multi = vbt.Portfolio.from_signals(
    price,
    entries,
    exits,
    init_cash=10000,
    fees=0.001,
    slippage=0.0005,
    freq='1D',
)

print(pf_multi.stats())     # 對每個 symbol 給一組統計
pf_multi.plot().show()


這類「一次給多個 symbol」的操作在官方 usage 裡也有展示。
vectorbt.dev

6.2 多參數 grid search（例如 fast=10,20,30 / slow=50,100）

vectorbt 的 indicator 通常可以把參數設為陣列，產生 多維 的結果，最後 Portfolio 也會對應多維。

fast_windows = [10, 20, 30]
slow_windows = [50, 100]

fast_ma = vbt.MA.run(price, fast_windows)   # shape: (time, fast_window)
slow_ma = vbt.MA.run(price, slow_windows)   # shape: (time, slow_window)

# 廣播成 (time, fast, slow) 三維
entries = fast_ma.ma_crossed_above(slow_ma)
exits   = fast_ma.ma_crossed_below(slow_ma)

pf_grid = vbt.Portfolio.from_signals(
    price,
    entries,
    exits,
    init_cash=10000,
    fees=0.001,
    slippage=0.0005,
    freq='1D',
)

# 看哪組參數最好
stats = pf_grid.stats()
print(stats)             # index 會是 MultiIndex (fast, slow)

# 例如找最大總報酬率
best_idx = stats['Total Return [%]'].idxmax()
print("最佳參數組合：", best_idx)
print(stats.loc[best_idx])


背後靠的是 vectorbt 自己的 broadcasting 機制，能把 scalar/Series/ndarray 等廣播成同一 shape，一次丟進 from_signals 計算。
GitHub
+1

7. 看細節：交易紀錄 / 部位 / 指標

假設用 pf = pf_ma：

# 每一筆 trade 的紀錄
trades = pf.trades
print(trades.records_readable)  # 比較人類可讀的格式

# 每一個 position (一進一出) 的紀錄
positions = pf.positions
print(positions.records_readable)

# 欄位像是：
# - entry_idx, exit_idx
# - entry_price, exit_price
# - pnl, return, duration 等等


這類用法也有在中文教學中出現。
Guolei 的程式設計 Notebook

8. from_signals 常用參數小抄

vbt.Portfolio.from_signals(price, entries, exits, ...) 常用參數：
vectorbt.dev

init_cash: 初始現金

fees: 手續費比例（單邊）

slippage: 滑價比例

size: 每次下單數量（可以是常數、Series 或陣列）

direction: 'longonly' / 'shortonly' / 'both'

accumulate: True 時可以「加碼」而非平倉重開

tp_stop, sl_stop: 設定 TP / SL 比例

freq: 資料頻率 ('1D', '4H' 等)，影響年化計算

9. 示範：加上 TP/SL 的策略

例：每筆倉位

止盈：10%

止損：5%

pf_tp_sl = vbt.Portfolio.from_signals(
    price,
    entries,
    exits,
    init_cash=10000,
    fees=0.001,
    slippage=0.0005,
    freq='1D',
    tp_stop=0.10,   # take profit 10%
    sl_stop=0.05,   # stop loss 5%
)

print(pf_tp_sl.stats())
pf_tp_sl.plot().show()


from_signals 會在價格達到 TP/SL 時自動平倉。
vectorbt.dev
+1

10. 下一步可以學什麼？

如果你要更進階，推薦幾個方向：

完整官方 Getting Started + Usage

Docs 首頁 + Usage 章節：
vectorbt.dev
+1

更完整的新手文章

AlgoTrading101 的 vectorbt 教學（從安裝到 plot）：
algotrading101.com
+1

IBKR Quant 的 intro：
interactivebrokers.com

Pro / VBT (vectorbt.pro)：付費版，有更多 tutorial、Portfolio 強化功能：
vectorbt.pro
+1

11. 如果你要我幫你客製化

你可以直接丟：「我想用 vectorbt 做 某某策略（例如：永/永、永/現套利、N 日高低突破…）」，順便貼一下：

你會用到哪些資料（幣安現貨 OHLCV? 永續 Funding?）

策略描述（進場 / 出場 / 加碼 / 減碼規則）

要不要手續費 / 滑價 / 槓桿

我可以直接幫你寫一個 完整 Python 檔（含 import、資料抓取、回測、畫圖、印 stats），你貼進 VSCode / Jupyter 就能跑。