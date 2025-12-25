# 🚀 RQ3 快速启动指南

## ⚡ 30 秒快速开始

### 步骤 1: 安装必要的包（首次使用）
```stata
ssc install estout, replace
```

### 步骤 2: 运行分析（复制粘贴到 Stata）
```stata
do "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3\rq3_analysis_robust.do"
```

### 步骤 3: 等待完成
- ⏱️ 预计运行时间：3-5 分钟
- ☕ EGARCH 估计较慢，请耐心等待

### 步骤 4: 查看结果
打开生成的文件：
- **rq3_asymmetry_parameters.csv** - 看这个最直观！
- **rq3_asymmetry_comparison.png** - 一张图搞懂一切
- **rq3_analysis.log** - 完整细节

---

## 🎯 你在找什么？

### 我想快速运行分析
→ 看上面的"30 秒快速开始"

### 我想理解 γ 参数是什么
→ 打开 [QUICK_REFERENCE.md](QUICK_REFERENCE.md) § "γ (Gamma)"

### 我想知道如何解释结果
→ 打开 [INTERPRETATION_GUIDE.md](INTERPRETATION_GUIDE.md) § "结果解读场景"

### 我想撰写论文
→ 打开 [INTERPRETATION_GUIDE.md](INTERPRETATION_GUIDE.md) § "论文写作建议"

### 我遇到了错误
→ 打开 [README.md](README.md) § "故障排查"

### 我想看完整说明
→ 打开 [RQ3_COMPLETE_SUMMARY.md](../RQ3_COMPLETE_SUMMARY.md)

---

## 📊 核心要点（3 分钟读完）

### 研究问题
**Bitcoin 对好消息和坏消息的反应是否像 Gold 一样不对称？**

### 关键参数：γ (Gamma)
```
γ < 0 → 杠杆效应（坏消息影响更大）← Gold 应该是这样
γ = 0 → 对称（好坏消息影响相同）← Bitcoin 可能是这样
γ > 0 → 反向杠杆（好消息影响更大）← 投机泡沫特征
```

### 预期发现
```
Gold:    γ ≈ -0.15*** → 显著杠杆效应 ✅
Bitcoin: γ ≈ -0.03    → 无显著非对称性 ✅
结论:    Bitcoin ≠ 数字黄金
```

### 论文贡献
- RQ1: 宏观驱动不同 ✅
- RQ2: 波动率大小不同 ✅
- RQ3: 非对称性不同 ✅ ← 最深层次的差异

---

## 🎓 假设检验速记

| 假设 | 检验内容 | 预期结果 |
|------|----------|----------|
| **H1** | γ_Gold < 0? | ✅ 支持 |
| **H2** | γ_BTC 更弱? | ✅ 支持 |
| **H3** | 两者差异大? | ✅ 支持 |

---

## 📈 将会生成的文件

### 表格（3 个）
1. **rq3_egarch_results.csv** - 完整 EGARCH 结果
2. **rq3_model_comparison.csv** - GARCH vs EGARCH
3. **rq3_asymmetry_parameters.csv** ⭐ - γ 参数汇总（最直观！）

### 图表（5 个）
1. **rq3_egarch_volatility.png** - 条件波动率时间序列
2. **rq3_bitcoin_garch_vs_egarch.png** - BTC 模型对比
3. **rq3_gold_garch_vs_egarch.png** - Gold 模型对比
4. **rq3_model_difference.png** - 模型差异图
5. **rq3_asymmetry_comparison.png** ⭐ - γ 参数柱状图（最直观！）

### 日志（1 个）
- **rq3_analysis.log** - 完整运行记录

---

## ⚠️ 常见问题 1 分钟解决

### Q: estout 未安装
```stata
ssc install estout, replace
```

### Q: 文件找不到
```stata
cd "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3"
dir  # 确认文件存在
```

### Q: EGARCH 不收敛
→ 已在脚本中添加 `difficult` 选项，应该会收敛

### Q: γ 不显著怎么办
→ 这可能是真实情况！意味着 Bitcoin 波动率是对称的

---

## ✅ 完成标志

看到这些信息说明成功了：

```
================================================================================
ANALYSIS COMPLETE - SUMMARY
================================================================================

Key Findings:
  1. Bitcoin Asymmetry (γ): -0.0XXX (p=0.XXXX)
  2. Gold Asymmetry (γ):    -0.1XXX (p=0.XXXX)
  3. Difference:            0.1XXX

Generated Files:
  Tables: ✓
  Graphs: ✓
  Log: ✓
```

---

## 🎯 下一步

1. ✅ 运行分析（复制上面的命令）
2. ✅ 查看 γ 参数（打开 rq3_asymmetry_parameters.csv）
3. ✅ 检查假设检验（看日志文件）
4. ✅ 开始写论文！

---

## 📚 完整文档树

```
RQ3/
├── START_HERE.md ⭐ ← 你在这里
├── QUICK_REFERENCE.md ⭐ ← 快速查阅
├── README.md ← 完整使用说明
├── INTERPRETATION_GUIDE.md ⭐ ← 60+ 页深度解析
├── rq3_analysis.do ← 标准版脚本
├── rq3_analysis_robust.do ⭐ ← 增强版脚本（推荐）
└── garch_data.csv ← 数据文件
```

**上层文件夹**：
- [RQ3_COMPLETE_SUMMARY.md](../RQ3_COMPLETE_SUMMARY.md) ← 完整总结

---

## 💡 Pro Tips

1. **第一次运行**
   - 用 robust 版本（功能更全）
   - 检查日志确认无错误

2. **查看结果**
   - 先看 rq3_asymmetry_comparison.png（最直观）
   - 再看 rq3_asymmetry_parameters.csv（具体数值）

3. **写论文**
   - 参考 INTERPRETATION_GUIDE.md 的模板
   - 重点突出 γ 参数

4. **出问题**
   - 先看日志文件最后几行
   - 再查 README.md 故障排查

---

## 🎉 准备好了吗？

**复制下面这行到 Stata，开始你的论文级别分析：**

```stata
do "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3\rq3_analysis_robust.do"
```

**祝你分析顺利！** 🚀📊

---

*需要帮助？打开 QUICK_REFERENCE.md 快速查阅！*
