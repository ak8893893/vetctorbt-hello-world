import numpy as np
import vectorbt as vbt

# 0) 用內建的 YFData 下載資料
price = vbt.YFData.download('BTC-USD').get('Close')  # 收盤價 Series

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

print("paint portfolio done")
