********************************************************************************
* RQ3: Asymmetric Volatility Dynamics - Bitcoin vs Gold
* EGARCH(1,1)-X Model with Comprehensive Diagnostics
*
* Research Question: Does Bitcoin exhibit asymmetric volatility dynamics
*                     similar to Gold when responding to macro shocks?
*
* Model: EGARCH(1,1)-X
*   Mean:     r_t = μ + φ*r_{t-1} + β₁*ΔFed + β₂*DXY + β₃*SPX + ε_t
*   Variance: log(σ²_t) = ω + α|ε_{t-1}/σ_{t-1}| + γ(ε_{t-1}/σ_{t-1}) + β*log(σ²_{t-1})
*
* Key Parameter: γ (asymmetry)
*   γ < 0 → Negative shocks increase volatility more (leverage effect)
*   γ = 0 → Symmetric volatility
*   γ > 0 → Positive shocks increase volatility more
********************************************************************************

clear all
set more off
set linesize 120

* ============================================================================
* Setup
* ============================================================================
local dofile_path "C:\Users\Administrator\Desktop\MFIN7002G\Gold&Bitcoin\RQ3"
cd "`dofile_path'"

display "Current working directory: `c(pwd)'"

* Check for required packages
capture which esttab
if _rc != 0 {
    display as error "Error: esttab not found"
    display as text "Install with: ssc install estout, replace"
    exit 199
}

capture log close
log using "rq3_analysis.log", replace text

* ============================================================================
* Data Import and Preparation
* ============================================================================
display _newline(2) "=" * 80
display "LOADING DATA"
display "=" * 80

import delimited "`dofile_path'\garch_data.csv", clear

describe
display _newline "Sample size: " _N " observations"

* Generate time variable
gen date_stata = date(date, "YMD")
format date_stata %td

* Check date conversion
count if missing(date_stata)
if r(N) > 0 {
    display as error "Warning: " r(N) " observations with missing dates"
}

* Set time series
tsset date_stata
tsreport

* ============================================================================
* Preliminary Analysis
* ============================================================================
display _newline(2) "=" * 80
display "DESCRIPTIVE STATISTICS"
display "=" * 80

summarize btc_ret gold_ret spx_ret dxy_ret d_fedfunds, detail

* Return characteristics
display _newline "Return Characteristics:"
quietly summarize btc_ret
display "  Bitcoin - Mean: " %8.4f r(mean) "  Std: " %8.4f r(sd) "  Skew: " %8.4f r(skewness) "  Kurt: " %8.4f r(kurtosis)
quietly summarize gold_ret
display "  Gold    - Mean: " %8.4f r(mean) "  Std: " %8.4f r(sd) "  Skew: " %8.4f r(skewness) "  Kurt: " %8.4f r(kurtosis)

* Sign asymmetry check (preliminary)
display _newline "Preliminary Asymmetry Check:"
gen btc_pos = (btc_ret > 0)
gen btc_neg = (btc_ret < 0)
gen gold_pos = (gold_ret > 0)
gen gold_neg = (gold_ret < 0)

bysort btc_pos: summarize btc_ret
display "Bitcoin: Positive days = " %5.0f r(N) "  Mean return = " %7.4f r(mean)

bysort btc_neg: summarize btc_ret
display "Bitcoin: Negative days = " %5.0f r(N) "  Mean return = " %7.4f r(mean)

* ============================================================================
* Baseline: Symmetric GARCH(1,1) for Comparison
* ============================================================================
display _newline(2) "=" * 80
display "BASELINE: SYMMETRIC GARCH(1,1)-X MODELS"
display "=" * 80

*** Bitcoin GARCH
display _newline "Estimating Bitcoin GARCH(1,1)-X..."
arch btc_ret L.btc_ret d_fedfunds dxy_ret spx_ret, ///
    arch(1) garch(1) ///
    vce(robust) ///
    difficult
estimates store BTC_garch

*** Gold GARCH
display _newline "Estimating Gold GARCH(1,1)-X..."
arch gold_ret L.gold_ret d_fedfunds dxy_ret spx_ret, ///
    arch(1) garch(1) ///
    vce(robust) ///
    difficult
estimates store GOLD_garch

* ============================================================================
* Main Analysis: EGARCH(1,1)-X Models
* ============================================================================
display _newline(2) "=" * 80
display "MAIN ANALYSIS: EGARCH(1,1)-X MODELS"
display "=" * 80

*** Bitcoin EGARCH
display _newline "Estimating Bitcoin EGARCH(1,1)-X..."
display "This may take several minutes..."

arch btc_ret L.btc_ret d_fedfunds dxy_ret spx_ret, ///
    arch(1) garch(1) earch(1) egarch(1) ///
    vce(robust) ///
    difficult
