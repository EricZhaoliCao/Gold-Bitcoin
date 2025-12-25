# RQ3 Quick Reference Card 🚀

## ⚡ 30秒快速上手

```stata
# 运行这一行就够了！
do "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3\rq3_analysis_robust.do"
```

---

## 🎯 核心问题

**Bitcoin 对好消息和坏消息的反应是否像 Gold 一样不对称？**

---

## 🔑 关键参数：γ (Gamma)

| γ 值 | 含义 | 资产特征 |
|------|------|----------|
| **γ < 0** | 负面冲击影响 > 正面冲击 | **传统金融资产**（杠杆效应） |
| **γ = 0** | 正负冲击影响相同 | 对称波动 |
| **γ > 0** | 正面冲击影响 > 负面冲击 | 投机/泡沫特征 |

---

## 📊 预期结果

### Gold
```
γ_Gold ≈ -0.15*** (p < 0.01)
→ 显著杠杆效应
→ 典型避险资产
```

### Bitcoin
```
γ_Bitcoin ≈ -0.03 (p > 0.10)
→ 无显著非对称性
→ 不是传统货币资产
```

---

## 🎓 假设检验速查

| 假设 | 检验条件 | 预期 |
|------|----------|------|
| **H1** | γ_Gold < 0 且 p < 0.05 | ✅ 支持 |
| **H2** | \|γ_BTC\| < \|γ_Gold\| | ✅ 支持 |
| **H3** | \|Δγ\| > 0.05 | ✅ 支持 |

---

## 📈 输出文件速查

### 必看文件（3个）

1. **rq3_egarch_results.csv**
   - Bitcoin vs Gold 完整对比
   - 📍 重点看 `earch:_cons`（这就是 γ）

2. **rq3_asymmetry_parameters.csv**
   - γ 参数汇总表
   - 📍 直接看显著性

3. **rq3_asymmetry_comparison.png**
   - 柱状图对比
   - 📍 一眼看出差异

### 辅助文件（2个）

4. **rq3_egarch_volatility.png**
   - 条件波动率时间序列

5. **rq3_model_difference.png**
   - GARCH vs EGARCH 差异

---

## 🔍 结果解读速查

### 场景 1：标准情况（最可能）
```
γ_Gold = -0.15*** → Gold 有杠杆效应 ✅
γ_BTC = -0.03      → Bitcoin 无杠杆效应 ✅
结论：Bitcoin ≠ 数字黄金
```

### 场景 2：部分相似
```
γ_Gold = -0.18***
γ_BTC = -0.08**
结论：Bitcoin 介于传统资产和风险资产之间
```

### 场景 3：投机驱动
```
γ_Gold = -0.12***
γ_BTC = +0.05*
结论：Bitcoin 波动由投机驱动
```

---

## 📝 论文写作速查

### 一句话总结（选一个）

#### 如果 Bitcoin 无杠杆效应
> "Bitcoin exhibits no significant asymmetric volatility (γ = -0.032, p > 0.10), contrasting sharply with Gold's leverage effect (γ = -0.154, p < 0.01), suggesting fundamentally different volatility dynamics."

#### 如果 Bitcoin 有较弱杠杆效应
> "While both assets display negative asymmetry, Bitcoin's leverage effect (γ = -0.08) is substantially weaker than Gold's (γ = -0.18), indicating partial but incomplete similarity to traditional monetary assets."

#### 如果 Bitcoin 有反向效应
> "Bitcoin exhibits positive asymmetry (γ = +0.05), opposite to Gold's leverage effect (γ = -0.12), revealing volatility driven by speculative dynamics rather than risk-aversion."

---

## 🧮 数值转换速查

### γ → 百分比影响

```
γ = -0.10 → 负面 1σ 冲击比正面多增加 10% 波动
γ = -0.15 → 负面 1σ 冲击比正面多增加 15% 波动
γ = -0.20 → 负面 1σ 冲击比正面多增加 20% 波动
```

### 显著性判断

| p-value | 显著性 | 标记 |
|---------|--------|------|
| < 0.01 | 1% 水平显著 | *** |
| < 0.05 | 5% 水平显著 | ** |
| < 0.10 | 10% 水平显著 | * |
| > 0.10 | 不显著 | - |

