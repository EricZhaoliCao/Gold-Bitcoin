
********************************************************************************
* RQ1: Bitcoin vs Gold - Mean Equation Regression
* 研究问题：Bitcoin和Gold是否受到相同的宏观经济变量驱动？
********************************************************************************

clear all
set more off
capture log close
* 开始日志
log using "rq1_analysis.log", replace text

* 导入数据
import delimited "garch_data.csv", clear

* 生成日期变量
gen date_stata = date(date, "YMD")
format date_stata %td
tsset date_stata

* ============================================================================
* 描述性统计
* ============================================================================
summarize btc_ret gold_ret spx_ret dxy_ret d_fedfunds

* 相关性矩阵
correlate btc_ret gold_ret spx_ret dxy_ret d_fedfunds

* ============================================================================
* RQ1: 均值方程回归
* ============================================================================

*** Bitcoin均值方程
regress btc_ret L.btc_ret d_fedfunds spx_ret dxy_ret
estimates store BTC_mean

*** Gold均值方程
regress gold_ret L.gold_ret d_fedfunds spx_ret dxy_ret
estimates store GOLD_mean

*** 导出结果
esttab BTC_mean GOLD_mean using "rq1_results.csv", ///
    star(* 0.10 ** 0.05 *** 0.01) ///
    se(%9.4f) b(%9.4f) ///
    stats(N r2 r2_a, fmt(%9.0f %9.4f %9.4f)) ///
    replace

*** 残差检验
predict resid_btc if e(sample), residuals
predict resid_gold if e(sample), residuals

*** 时间序列图
twoway (line btc_ret date_stata, lcolor(blue)) ///
       (line gold_ret date_stata, lcolor(gold)), ///
       legend(label(1 "Bitcoin") label(2 "Gold")) ///
       title("Bitcoin vs Gold Returns") ///
       ytitle("Log Returns") xtitle("Date")
graph export "rq1_returns_timeseries.png", replace

log close
