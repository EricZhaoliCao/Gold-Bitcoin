"""
9资产组合完整分析
Nine-Asset Portfolio Complete Analysis

包含:
1. 相关性矩阵
2. 累计收益率图表
3. 年度收益率表格
4. 9资产有效前沿蒙特卡洛模拟
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.optimize import minimize
from matplotlib.ticker import PercentFormatter
import os
import sys

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置
DATA_DIR = "data/nine_asset"
OUTPUT_DIR = "outputs/nine_asset"
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(f"{OUTPUT_DIR}/figures", exist_ok=True)
os.makedirs(f"{OUTPUT_DIR}/tables", exist_ok=True)

# 参数
RISK_FREE_RATE = 0.04
MONTE_CARLO_SIMS = 50000
TRADING_DAYS_PER_YEAR = 252

print("="*80)
print("9资产组合完整分析")
print("="*80)

# ============================================================================
# 1. 加载数据
# ============================================================================
print("\n" + "="*80)
print("1. 加载数据")
print("="*80)

prices = pd.read_csv(f"{DATA_DIR}/prices.csv", index_col=0, parse_dates=True)
returns = pd.read_csv(f"{DATA_DIR}/returns.csv", index_col=0, parse_dates=True)

print(f"数据范围: {prices.index[0].date()} 至 {prices.index[-1].date()}")
print(f"数据点数: {len(prices)}")
print(f"资产数量: {len(prices.columns)}")
print(f"资产列表: {', '.join(prices.columns)}")

# ============================================================================
# 2. 相关性分析
# ============================================================================
print("\n" + "="*80)
print("2. 相关性分析")
print("="*80)

corr_matrix = returns.corr()
print("\n相关性矩阵:")
print(corr_matrix.round(3))

# 保存相关性矩阵
corr_file = f"{OUTPUT_DIR}/tables/correlation_matrix.csv"
corr_matrix.to_csv(corr_file)
print(f"\n✓ 相关性矩阵已保存: {corr_file}")

# 绘制相关性热图
plt.figure(figsize=(12, 10))
sns.heatmap(corr_matrix, annot=True, cmap='RdYlGn', center=0,
            fmt='.2f', square=True, linewidths=1, cbar_kws={"shrink": 0.8})
plt.title('Asset Correlation Matrix', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()

corr_fig = f"{OUTPUT_DIR}/figures/correlation_heatmap.png"
plt.savefig(corr_fig, dpi=300, bbox_inches='tight')
print(f"✓ 相关性热图已保存: {corr_fig}")
plt.close()

# ============================================================================
# 3. 累计收益率分析
# ============================================================================
print("\n" + "="*80)
print("3. 累计收益率分析")
print("="*80)

# 计算累计收益率
cumulative_returns = (1 + returns).cumprod()

# 绘制累计收益率
plt.figure(figsize=(14, 8))
for col in cumulative_returns.columns:
    plt.plot(cumulative_returns.index, cumulative_returns[col],
             label=col.upper(), linewidth=2)

plt.yscale('log')  # 设置y轴为对数刻度
plt.title('Cumulative Returns (2015-2025) - Log Scale', fontsize=16, fontweight='bold')
plt.xlabel('Date', fontsize=12, fontweight='bold')
plt.ylabel('Cumulative Return (Base=1) - Log Scale', fontsize=12, fontweight='bold')
plt.legend(loc='best', fontsize=10, framealpha=0.9)
plt.grid(True, alpha=0.3, which='both')  # 同时显示主网格和次网格
plt.tight_layout()

cum_ret_fig = f"{OUTPUT_DIR}/figures/cumulative_returns.png"
plt.savefig(cum_ret_fig, dpi=300, bbox_inches='tight')
print(f"✓ 累计收益率图已保存: {cum_ret_fig}")
plt.close()

# 保存累计收益率数据
cum_ret_file = f"{OUTPUT_DIR}/tables/cumulative_returns.csv"
cumulative_returns.to_csv(cum_ret_file)
print(f"✓ 累计收益率数据已保存: {cum_ret_file}")

# ============================================================================
# 4. 年度收益率分析
# ============================================================================
print("\n" + "="*80)
print("4. 年度收益率分析")
print("="*80)

# 计算年度收益率
yearly_returns = pd.DataFrame()

for year in range(prices.index[0].year, prices.index[-1].year + 1):
    year_data = prices[prices.index.year == year]
    if len(year_data) > 0:
        if year == prices.index[0].year and len(year_data) < 50:
            # 跳过数据不足的第一年
            continue
        year_return = (year_data.iloc[-1] / year_data.iloc[0] - 1) * 100
        yearly_returns = pd.concat([yearly_returns,
                                   pd.DataFrame([year_return],
                                              index=[str(year)])])

yearly_returns = yearly_returns.T
yearly_returns.index.name = 'Asset'

print("\n年度收益率 (%):")
print(yearly_returns.round(2))

# 保存年度收益率
yearly_file = f"{OUTPUT_DIR}/tables/yearly_returns.csv"
yearly_returns.to_csv(yearly_file)
print(f"\n✓ 年度收益率已保存: {yearly_file}")

# 绘制年度收益率热图
plt.figure(figsize=(14, 8))
sns.heatmap(yearly_returns, annot=True, fmt='.1f', cmap='RdYlGn',
            center=0, linewidths=0.5, cbar_kws={"shrink": 0.8})
plt.title('Yearly Returns (%)', fontsize=16, fontweight='bold', pad=20)
plt.xlabel('Year', fontsize=12, fontweight='bold')
plt.ylabel('Asset', fontsize=12, fontweight='bold')
plt.tight_layout()

yearly_fig = f"{OUTPUT_DIR}/figures/yearly_returns_heatmap.png"
plt.savefig(yearly_fig, dpi=300, bbox_inches='tight')
print(f"✓ 年度收益率热图已保存: {yearly_fig}")
plt.close()

# ============================================================================
# 5. 9资产蒙特卡洛模拟与有效前沿
# ============================================================================
print("\n" + "="*80)
print("5. 9资产蒙特卡洛模拟与有效前沿")
print("="*80)

# 计算年化统计量
annual_returns = returns.mean() * TRADING_DAYS_PER_YEAR
cov_matrix = returns.cov() * TRADING_DAYS_PER_YEAR

print(f"\n年化期望收益率:")
for asset, ret in annual_returns.items():
    print(f"  {asset.upper():15s}: {ret:7.2%}")

# 蒙特卡洛模拟
print(f"\n开始蒙特卡洛模拟 ({MONTE_CARLO_SIMS:,} 次)...")

np.random.seed(42)
n_assets = len(prices.columns)

# 存储结果
mc_results = {
    'returns': [],
    'volatility': [],
    'sharpe': []
}

# 添加权重列
for asset in prices.columns:
    mc_results[f'weight_{asset}'] = []

# 运行模拟
for i in range(MONTE_CARLO_SIMS):
    # 生成随机权重
    weights = np.random.dirichlet(np.ones(n_assets))

    # 计算组合指标
    port_return = np.sum(annual_returns * weights)
    port_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    port_sharpe = (port_return - RISK_FREE_RATE) / port_vol

    # 存储结果
    mc_results['returns'].append(port_return)
    mc_results['volatility'].append(port_vol)
    mc_results['sharpe'].append(port_sharpe)

    for j, asset in enumerate(prices.columns):
        mc_results[f'weight_{asset}'].append(weights[j])

mc_df = pd.DataFrame(mc_results)

# 找到最优组合
max_sharpe_idx = mc_df['sharpe'].idxmax()
max_sharpe_portfolio = mc_df.iloc[max_sharpe_idx]

print(f"\n✓ 模拟完成!")
print(f"\n最大夏普比率组合:")
print(f"  年化收益率: {max_sharpe_portfolio['returns']:.2%}")
print(f"  年化波动率: {max_sharpe_portfolio['volatility']:.2%}")
print(f"  夏普比率: {max_sharpe_portfolio['sharpe']:.4f}")
print(f"\n  资产配置:")
for asset in prices.columns:
    weight = max_sharpe_portfolio[f'weight_{asset}']
    print(f"    {asset.upper():15s}: {weight:6.2%}")

# 保存蒙特卡洛结果
mc_file = f"{OUTPUT_DIR}/tables/monte_carlo_results.csv"
mc_df.to_csv(mc_file, index=False)
print(f"\n✓ 蒙特卡洛结果已保存: {mc_file}")

# 生成有效前沿
print(f"\n生成有效前沿...")

frontier_returns = []
frontier_vols = []
frontier_sharpes = []

target_returns = np.linspace(annual_returns.min(), annual_returns.max(), 100)

for target_ret in target_returns:
    def portfolio_volatility(weights):
        return np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))

    constraints = [
        {'type': 'eq', 'fun': lambda x: np.sum(x) - 1},
        {'type': 'eq', 'fun': lambda x: np.sum(annual_returns * x) - target_ret}
    ]

    bounds = tuple((0, 1) for _ in range(n_assets))
    init_guess = np.array([1/n_assets] * n_assets)

    result = minimize(portfolio_volatility, init_guess, method='SLSQP',
                     bounds=bounds, constraints=constraints, options={'maxiter': 1000})

    if result.success:
        weights = result.x
        port_return = np.sum(annual_returns * weights)
        port_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        port_sharpe = (port_return - RISK_FREE_RATE) / port_vol

        frontier_returns.append(port_return)
        frontier_vols.append(port_vol)
        frontier_sharpes.append(port_sharpe)

print(f"✓ 有效前沿生成完成 ({len(frontier_returns)} 个点)")

# 保存有效前沿
frontier_df = pd.DataFrame({
    'return': frontier_returns,
    'volatility': frontier_vols,
    'sharpe': frontier_sharpes
})

frontier_file = f"{OUTPUT_DIR}/tables/efficient_frontier.csv"
frontier_df.to_csv(frontier_file, index=False)
print(f"✓ 有效前沿已保存: {frontier_file}")

# ============================================================================
# 6. 绘制有效前沿图
# ============================================================================
print("\n" + "="*80)
print("6. 绘制有效前沿")
print("="*80)

plt.figure(figsize=(14, 10))

# 蒙特卡洛散点
plt.scatter(mc_df['volatility'], mc_df['returns'],
           c=mc_df['sharpe'], cmap='viridis',
           alpha=0.1, s=5, edgecolors='none')

# 有效前沿线
plt.plot(frontier_vols, frontier_returns,
        color='red', linewidth=3, label='Efficient Frontier', zorder=3)

# 最大夏普比率点
plt.scatter(max_sharpe_portfolio['volatility'],
           max_sharpe_portfolio['returns'],
           marker='*', s=800, c='gold',
           edgecolors='darkorange', linewidth=3,
           label=f'Max Sharpe (SR={max_sharpe_portfolio["sharpe"]:.2f})',
           zorder=6)

# 个别资产点
for asset in prices.columns:
    ret = annual_returns[asset]
    vol = np.sqrt(cov_matrix.loc[asset, asset])
    plt.scatter(vol, ret, marker='o', s=200,
               edgecolors='black', linewidth=2, zorder=5)
    plt.annotate(asset.upper(), xy=(vol, ret), xytext=(8, 8),
                textcoords='offset points', fontsize=9, fontweight='bold')

# 无风险利率点
plt.scatter(0, RISK_FREE_RATE, marker='o', s=150,
           c='limegreen', edgecolors='darkgreen', linewidth=2,
           label=f'Risk-Free Rate ({RISK_FREE_RATE:.1%})', zorder=5)

# 资本配置线
sharpe_max = max_sharpe_portfolio['sharpe']
vol_range = np.linspace(0, 0.6, 100)
cal_returns = RISK_FREE_RATE + sharpe_max * vol_range
plt.plot(vol_range, cal_returns, 'g--', linewidth=2,
        label='Capital Allocation Line', zorder=2)

plt.xlabel('Volatility (Annualized)', fontsize=13, fontweight='bold')
plt.ylabel('Return (Annualized)', fontsize=13, fontweight='bold')
plt.title('9-Asset Portfolio: Efficient Frontier & Monte Carlo Simulation',
         fontsize=16, fontweight='bold', pad=20)

plt.gca().xaxis.set_major_formatter(PercentFormatter(1.0))
plt.gca().yaxis.set_major_formatter(PercentFormatter(1.0))

plt.grid(True, alpha=0.3)
plt.legend(loc='upper left', fontsize=10, framealpha=0.9)
plt.colorbar(label='Sharpe Ratio', shrink=0.8)

plt.tight_layout()

ef_fig = f"{OUTPUT_DIR}/figures/efficient_frontier.png"
plt.savefig(ef_fig, dpi=300, bbox_inches='tight')
print(f"✓ 有效前沿图已保存: {ef_fig}")
plt.close()

# ============================================================================
# 最终总结
# ============================================================================
print("\n" + "="*80)
print("分析完成！")
print("="*80)
print(f"\n生成文件:")
print(f"  📊 相关性矩阵: {corr_file}")
print(f"  📈 累计收益率: {cum_ret_fig}")
print(f"  📋 年度收益率: {yearly_file}")
print(f"  🎯 有效前沿: {ef_fig}")
print(f"  💾 蒙特卡洛结果: {mc_file}")

print("\n" + "="*80)
