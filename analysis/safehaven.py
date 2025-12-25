"""
Safe-Haven Property Analysis Module
Analyzes whether Bitcoin and Gold act as safe-haven assets

Safe-Haven Definitions:
- Hedge: Uncorrelated or negatively correlated in normal times
- Safe Haven: Negatively correlated during market stress/crashes
- Diversifier: Positively correlated but low correlation
"""
import pandas as pd
import numpy as np
from scipy import stats
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import utils


class SafeHavenAnalyzer:
    """Analyze safe-haven properties"""

    def __init__(self, prices, returns):
        self.prices = prices
        self.returns = returns
        self.results = {}

    def classify_safehaven_property(self):
        """
        Classify assets based on Baur & Lucey (2010) framework

        Definitions:
        - Hedge: avg correlation ≈ 0 or negative
        - Safe Haven: correlation negative during market stress (conditional on quantile)
        - Diversifier: positive but low correlation (< 0.5)
        """
        utils.print_section_header("SAFE-HAVEN PROPERTY CLASSIFICATION")

        if 'sp500' not in self.returns.columns:
            print("Warning: SP500 not found, cannot perform safe-haven analysis")
            return None

        market_ret = self.returns['sp500']
        classifications = {}

        # Test assets
        test_assets = ['bitcoin', 'gold']

        for asset in test_assets:
            if asset not in self.returns.columns:
                continue

            asset_ret = self.returns[asset]

            # Overall correlation (HEDGE test)
            overall_corr = asset_ret.corr(market_ret)

            # Conditional correlation during market stress (SAFE HAVEN test)
            # Market stress defined as bottom 5% and 1% returns
            stress_corrs = {}

            for q in config.MARKET_QUANTILES:
                threshold = market_ret.quantile(q)
                stress_mask = market_ret <= threshold

                if stress_mask.sum() >= 10:  # Need minimum observations
                    stress_corr = asset_ret[stress_mask].corr(market_ret[stress_mask])
                    stress_corrs[f'Q{int(q*100)}%'] = stress_corr
                else:
                    stress_corrs[f'Q{int(q*100)}%'] = np.nan

            # Classification logic
            is_hedge = overall_corr <= 0.1  # Near zero or negative
            is_safe_haven = any(c < 0 for c in stress_corrs.values() if not pd.isna(c))
            is_strong_safe_haven = stress_corrs.get('Q1%', 1) < -0.05  # Significantly negative in extreme stress
            is_diversifier = (overall_corr > 0.1) and (overall_corr < 0.5)

            # Determine category
            if is_strong_safe_haven:
                category = "Strong Safe Haven"
            elif is_safe_haven:
                category = "Weak Safe Haven"
            elif is_hedge:
                category = "Hedge"
            elif is_diversifier:
                category = "Diversifier"
            else:
                category = "None (High Correlation)"

            classifications[asset] = {
                'Overall Correlation': overall_corr,
                'Stress Corr (Q5%)': stress_corrs.get('Q5%', np.nan),
                'Stress Corr (Q1%)': stress_corrs.get('Q1%', np.nan),
                'Classification': category,
                'Is Hedge': is_hedge,
                'Is Safe Haven': is_safe_haven,
                'Is Diversifier': is_diversifier,
            }

            print(f"\n{asset.upper()}:")
            print(f"  Overall Correlation with SP500: {overall_corr:.4f}")
            print(f"  Correlation during 5% worst days: {stress_corrs.get('Q5%', np.nan):.4f}")
            print(f"  Correlation during 1% worst days: {stress_corrs.get('Q1%', np.nan):.4f}")
            print(f"  → Classification: {category}")

        self.results['safehaven_classification'] = pd.DataFrame(classifications).T

        return self.results['safehaven_classification']

    def market_stress_regression(self):
        """
        Regression analysis: Asset return ~ Market dummy + Market return + controls
        Following Baur & McDermott (2010) methodology
        """
        utils.print_section_header("MARKET STRESS REGRESSION ANALYSIS")

        if 'sp500' not in self.returns.columns:
            return None

        from sklearn.linear_model import LinearRegression

        market_ret = self.returns['sp500']
        regression_results = {}

        for asset in ['bitcoin', 'gold']:
            if asset not in self.returns.columns:
                continue

            asset_ret = self.returns[asset].dropna()

            # Create market stress dummy (1 if market < 5% quantile)
            threshold = market_ret.quantile(0.05)
            stress_dummy = (market_ret <= threshold).astype(int)

            # Align data
            aligned = pd.DataFrame({
                'asset': asset_ret,
                'market': market_ret,
                'stress': stress_dummy
            }).dropna()

            # Regression: asset ~ market + stress_dummy + (stress_dummy × market)
            X = aligned[['market', 'stress']].values
            X_interaction = (aligned['market'] * aligned['stress']).values.reshape(-1, 1)
            X = np.column_stack([X, X_interaction])

            y = aligned['asset'].values

            model = LinearRegression()
            model.fit(X, y)

            # Extract coefficients
            beta_market = model.coef_[0]
            beta_stress = model.coef_[1]
            beta_interaction = model.coef_[2]
            intercept = model.intercept_

            # R-squared
            r_squared = model.score(X, y)

            # Interpretation:
            # beta_market: normal time sensitivity to market
            # beta_stress: additional return during stress
            # beta_interaction: change in market sensitivity during stress

            regression_results[asset] = {
                'Beta (Normal)': beta_market,
                'Beta (Stress Dummy)': beta_stress,
                'Beta (Interaction)': beta_interaction,
                'Intercept': intercept,
                'R-squared': r_squared,
                'Total Beta (Stress)': beta_market + beta_interaction,
            }

            print(f"\n{asset.upper()} Regression Results:")
            print(f"  Normal Market Beta: {beta_market:.4f}")
            print(f"  Stress Dummy Coef: {beta_stress:.4f}")
            print(f"  Interaction Coef: {beta_interaction:.4f}")
            print(f"  Total Beta (Stress): {beta_market + beta_interaction:.4f}")
            print(f"  R²: {r_squared:.4f}")

            # Safe haven if interaction is significantly negative
            is_safe_haven_reg = beta_interaction < -0.1
            print(f"  → Safe Haven (regression): {is_safe_haven_reg}")

        self.results['stress_regression'] = pd.DataFrame(regression_results).T

        return self.results['stress_regression']

    def crisis_period_analysis(self):
        """Analyze behavior during specific crisis periods"""
        utils.print_section_header("CRISIS PERIOD ANALYSIS")

        crisis_performance = {}

        for crisis_name, (start, end) in config.CRISIS_PERIODS.items():
            print(f"\n{crisis_name} ({start} to {end}):")

            try:
                crisis_returns = self.returns.loc[start:end]

                if len(crisis_returns) == 0:
                    print(f"  No data available for this period")
                    continue

                crisis_stats = {}

                for col in crisis_returns.columns:
                    ret = crisis_returns[col].dropna()

                    if len(ret) > 0:
                        total_ret = (1 + ret).prod() - 1
                        vol = ret.std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
                        max_dd, _ = utils.max_drawdown(ret)

                        crisis_stats[col] = {
                            'Total Return': total_ret,
                            'Annualized Vol': vol,
                            'Max Drawdown': max_dd,
                            'Worst Day': ret.min(),
                            'Best Day': ret.max(),
                        }

                        print(f"  {col:15s}: Return={total_ret:+.2%}, Vol={vol:.1%}, MaxDD={max_dd:.2%}")

                crisis_performance[crisis_name] = pd.DataFrame(crisis_stats).T

            except Exception as e:
                print(f"  Error analyzing {crisis_name}: {e}")

        self.results['crisis_performance'] = crisis_performance

        return crisis_performance

    def vix_conditional_analysis(self):
        """Analyze correlation conditional on VIX levels"""
        utils.print_section_header("VIX-CONDITIONAL CORRELATION")

        if 'vix' not in self.returns.columns or 'sp500' not in self.returns.columns:
            print("VIX or SP500 data not available")
            return None

        vix_price = self.prices['vix']
        market_ret = self.returns['sp500']

        # Define high/low VIX regimes
        vix_median = vix_price.median()
        high_vix_mask = vix_price > config.VIX_HIGH_THRESHOLD
        low_vix_mask = vix_price <= vix_median

        vix_conditional = {}

        for asset in ['bitcoin', 'gold']:
            if asset not in self.returns.columns:
                continue

            asset_ret = self.returns[asset]

            # Overall correlation
            overall_corr = asset_ret.corr(market_ret)

            # Correlation during high VIX
            high_vix_corr = asset_ret[high_vix_mask].corr(market_ret[high_vix_mask])

            # Correlation during low VIX
            low_vix_corr = asset_ret[low_vix_mask].corr(market_ret[low_vix_mask])

            vix_conditional[asset] = {
                'Overall Correlation': overall_corr,
                f'High VIX (>{config.VIX_HIGH_THRESHOLD}) Corr': high_vix_corr,
                'Low VIX Corr': low_vix_corr,
                'Difference (High - Low)': high_vix_corr - low_vix_corr,
            }

            print(f"\n{asset.upper()}:")
            print(f"  Overall Correlation: {overall_corr:.4f}")
            print(f"  High VIX Correlation: {high_vix_corr:.4f}")
            print(f"  Low VIX Correlation: {low_vix_corr:.4f}")
            print(f"  Change: {high_vix_corr - low_vix_corr:+.4f}")

        self.results['vix_conditional'] = pd.DataFrame(vix_conditional).T

        return self.results['vix_conditional']

    def flight_to_quality_test(self):
        """
        Test flight-to-quality behavior
        Do Bitcoin/Gold rise when market crashes?
        """
        utils.print_section_header("FLIGHT-TO-QUALITY TEST")

        if 'sp500' not in self.returns.columns:
            return None

        market_ret = self.returns['sp500']

        # Define crash days (< -3% return)
        crash_mask = market_ret < config.SPX_CRASH_THRESHOLD

        flight_results = {}

        for asset in ['bitcoin', 'gold']:
            if asset not in self.returns.columns:
                continue

            asset_ret = self.returns[asset]

            # Performance on crash days
            crash_day_returns = asset_ret[crash_mask]

            # Statistics
            n_crash_days = crash_mask.sum()
            pct_positive = (crash_day_returns > 0).sum() / n_crash_days if n_crash_days > 0 else 0
            avg_return_crash = crash_day_returns.mean()
            avg_return_normal = asset_ret[~crash_mask].mean()

            # T-test: are returns on crash days different?
            if n_crash_days >= 5:
                t_stat, p_value = stats.ttest_ind(
                    crash_day_returns.dropna(),
                    asset_ret[~crash_mask].dropna()
                )
            else:
                t_stat, p_value = np.nan, np.nan

            flight_results[asset] = {
                'Crash Days': n_crash_days,
                'Avg Return (Crash Days)': avg_return_crash,
                'Avg Return (Normal Days)': avg_return_normal,
                '% Positive on Crash Days': pct_positive,
                'T-statistic': t_stat,
                'P-value': p_value,
                'Flight-to-Quality': avg_return_crash > avg_return_normal,
            }

            print(f"\n{asset.upper()}:")
            print(f"  Market Crash Days (< {config.SPX_CRASH_THRESHOLD:.1%}): {n_crash_days}")
            print(f"  Avg Return on Crash Days: {avg_return_crash:.2%}")
            print(f"  Avg Return on Normal Days: {avg_return_normal:.2%}")
            print(f"  % Positive on Crash Days: {pct_positive:.1%}")
            print(f"  → Flight-to-Quality: {avg_return_crash > avg_return_normal}")

        self.results['flight_to_quality'] = pd.DataFrame(flight_results).T

        return self.results['flight_to_quality']

    def save_results(self):
        """Save safe-haven analysis results"""
        utils.print_section_header("SAVING SAFE-HAVEN RESULTS")

        if 'safehaven_classification' in self.results:
            utils.save_table_csv(self.results['safehaven_classification'], 'safehaven_classification.csv')

        if 'stress_regression' in self.results:
            utils.save_table_csv(self.results['stress_regression'], 'stress_regression.csv')

        if 'vix_conditional' in self.results:
            utils.save_table_csv(self.results['vix_conditional'], 'vix_conditional.csv')

        if 'flight_to_quality' in self.results:
            utils.save_table_csv(self.results['flight_to_quality'], 'flight_to_quality.csv')

        print("✓ Safe-haven results saved")

    def run_full_analysis(self):
        """Run complete safe-haven analysis"""
        self.classify_safehaven_property()
        self.market_stress_regression()
        self.crisis_period_analysis()
        self.vix_conditional_analysis()
        self.flight_to_quality_test()
        self.save_results()

        return self.results


def main():
    """Standalone execution"""
    from data.download import DataDownloader

    downloader = DataDownloader()
    if not downloader.load_data():
        print("No data found. Run data download first.")
        return

    analyzer = SafeHavenAnalyzer(downloader.prices, downloader.returns)
    results = analyzer.run_full_analysis()

    return analyzer, results


if __name__ == "__main__":
    analyzer, results = main()
