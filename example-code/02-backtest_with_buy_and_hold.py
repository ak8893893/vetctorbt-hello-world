import vectorbt as vbt

# 1) 用內建的 YFData 下載資料
price = vbt.YFData.download('BTC-USD').get('Close')  # 收盤價 Series
print(price.head())

# 假設 2014 年用 100 美金一路持有 BTC 到現在
pf_hold = vbt.Portfolio.from_holding(price, init_cash=100)

print("總獲利：", pf_hold.total_profit())
print("總報酬率：", pf_hold.total_return())

stats = pf_hold.stats()
print(stats)
pf_hold.total_return()
max_dd = stats["Max Drawdown [%]"]
sharpe = stats["Sharpe Ratio"]

print("Max Drawdown:", max_dd)
print("Sharpe Ratio:", sharpe)

# 畫圖
pf_hold.plot().show()
print("paint portfolio done")
