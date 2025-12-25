# RQ3: Bitcoin vs Gold - Asymmetric Volatility Analysis

## 🎯 研究问题

**Does Bitcoin exhibit asymmetric volatility dynamics similar to Gold when responding to macroeconomic and financial shocks?**

## 📋 快速开始

### 在 Stata 中运行

#### 方法 1：标准版（需要先 cd 到 RQ3 目录）
```stata
cd "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3"
do rq3_analysis.do
```

#### 方法 2：增强版（推荐！更详细的诊断和可视化）
```stata
do "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3\rq3_analysis_robust.do"
```

### ⚠️ 运行前准备

确保已安装 `estout` 包：
```stata
ssc install estout, replace
```

---

## 📁 文件结构

```
RQ3/
├── garch_data.csv                    # 数据文件（与 RQ2 相同）
├── rq3_analysis.do                   # 标准分析脚本
├── rq3_analysis_robust.do            # 增强版脚本（推荐）
├── INTERPRETATION_GUIDE.md           # 详细解释指南
├── README.md                         # 本文件
└── QUICK_REFERENCE.md                # 快速参考卡片
```

### 运行后生成的文件

**表格**：
- `rq3_egarch_results.csv` - EGARCH 模型结果对比
- `rq3_model_comparison.csv` - GARCH vs EGARCH 对比
- `rq3_asymmetry_parameters.csv` - 非对称参数汇总

**图表**：
- `rq3_egarch_volatility.png` - EGARCH 条件波动率时间序列
- `rq3_bitcoin_garch_vs_egarch.png` - Bitcoin GARCH vs EGARCH
- `rq3_gold_garch_vs_egarch.png` - Gold GARCH vs EGARCH
- `rq3_model_difference.png` - 模型差异图
- `rq3_asymmetry_comparison.png` - 非对称参数柱状图

**日志**：
- `rq3_analysis.log` - 完整运行日志

---

## 🔬 模型规格

### EGARCH(1,1)-X Model

#### 均值方程
```
r_t = μ + φ*r_{t-1} + β₁*ΔFed_t + β₂*DXY_t + β₃*SPX_t + ε_t
```

#### 方差方程（关键！）
```
log(σ²_t) = ω + α|ε_{t-1}/σ_{t-1}| + γ(ε_{t-1}/σ_{t-1}) + β*log(σ²_{t-1})
```

### 关键参数

| 参数 | 含义 | 期望 |
|------|------|------|
| **ω** | 常数项 | - |
| **α** | ARCH 效应（震荡幅度） | α > 0 |
| **γ** | **非对称效应（杠杆效应）** | **γ < 0** |
| **β** | GARCH 持续性 | 0 < β < 1 |

---

## 🎓 研究假设

### H1: Gold exhibits asymmetric volatility
- **假设**：γ_Gold < 0 且显著
- **预期**：✅ 支持（Gold 是传统避险资产）

### H2: Bitcoin exhibits weaker/no asymmetry
- **假设**：|γ_Bitcoin| < |γ_Gold| 或不显著
- **预期**：✅ 支持（Bitcoin 不是传统货币资产）

### H3: Asymmetry differentiates asset nature
- **假设**：|γ_Bitcoin - γ_Gold| > 0.05
- **预期**：✅ 支持（两者本质不同）

---

## 📊 核心发现（示例）

### γ 参数解释

**如果结果是**：
- γ_Gold = -0.154*** (p < 0.01)
- γ_Bitcoin = -0.032 (p > 0.10)

**含义**：
1. **Gold**：显著的杠杆效应
   - 负面 1% 冲击比正面 1% 冲击对波动率影响大 15.4%
   - 典型的避险资产特征

2. **Bitcoin**：无显著非对称性
   - 正负冲击对波动率影响相似
   - 不像传统货币资产

3. **差异**：Δγ = 0.122
   - 两者资产性质明显不同
   - Bitcoin 不是 "数字黄金"

---

## 📈 结果可视化

### 图表 1：EGARCH 条件波动率
![EGARCH Volatility](rq3_egarch_volatility.png)

**关注点**：
- Bitcoin 波动率远高于 Gold
- 是否同步上升（共同避险？）

### 图表 2-3：GARCH vs EGARCH
![Model Comparison](rq3_bitcoin_garch_vs_egarch.png)

**关注点**：
- EGARCH 线是否在市场下跌期更高
- 如果是 → 存在杠杆效应

### 图表 4：模型差异
![Difference](rq3_model_difference.png)

**关注点**：
- 正值多出现在市场下跌期 → 杠杆效应证据

