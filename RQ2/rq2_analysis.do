
********************************************************************************
* RQ2: Bitcoin vs Gold - AR-GARCH-X Model
* 研究问题：Bitcoin更像现金还是黄金？
********************************************************************************

clear all
set more off
capture log close
* 开始日志
log using "rq2_analysis.log", replace text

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

* ============================================================================
* RQ2: AR-GARCH(1,1)-X模型
* ============================================================================

*** Bitcoin AR-GARCH-X
arch btc_ret L.btc_ret d_fedfunds dxy_ret spx_ret, ///
    arch(1) garch(1) ///
    vce(robust)
estimates store BTC_garch

*** Gold AR-GARCH-X
arch gold_ret L.gold_ret d_fedfunds dxy_ret spx_ret, ///
    arch(1) garch(1) ///
    vce(robust)
estimates store GOLD_garch

*** 导出结果
esttab BTC_garch GOLD_garch using "rq2_results.csv", ///
    star(* 0.10 ** 0.05 *** 0.01) ///
    se(%9.4f) b(%9.4f) ///
    replace

*** 预测条件波动率
estimates restore BTC_garch
predict h_btc if e(sample), variance
estimates restore GOLD_garch
predict h_gold if e(sample), variance

*** 条件波动率时间序列图
gen vol_btc = sqrt(h_btc)
gen vol_gold = sqrt(h_gold)

twoway (line vol_btc date_stata, lcolor(blue)) ///
       (line vol_gold date_stata, lcolor(gold)), ///
       legend(label(1 "Bitcoin") label(2 "Gold")) ///
       title("Bitcoin vs Gold Conditional Volatility") ///
       ytitle("Conditional Volatility") xtitle("Date")

log close