estimates store BTC_egarch

display _newline "Bitcoin EGARCH Results:"
estimates replay BTC_egarch

* Extract and display asymmetry parameter
matrix btc_coef = e(b)
matrix btc_se = e(V)
local btc_gamma = btc_coef[1, "earch:_cons"]
local btc_gamma_se = sqrt(btc_se["earch:_cons", "earch:_cons"])
local btc_gamma_t = `btc_gamma' / `btc_gamma_se'
local btc_gamma_p = 2 * ttail(e(df_r), abs(`btc_gamma_t'))

display _newline "Bitcoin Asymmetry Parameter (γ):"
display "  Coefficient: " %9.4f `btc_gamma'
display "  Std. Error:  " %9.4f `btc_gamma_se'
display "  t-statistic: " %9.4f `btc_gamma_t'
display "  p-value:     " %9.4f `btc_gamma_p'

if `btc_gamma' < 0 & `btc_gamma_p' < 0.05 {
    display "  → Significant NEGATIVE asymmetry (leverage effect)"
}
else if `btc_gamma' > 0 & `btc_gamma_p' < 0.05 {
    display "  → Significant POSITIVE asymmetry"
}
else {
    display "  → No significant asymmetry"
}

*** Gold EGARCH
display _newline(2) "Estimating Gold EGARCH(1,1)-X..."
display "This may take several minutes..."

arch gold_ret L.gold_ret d_fedfunds dxy_ret spx_ret, ///
    arch(1) garch(1) earch(1) egarch(1) ///
    vce(robust) ///
    difficult
estimates store GOLD_egarch

display _newline "Gold EGARCH Results:"
estimates replay GOLD_egarch

* Extract and display asymmetry parameter
matrix gold_coef = e(b)
matrix gold_se = e(V)
local gold_gamma = gold_coef[1, "earch:_cons"]
local gold_gamma_se = sqrt(gold_se["earch:_cons", "earch:_cons"])
local gold_gamma_t = `gold_gamma' / `gold_gamma_se'
local gold_gamma_p = 2 * ttail(e(df_r), abs(`gold_gamma_t'))

display _newline "Gold Asymmetry Parameter (γ):"
display "  Coefficient: " %9.4f `gold_gamma'
display "  Std. Error:  " %9.4f `gold_gamma_se'
display "  t-statistic: " %9.4f `gold_gamma_t'
display "  p-value:     " %9.4f `gold_gamma_p'

if `gold_gamma' < 0 & `gold_gamma_p' < 0.05 {
    display "  → Significant NEGATIVE asymmetry (leverage effect)"
}
else if `gold_gamma' > 0 & `gold_gamma_p' < 0.05 {
    display "  → Significant POSITIVE asymmetry"
}
else {
    display "  → No significant asymmetry"
}

* ============================================================================
* Hypothesis Testing
* ============================================================================
display _newline(2) "=" * 80
display "HYPOTHESIS TESTING SUMMARY"
display "=" * 80

display _newline "H1: Gold exhibits significant asymmetric volatility (γ < 0)"
if `gold_gamma' < 0 & `gold_gamma_p' < 0.05 {
    display "  Result: SUPPORTED"
}
else {
    display "  Result: NOT SUPPORTED"
}

display _newline "H2: Bitcoin exhibits weaker/no asymmetric volatility"
if abs(`btc_gamma') < abs(`gold_gamma') | `btc_gamma_p' > 0.05 {
    display "  Result: SUPPORTED"
}
else {
    display "  Result: NOT SUPPORTED"
}

display _newline "H3: Asymmetry differentiates Bitcoin from traditional monetary assets"
local gamma_diff = abs(`btc_gamma' - `gold_gamma')
display "  |γ_Bitcoin - γ_Gold| = " %9.4f `gamma_diff'
if `gamma_diff' > 0.1 {
    display "  Result: SUBSTANTIAL DIFFERENCE - SUPPORTED"
}
else if `gamma_diff' > 0.05 {
    display "  Result: MODERATE DIFFERENCE - PARTIALLY SUPPORTED"
}
else {
    display "  Result: MINIMAL DIFFERENCE - NOT SUPPORTED"
}

* ============================================================================
* Model Comparison: GARCH vs EGARCH
* ============================================================================
display _newline(2) "=" * 80
display "MODEL COMPARISON: GARCH vs EGARCH"
display "=" * 80

* Bitcoin comparison
display _newline "Bitcoin: GARCH vs EGARCH"
estimates restore BTC_garch
estat ic
estimates store BTC_garch_ic

estimates restore BTC_egarch
estat ic
estimates store BTC_egarch_ic

* Gold comparison
display _newline "Gold: GARCH vs EGARCH"
estimates restore GOLD_garch
estat ic

estimates restore GOLD_egarch
estat ic

* ============================================================================
* Export Results
* ============================================================================
display _newline(2) "=" * 80
display "EXPORTING RESULTS"
display "=" * 80

*** Table 1: Side-by-side EGARCH comparison
esttab BTC_egarch GOLD_egarch using "rq3_egarch_results.csv", ///
    star(* 0.10 ** 0.05 *** 0.01) ///
    se(%9.4f) b(%9.4f) ///
    title("RQ3: Bitcoin vs Gold - EGARCH(1,1)-X Models") ///
    mtitles("Bitcoin" "Gold") ///
    nonumbers ///
    replace

display "Table 1 saved: rq3_egarch_results.csv"

*** Table 2: GARCH vs EGARCH comparison
esttab BTC_garch BTC_egarch GOLD_garch GOLD_egarch using "rq3_model_comparison.csv", ///
    star(* 0.10 ** 0.05 *** 0.01) ///
    se(%9.4f) b(%9.4f) ///
    title("Model Comparison: GARCH vs EGARCH") ///
    mtitles("BTC_GARCH" "BTC_EGARCH" "Gold_GARCH" "Gold_EGARCH") ///
    nonumbers ///
    replace

display "Table 2 saved: rq3_model_comparison.csv"

*** Table 3: Key parameters summary
matrix params = (`btc_gamma', `btc_gamma_se', `btc_gamma_p' \ ///
                 `gold_gamma', `gold_gamma_se', `gold_gamma_p')
matrix rownames params = "Bitcoin" "Gold"
matrix colnames params = "γ" "Std.Err" "p-value"

matlist params, format(%9.4f) border(rows)

preserve
clear
svmat params, names(col)
gen asset = ""
replace asset = "Bitcoin" in 1
replace asset = "Gold" in 2
order asset
export delimited using "rq3_asymmetry_parameters.csv", replace
display "Table 3 saved: rq3_asymmetry_parameters.csv"
restore

* ============================================================================
* Conditional Volatility Predictions
* ============================================================================
display _newline(2) "=" * 80
display "CONDITIONAL VOLATILITY PREDICTION"
display "=" * 80

* Bitcoin EGARCH volatility
estimates restore BTC_egarch
predict h_btc_egarch if e(sample), variance
gen vol_btc_egarch = sqrt(h_btc_egarch) * 100  // Convert to %

* Gold EGARCH volatility
estimates restore GOLD_egarch
predict h_gold_egarch if e(sample), variance
gen vol_gold_egarch = sqrt(h_gold_egarch) * 100  // Convert to %

* Bitcoin GARCH volatility (for comparison)
estimates restore BTC_garch
predict h_btc_garch if e(sample), variance
gen vol_btc_garch = sqrt(h_btc_garch) * 100

* Gold GARCH volatility (for comparison)
estimates restore GOLD_garch
predict h_gold_garch if e(sample), variance
gen vol_gold_garch = sqrt(h_gold_garch) * 100

* Summary statistics
display _newline "Conditional Volatility Statistics (%):"
summarize vol_btc_egarch vol_gold_egarch vol_btc_garch vol_gold_garch

* ============================================================================
* Visualization
* ============================================================================
display _newline(2) "=" * 80
display "GENERATING PUBLICATION-QUALITY GRAPHS"
display "=" * 80

*** Graph 1: EGARCH Conditional Volatility Comparison
twoway (line vol_btc_egarch date_stata, lcolor(blue) lwidth(medium)) ///
       (line vol_gold_egarch date_stata, lcolor(gold) lwidth(medium)), ///
       legend(label(1 "Bitcoin") label(2 "Gold") ///
              position(6) rows(1) size(medium)) ///
       title("EGARCH Conditional Volatility: Bitcoin vs Gold", size(medium)) ///
       subtitle("Asymmetric Volatility Dynamics", size(small)) ///
       ytitle("Conditional Volatility (%)", size(medium)) ///
       xtitle("Date", size(medium)) ///
       ylabel(, angle(horizontal) format(%9.1f)) ///
       scheme(s2color) ///
       note("Model: EGARCH(1,1)-X with macro controls")
graph export "rq3_egarch_volatility.png", replace width(2400)
display "Graph 1 saved: rq3_egarch_volatility.png"

*** Graph 2: GARCH vs EGARCH Comparison (Bitcoin)
twoway (line vol_btc_garch date_stata, lcolor(blue%50) lpattern(dash) lwidth(medium)) ///
       (line vol_btc_egarch date_stata, lcolor(blue) lwidth(thick)), ///
       legend(label(1 "GARCH") label(2 "EGARCH") ///
              position(6) rows(1) size(medium)) ///
       title("Bitcoin: GARCH vs EGARCH Volatility", size(medium)) ///
       ytitle("Conditional Volatility (%)", size(medium)) ///
       xtitle("Date", size(medium)) ///
       ylabel(, angle(horizontal) format(%9.1f)) ///
       scheme(s2color)
graph export "rq3_bitcoin_garch_vs_egarch.png", replace width(2400)
display "Graph 2 saved: rq3_bitcoin_garch_vs_egarch.png"

*** Graph 3: GARCH vs EGARCH Comparison (Gold)
twoway (line vol_gold_garch date_stata, lcolor(gold%50) lpattern(dash) lwidth(medium)) ///
       (line vol_gold_egarch date_stata, lcolor(gold) lwidth(thick)), ///
       legend(label(1 "GARCH") label(2 "EGARCH") ///
              position(6) rows(1) size(medium)) ///
       title("Gold: GARCH vs EGARCH Volatility", size(medium)) ///
       ytitle("Conditional Volatility (%)", size(medium)) ///
       xtitle("Date", size(medium)) ///
       ylabel(, angle(horizontal) format(%9.1f)) ///
       scheme(s2color)
graph export "rq3_gold_garch_vs_egarch.png", replace width(2400)
display "Graph 3 saved: rq3_gold_garch_vs_egarch.png"

*** Graph 4: Volatility Difference (EGARCH - GARCH)
gen vol_btc_diff = vol_btc_egarch - vol_btc_garch
gen vol_gold_diff = vol_gold_egarch - vol_gold_garch

twoway (line vol_btc_diff date_stata, lcolor(blue) lwidth(medium)) ///
       (line vol_gold_diff date_stata, lcolor(gold) lwidth(medium)), ///
       yline(0, lcolor(red) lpattern(dash)) ///
       legend(label(1 "Bitcoin") label(2 "Gold") ///
              position(6) rows(1) size(medium)) ///
       title("Model Difference: EGARCH - GARCH Volatility", size(medium)) ///
       subtitle("Positive = EGARCH predicts higher volatility", size(small)) ///
       ytitle("Volatility Difference (%)", size(medium)) ///
       xtitle("Date", size(medium)) ///
       ylabel(, angle(horizontal) format(%9.2f)) ///
       scheme(s2color)
graph export "rq3_model_difference.png", replace width(2400)
display "Graph 4 saved: rq3_model_difference.png"

*** Graph 5: Asymmetry Parameter Comparison (Bar Chart)
preserve
clear
input str10 asset gamma se
"Bitcoin" `btc_gamma' `btc_gamma_se'
"Gold" `gold_gamma' `gold_gamma_se'
end

gen ci_lower = gamma - 1.96*se
gen ci_upper = gamma + 1.96*se

graph hbar gamma, over(asset) ///
    ytitle("Asymmetry Parameter (γ)", size(medium)) ///
    title("EGARCH Asymmetry Comparison", size(medium)) ///
    subtitle("Bitcoin vs Gold", size(small)) ///
    ylabel(, angle(horizontal) format(%9.3f)) ///
    yline(0, lcolor(red) lpattern(dash)) ///
    scheme(s2color) ///
    note("Negative γ = Leverage effect (bad news increases volatility more)")
graph export "rq3_asymmetry_comparison.png", replace width(2400)
display "Graph 5 saved: rq3_asymmetry_comparison.png"
restore

* ============================================================================
* Summary Report
* ============================================================================
display _newline(2) "=" * 80
display "ANALYSIS COMPLETE - SUMMARY"
display "=" * 80

display _newline "Key Findings:"
display "  1. Bitcoin Asymmetry (γ): " %9.4f `btc_gamma' " (p=" %6.4f `btc_gamma_p' ")"
display "  2. Gold Asymmetry (γ):    " %9.4f `gold_gamma' " (p=" %6.4f `gold_gamma_p' ")"
display "  3. Difference:            " %9.4f (`btc_gamma' - `gold_gamma')

display _newline "Generated Files:"
display "  Tables:"
display "    • rq3_egarch_results.csv"
display "    • rq3_model_comparison.csv"
display "    • rq3_asymmetry_parameters.csv"
display _newline "  Graphs:"
display "    • rq3_egarch_volatility.png"
display "    • rq3_bitcoin_garch_vs_egarch.png"
display "    • rq3_gold_garch_vs_egarch.png"
display "    • rq3_model_difference.png"
display "    • rq3_asymmetry_comparison.png"
display _newline "  Log:"
display "    • rq3_analysis.log"

display _newline "All files saved in: `dofile_path'"

log close
