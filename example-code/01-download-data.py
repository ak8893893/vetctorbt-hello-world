import vectorbt as vbt

# 1) 用內建的 YFData 下載資料
price = vbt.YFData.download('BTC-USD').get('Close')  # 收盤價 Series
print(price.head())