### 图表 5：非对称参数对比
![Asymmetry Bar](rq3_asymmetry_comparison.png)

**关注点**：
- 柱子是否显著为负
- 两者差异大小

---

## 📝 论文写作建议

### Table 标题
```
Table X: Asymmetric Volatility Dynamics - EGARCH(1,1)-X Results
```

### 结果报告顺序
1. 描述性统计
2. 基准 GARCH 模型
3. 主要 EGARCH 模型
4. 假设检验
5. 模型比较（AIC/BIC）
6. 稳健性检验

### 重点突出
- **γ 参数**用粗体标注
- 在表格下方注释中解释非对称性
- 用图表辅助说明

---

## 🔍 诊断检查

### 模型收敛
- [ ] GARCH 模型收敛
- [ ] EGARCH 模型收敛
- [ ] 无警告信息

### 参数合理性
- [ ] α > 0（ARCH 效应为正）
- [ ] 0 < β < 1（持续性在合理范围）
- [ ] ω 符号合理

### 统计检验
- [ ] γ 的 t 统计量
- [ ] 95% 置信区间
- [ ] 模型拟合优度（AIC/BIC）

---

## 💡 常见问题

### Q: EGARCH 模型不收敛怎么办？
**A**:
1. 添加 `difficult` 选项
2. 调整初始值
3. 检查数据是否有极端异常值

### Q: γ 不显著怎么办？
**A**:
1. 可能是真实情况（对称波动）
2. 尝试不同样本期
3. 尝试其他非对称模型（GJR-GARCH）

### Q: 如何解释 γ 的经济意义？
**A**:
```
γ = -0.15 → 负面 1σ 冲击增加波动率比正面 1σ 冲击多 15%
```

### Q: GARCH 和 EGARCH 结果差异很大正常吗？
**A**:
- 如果存在显著非对称性，差异是正常的
- 用 AIC/BIC 判断哪个模型更优

---

## 📚 扩展阅读

### 理论基础
- **INTERPRETATION_GUIDE.md** - 详细的参数解释和场景分析
- **QUICK_REFERENCE.md** - 快速查阅卡片

### 相关研究
- RQ1: 均值方程宏观驱动因素
- RQ2: 对称波动率（GARCH）
- RQ3: 非对称波动率（EGARCH）← 你在这里

### 后续研究方向
1. **时变非对称性**：DCC-EGARCH 模型
2. **频率分析**：小波 GARCH
3. **跳跃检测**：GARCH-Jump 模型
4. **多元扩展**：VAR-EGARCH

---

## 🎯 核心要点总结

1. **EGARCH 捕捉非对称波动**
   - γ < 0 = 杠杆效应（负面冲击影响更大）
   - γ = 0 = 对称波动
   - γ > 0 = 反向杠杆效应

2. **预期发现**
   - Gold 有显著杠杆效应
   - Bitcoin 缺乏或较弱的杠杆效应
   - 两者差异区分资产性质

3. **论文贡献**
   - 首次对比 Bitcoin 和 Gold 的非对称波动
   - 为 "Bitcoin = 数字黄金" 提供新证据
   - 完善对 Bitcoin 资产性质的理解

---

## ✅ 运行检查清单

### 运行前
- [ ] 数据文件存在：`garch_data.csv`
- [ ] 已安装 estout：`ssc install estout, replace`
- [ ] Stata 版本 >= 14

### 运行中
- [ ] 无错误信息
- [ ] 模型收敛
- [ ] 参数估计合理

### 运行后
- [ ] 生成 3 个表格文件
- [ ] 生成 5 个图表文件
- [ ] 生成日志文件
- [ ] 检查 γ 参数显著性

---

## 📧 支持与反馈

### 数据问题
- 检查 `garch_data.csv` 格式
- 确认日期列为 "YYYY-MM-DD"
- 确认无缺失值

### 模型问题
- 查看日志文件
- 检查 INTERPRETATION_GUIDE.md
- 尝试 robust 版本脚本

### 结果解释
- 参考 INTERPRETATION_GUIDE.md
- 查看假设检验部分
- 对照不同场景分析

---

## 🎉 完成后

恭喜你完成了 RQ3 分析！

你现在拥有：
- ✅ 完整的 EGARCH 估计结果
- ✅ Bitcoin vs Gold 非对称性对比
- ✅ 论文级别的表格和图表
- ✅ 详细的统计检验

**下一步**：
1. 检查假设检验结果
2. 撰写结果部分
3. 准备稳健性检验
4. 整合 RQ1-RQ3 的发现

**Good luck with your research!** 🚀📊
