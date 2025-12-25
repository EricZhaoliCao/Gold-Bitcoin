********************************************************************************
* RQ3: Asymmetric Volatility Dynamics - Bitcoin vs Gold (EGARCH)
* Research Question: Does Bitcoin exhibit asymmetric volatility similar to Gold?
********************************************************************************

clear all
set more off
capture log close

* 开始日志
log using "rq3_analysis.log", replace text

* ============================================================================
* 导入数据
* ============================================================================
import delimited "garch_data.csv", clear

* 生成日期变量
gen date_stata = date(date, "YMD")
format date_stata %td
tsset date_stata

* ============================================================================
* 描述性统计
* ============================================================================
summarize btc_ret gold_ret spx_ret dxy_ret d_fedfunds

* ============================================================================
* RQ3: EGARCH(1,1)-X 模型
* ============================================================================

*** Bitcoin EGARCH-X
arch btc_ret L.btc_ret d_fedfunds dxy_ret spx_ret, ///
    earch(1) egarch(1) ///
    vce(robust)
estimates store BTC_egarch

*** Gold EGARCH-X
arch gold_ret L.gold_ret d_fedfunds dxy_ret spx_ret, ///
    earch(1) egarch(1) ///
    vce(robust)
estimates store GOLD_egarch

*** 导出结果
esttab BTC_egarch GOLD_egarch using "rq3_results.csv", ///
    star(* 0.10 ** 0.05 *** 0.01) ///
    se(%9.4f) b(%9.4f) ///
    replace

*** 预测条件波动率
estimates restore BTC_egarch
predict h_btc_egarch if e(sample), variance
estimates restore GOLD_egarch
predict h_gold_egarch if e(sample), variance

*** 条件波动率时间序列图
gen vol_btc_egarch = sqrt(h_btc_egarch)
gen vol_gold_egarch = sqrt(h_gold_egarch)

twoway (line vol_btc_egarch date_stata, lcolor(blue)) ///
       (line vol_gold_egarch date_stata, lcolor(gold)), ///
       legend(label(1 "Bitcoin") label(2 "Gold")) ///
       title("EGARCH Conditional Volatility: Bitcoin vs Gold") ///
       ytitle("Conditional Volatility") xtitle("Date")
graph export "rq3_egarch_volatility.png", replace

log close
