import vectorbt as vbt

symbols = ["BTC-USD", "ETH-USD"]
price = vbt.YFData.download(symbols, missing_index='drop').get('Close')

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

print(pf_multi.stats())             # 這是 agg_func_mean，那個 warning 可以先無視

# ---- 這段是重點：用 MultiIndex 的 'symbol' 那層來選 ----
btc_mask = pf_multi.wrapper.columns.get_level_values('symbol') == 'BTC-USD'
eth_mask = pf_multi.wrapper.columns.get_level_values('symbol') == 'ETH-USD'

pf_btc = pf_multi[pf_multi.wrapper.columns[btc_mask]]
pf_eth = pf_multi[pf_multi.wrapper.columns[eth_mask]]

# 現在 pf_btc / pf_eth 都只剩一個 column，plot 不會再抱怨
pf_btc.plot().show()
pf_eth.plot().show()

print('graph done')