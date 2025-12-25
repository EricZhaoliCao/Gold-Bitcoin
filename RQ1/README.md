
# Bitcoin vs Gold: 宏观驱动因素研究

## 研究问题

### RQ1: Bitcoin和Gold是否受到相同的宏观经济变量驱动？
- **方法**: OLS/AR(1)均值方程回归
- **目标**: 比较Bitcoin和Gold对宏观变量的敏感性

### RQ2: Bitcoin更像现金还是黄金？
- **方法**: AR-GARCH(1,1)-X模型
- **目标**:
  - 均值方程：测试类现金行为
  - 波动率方程：测试类黄金行为

## 数据说明

### 变量定义
- **btc_ret**: Bitcoin日对数收益率
- **gold_ret**: 黄金日对数收益率
- **spx_ret**: S&P 500日对数收益率（风险偏好代理）
- **dxy_ret**: 美元指数日对数收益率（货币强度代理）
- **d_fedfunds**: 联邦基金利率变化（货币政策代理，使用13周国债收益率）

### 数据格式
- **频率**: 日度
- **格式**: 宽格式，一行一个日期
- **数值**: 小数格式（0.01 = 1%）
- **日期**: YYYY-MM-DD

## 文件结构

### RQ1/
- `garch_data.csv` - Stata回归数据
- `rq1_analysis.do` - Stata命令文件
- `descriptive_stats.csv` - 描述性统计
- `correlation_matrix.csv` - 相关性矩阵

### RQ2/
- `garch_data.csv` - Stata回归数据
- `rq2_analysis.do` - Stata命令文件
- `descriptive_stats.csv` - 描述性统计
- `correlation_matrix.csv` - 相关性矩阵

## Stata使用说明

### RQ1分析
```stata
cd "RQ1"
do rq1_analysis.do
```

### RQ2分析
```stata
cd "RQ2"
do rq2_analysis.do
```

## 预期结果

### RQ1发现
- Bitcoin和Gold对宏观因素的反应不同
- Bitcoin对风险偏好和货币政策更敏感

### RQ2发现
- Bitcoin波动率动态类似Gold（高持续性）
- Bitcoin收益率敏感性类似现金/货币
- Bitcoin介于Gold和Cash之间

## 输出文件

### RQ1
- `rq1_results.csv` - 回归结果表格
- `rq1_returns_timeseries.png` - 收益率时间序列图

### RQ2
- `rq2_results.csv` - GARCH模型结果表格
- `rq2_volatility_timeseries.png` - 条件波动率时间序列图

## 数据来源
- Bitcoin: Yahoo Finance (BTC-USD)
- Gold: Yahoo Finance (GC=F, Gold Futures)
- S&P 500: Yahoo Finance (^GSPC)
- DXY: Yahoo Finance (DX-Y.NYB)
- Fed Funds: Yahoo Finance (^IRX, 13 Week Treasury Bill)

## 注意事项
1. 所有收益率已转换为对数收益率
2. 利率变化为一阶差分
3. 数据已前向填充缺失值
4. 异常值已检查但未删除（保留原始数据）