---

## 🛠️ 故障排查速查

### 问题 1: 模型不收敛
```stata
# 解决方案：添加 difficult 选项
arch ..., arch(1) garch(1) earch(1) egarch(1) difficult
```

### 问题 2: estout 未安装
```stata
# 解决方案
ssc install estout, replace
```

### 问题 3: 数据文件找不到
```stata
# 检查路径
pwd  # 查看当前目录
cd "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3"
```

### 问题 4: γ 不显著
```
# 可能原因：
1. 真实情况就是对称波动 ✅
2. 样本期不够长
3. 数据频率不合适（尝试周度）
```

---

## 📊 表格呈现模板

### Stata 输出 → Word/LaTeX

```
原始输出：
_cons (earch) = -0.1543  (0.0298)  ***

转换为：
γ (Asymmetry) = -0.154*** (0.030)
```

### 表格注释模板
```
Notes:
1. Standard errors in parentheses
2. *, **, *** denote significance at 10%, 5%, and 1% levels
3. γ < 0 indicates leverage effect (negative shocks increase volatility more)
```

---

## 🎯 检查清单（打印出来用！）

### 运行前
- [ ] `garch_data.csv` 存在
- [ ] `estout` 已安装
- [ ] 工作目录正确

### 运行中
- [ ] 无错误信息
- [ ] GARCH 收敛
- [ ] EGARCH 收敛

### 结果检查
- [ ] γ_Gold 显著为负？
- [ ] γ_Bitcoin 不显著？
- [ ] |Δγ| > 0.05？

### 输出检查
- [ ] 3 个表格生成
- [ ] 5 个图表生成
- [ ] 日志文件完整

### 论文撰写
- [ ] 表格格式规范
- [ ] 图表清晰
- [ ] 假设检验完整
- [ ] 经济解释充分

---

## 💾 备忘录

### 数据规格
```
样本量：3,650 日度观测值
时间跨度：2015-12-28 至 2025-12-24
变量：btc_ret, gold_ret, spx_ret, dxy_ret, d_fedfunds
```

### 模型规格
```
均值：AR(1) + 3 个宏观控制变量
方差：EGARCH(1,1)
标准误：Robust
```

### 关键Stata命令
```stata
# GARCH
arch depvar indeps, arch(1) garch(1) vce(robust)

# EGARCH
arch depvar indeps, arch(1) garch(1) earch(1) egarch(1) vce(robust)
```

---

## 📞 需要帮助？

### 查看详细指南
- **INTERPRETATION_GUIDE.md** - 完整解释（60+ 页）
- **README.md** - 使用说明
- **本文件** - 快速参考

### 常见场景速查
1. **不知道怎么解释 γ** → 看 INTERPRETATION_GUIDE.md § "γ 参数详解"
2. **不知道如何写论文** → 看 INTERPRETATION_GUIDE.md § "论文写作建议"
3. **模型不收敛** → 看 README.md § "故障排查"
4. **结果不符合预期** → 看 INTERPRETATION_GUIDE.md § "结果解读场景"

---

## ⭐ Pro Tips

1. **重点看 γ 参数**
   - 这是 RQ3 的灵魂
   - 所有分析围绕它展开

2. **对比 RQ2 结果**
   - GARCH vs EGARCH
   - 突出非对称性的贡献

3. **用图说话**
   - 一张图 > 千言万语
   - 特别是 asymmetry bar chart

4. **经济解释优先**
   - 不要只报统计量
   - 说清楚"这意味着什么"

5. **稳健性检验**
   - 至少做 1-2 个
   - 增强可信度

---

## 🎉 完工标志

当你看到：
- ✅ γ_Gold < 0 且显著
- ✅ γ_Bitcoin 不显著或更弱
- ✅ 5 张图表全部生成
- ✅ 日志显示 "ANALYSIS COMPLETE"

**恭喜！RQ3 分析完成！** 🎊

---

## 📱 紧急救援

```stata
# 万一一切都乱了，重新开始：
clear all
cd "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3"
do rq3_analysis_robust.do
```

---

**最后提醒**：EGARCH 估计可能需要几分钟，请耐心等待！☕

**祝你分析顺利！Good luck!** 🚀
