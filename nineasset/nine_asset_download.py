"""
9资产组合数据下载脚本
Nine-Asset Portfolio Data Download Script

资产列表:
1. U.S. Bonds - AGG (iShares Core U.S. Aggregate Bond ETF)
2. U.S. Total Equities - VTI (Vanguard Total Stock Market ETF)
3. Developed Market Equities ex US - VEA (Vanguard FTSE Developed Markets ETF)
4. Emerging Market Equities - VWO (Vanguard FTSE Emerging Markets ETF)
5. Hedge Funds - QAI (IQ Hedge Multi-Strategy Tracker ETF)
6. Global REITs - REET (iShares Global REIT ETF)
7. Commodities - DBC (Invesco DB Commodity Index Tracking Fund)
8. Gold - GLD (SPDR Gold Shares)
9. Bitcoin - BTC-USD
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# 配置
OUTPUT_DIR = "data/nine_asset"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 9资产配置
ASSETS = {
    'us_bonds': 'AGG',           # 美国债券
    'us_equity': 'VTI',          # 美国股票总市场
    'dev_ex_us': 'VEA',          # 美国以外发达市场
    'emerging': 'VWO',            # 新兴市场
    'hedge_fund': 'QAI',         # 对冲基金策略
    'global_reit': 'REET',       # 全球房地产
    'commodities': 'DBC',        # 大宗商品
    'gold': 'GLD',               # 黄金
    'bitcoin': 'BTC-USD'         # 比特币
}

# 时间范围：最近10年
end_date = datetime.now()
start_date = end_date - timedelta(days=365*10)

print("="*80)
print("9资产组合数据下载")
print("="*80)
print(f"时间范围: {start_date.date()} 至 {end_date.date()}")
print(f"总资产数: {len(ASSETS)}")
print("\n资产列表:")
for i, (name, ticker) in enumerate(ASSETS.items(), 1):
    print(f"  {i}. {name.upper():15s} → {ticker}")

# 下载数据
print("\n" + "="*80)
print("开始下载数据...")
print("="*80)

all_prices = pd.DataFrame()
download_status = {}

for asset_name, ticker in ASSETS.items():
    try:
        print(f"\n下载 {asset_name.upper():15s} ({ticker})...", end=" ")

        # 下载数据
        data = yf.download(ticker, start=start_date, end=end_date, progress=False)

        # 处理多层索引和数据类型
        if isinstance(data.columns, pd.MultiIndex):
            price_data = data['Close'].squeeze()
        elif 'Close' in data.columns:
            price_data = data['Close'].squeeze()
        else:
            price_data = data.iloc[:, 0].squeeze()

        # 确保是Series类型
        if isinstance(price_data, pd.DataFrame):
            price_data = price_data.iloc[:, 0]

        # 转换为DataFrame并命名
        price_df = price_data.to_frame(name=asset_name)

        # 添加到总数据框
        if all_prices.empty:
            all_prices = price_df
        else:
            all_prices = all_prices.join(price_df, how='outer')

        download_status[asset_name] = f"✓ 成功 ({len(price_df)} 天)"
        print(f"✓ ({len(price_df)} 天)")

    except Exception as e:
        download_status[asset_name] = f"✗ 失败: {str(e)}"
        print(f"✗ 失败")
        print(f"  错误: {str(e)}")

# 数据对齐和前向填充
print("\n" + "="*80)
print("数据处理...")
print("="*80)

# 前向填充缺失值
all_prices = all_prices.ffill()
all_prices = all_prices.bfill()

# 删除仍有缺失值的行
initial_rows = len(all_prices)
all_prices = all_prices.dropna()
final_rows = len(all_prices)

print(f"初始行数: {initial_rows}")
print(f"删除缺失后: {final_rows}")
print(f"数据范围: {all_prices.index[0].date()} 至 {all_prices.index[-1].date()}")

# 计算收益率
returns = all_prices.pct_change().dropna()

# 保存数据
prices_file = os.path.join(OUTPUT_DIR, 'prices.csv')
returns_file = os.path.join(OUTPUT_DIR, 'returns.csv')

all_prices.to_csv(prices_file)
returns.to_csv(returns_file)

print(f"\n✓ 价格数据已保存: {prices_file}")
print(f"✓ 收益率数据已保存: {returns_file}")

# 数据摘要
print("\n" + "="*80)
print("数据摘要")
print("="*80)

summary = pd.DataFrame({
    '资产': [name.upper() for name in all_prices.columns],
    '数据点数': [all_prices[col].notna().sum() for col in all_prices.columns],
    '起始价格': [f"${all_prices[col].iloc[0]:.2f}" for col in all_prices.columns],
    '结束价格': [f"${all_prices[col].iloc[-1]:.2f}" for col in all_prices.columns],
    '总回报': [f"{((all_prices[col].iloc[-1] / all_prices[col].iloc[0]) - 1) * 100:.1f}%"
              for col in all_prices.columns]
})

print(summary.to_string(index=False))

# 保存摘要
summary_file = os.path.join(OUTPUT_DIR, 'download_summary.csv')
summary.to_csv(summary_file, index=False)
print(f"\n✓ 摘要已保存: {summary_file}")

# 下载状态
print("\n" + "="*80)
print("下载状态")
print("="*80)
for asset, status in download_status.items():
    print(f"  {asset.upper():15s}: {status}")

print("\n" + "="*80)
print("数据下载完成！")
print("="*80)
