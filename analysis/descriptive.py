"""
Descriptive Statistics Module
Comprehensive descriptive analysis of returns and risk metrics
"""
import pandas as pd
import numpy as np
from scipy import stats
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import utils


class DescriptiveAnalyzer:
    """Perform descriptive statistical analysis"""

    def __init__(self, prices, returns):
        self.prices = prices
        self.returns = returns
        self.results = {}

    def calculate_basic_stats(self):
        """Calculate basic statistics for all assets"""
        utils.print_section_header("DESCRIPTIVE STATISTICS")

        stats_dict = {}

        for col in self.returns.columns:
            ret = self.returns[col].dropna()
            metrics = utils.calculate_all_metrics(
                ret,
                periods_per_year=config.TRADING_DAYS_PER_YEAR,
                risk_free_rate=config.RISK_FREE_RATE
            )
            stats_dict[col] = metrics

        # Create DataFrame
        self.results['basic_stats'] = pd.DataFrame(stats_dict).T

        print(self.results['basic_stats'].to_string())

        return self.results['basic_stats']

    def test_normality(self):
        """Test for normality using Jarque-Bera test"""
        utils.print_section_header("NORMALITY TESTS (Jarque-Bera)")

        jb_results = {}

        for col in self.returns.columns:
            ret = self.returns[col].dropna()
            jb_stat, jb_pvalue = stats.jarque_bera(ret)

            jb_results[col] = {
                'JB Statistic': jb_stat,
                'P-value': jb_pvalue,
                'Normal (p>0.05)': jb_pvalue > 0.05
            }

            print(f"{col}:")
            print(f"  JB Statistic: {jb_stat:.4f}")
            print(f"  P-value: {jb_pvalue:.6f}")
            print(f"  Normal: {jb_pvalue > 0.05}\n")

        self.results['normality'] = pd.DataFrame(jb_results).T

        return self.results['normality']

    def calculate_rolling_metrics(self):
        """Calculate rolling performance metrics"""
        utils.print_section_header("CALCULATING ROLLING METRICS")

        rolling_results = {}

        for asset in self.returns.columns:
            print(f"Processing {asset}...")
            ret = self.returns[asset]

            # Rolling volatility
            for window in config.VOLATILITY_WINDOWS:
                key = f'{asset}_vol_{window}d'
                rolling_results[key] = (
                    ret.rolling(window).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
                )

            # Rolling Sharpe
            for window in [90, 180]:
                key = f'{asset}_sharpe_{window}d'
                rolling_results[key] = utils.rolling_sharpe(
                    ret, window, config.TRADING_DAYS_PER_YEAR
                )

            # Rolling returns (annualized)
            for window in [90, 180, 252]:
                key = f'{asset}_return_{window}d'
                rolling_results[key] = (
                    ret.rolling(window).apply(
                        lambda x: utils.annualized_return(x, config.TRADING_DAYS_PER_YEAR)
                    )
                )

        self.results['rolling_metrics'] = pd.DataFrame(rolling_results)

        print(f"✓ Calculated {len(rolling_results)} rolling metrics")

        return self.results['rolling_metrics']

    def calculate_drawdowns(self):
        """Calculate drawdown series for all assets"""
        utils.print_section_header("DRAWDOWN ANALYSIS")

        drawdowns = {}
        dd_stats = {}

        for col in self.returns.columns:
            ret = self.returns[col]
            dd = utils.drawdown_series(ret)
            drawdowns[col] = dd

            # Drawdown statistics
            max_dd, dd_duration = utils.max_drawdown(ret)
            dd_stats[col] = {
                'Max Drawdown': max_dd,
                'Max Duration (days)': dd_duration,
                'Current Drawdown': dd.iloc[-1],
                'Drawdown < -10%': (dd < -0.10).sum(),
                'Drawdown < -20%': (dd < -0.20).sum(),
            }

            print(f"{col}:")
            print(f"  Max Drawdown: {max_dd:.2%}")
            print(f"  Max Duration: {dd_duration} days")
            print(f"  Current Drawdown: {dd.iloc[-1]:.2%}\n")

        self.results['drawdowns'] = pd.DataFrame(drawdowns)
        self.results['drawdown_stats'] = pd.DataFrame(dd_stats).T

        return self.results['drawdowns'], self.results['drawdown_stats']

    def tail_risk_analysis(self):
        """Analyze tail risk and extreme events"""
        utils.print_section_header("TAIL RISK ANALYSIS")

        tail_stats = {}

        for col in self.returns.columns:
            ret = self.returns[col].dropna()

            # Percentiles
            p1 = ret.quantile(0.01)
            p5 = ret.quantile(0.05)
            p95 = ret.quantile(0.95)
            p99 = ret.quantile(0.99)

            # Tail ratios
            left_tail = ret[ret < p5].mean()
            right_tail = ret[ret > p95].mean()

            tail_stats[col] = {
                '1st Percentile': p1,
                '5th Percentile': p5,
                '95th Percentile': p95,
                '99th Percentile': p99,
                'Left Tail Mean (<5%)': left_tail,
                'Right Tail Mean (>95%)': right_tail,
                'Tail Ratio (R/L)': right_tail / abs(left_tail) if left_tail < 0 else np.nan,
            }

        self.results['tail_risk'] = pd.DataFrame(tail_stats).T

        print(self.results['tail_risk'].to_string())

        return self.results['tail_risk']

    def comparison_to_benchmarks(self, benchmark_col='sp500'):
        """Compare all assets to benchmark"""
        utils.print_section_header(f"COMPARISON TO {benchmark_col.upper()}")

        if benchmark_col not in self.returns.columns:
            print(f"Warning: {benchmark_col} not found in data")
            return None

        benchmark_ret = self.returns[benchmark_col]
        comparison = {}

        for col in self.returns.columns:
            if col == benchmark_col:
                continue

            asset_ret = self.returns[col]

            # Calculate beta
            valid_idx = asset_ret.notna() & benchmark_ret.notna()
            beta = utils.calculate_beta(
                asset_ret[valid_idx].values,
                benchmark_ret[valid_idx].values
            )

            # Calculate correlation
            corr = asset_ret.corr(benchmark_ret)

            # Performance comparison
            asset_stats = utils.calculate_all_metrics(asset_ret)
            bench_stats = utils.calculate_all_metrics(benchmark_ret)

            comparison[col] = {
                'Beta': beta,
                'Correlation': corr,
                'Ann. Return': asset_stats['Annualized Return'],
                'Benchmark Return': bench_stats['Annualized Return'],
                'Excess Return': asset_stats['Annualized Return'] - bench_stats['Annualized Return'],
                'Ann. Vol': asset_stats['Annualized Volatility'],
                'Benchmark Vol': bench_stats['Annualized Volatility'],
                'Sharpe': asset_stats['Sharpe Ratio'],
                'Benchmark Sharpe': bench_stats['Sharpe Ratio'],
            }

        self.results['benchmark_comparison'] = pd.DataFrame(comparison).T

        print(self.results['benchmark_comparison'].to_string())

        return self.results['benchmark_comparison']

    def save_results(self):
        """Save all results to files"""
        utils.print_section_header("SAVING RESULTS")

        # Save basic stats
        if 'basic_stats' in self.results:
            utils.save_table_csv(self.results['basic_stats'], 'descriptive_stats.csv')

        # Save drawdown stats
        if 'drawdown_stats' in self.results:
            utils.save_table_csv(self.results['drawdown_stats'], 'drawdown_stats.csv')

        # Save tail risk
        if 'tail_risk' in self.results:
            utils.save_table_csv(self.results['tail_risk'], 'tail_risk.csv')

        # Save benchmark comparison
        if 'benchmark_comparison' in self.results:
            utils.save_table_csv(self.results['benchmark_comparison'], 'benchmark_comparison.csv')

        print("✓ All results saved")

    def run_full_analysis(self):
        """Run complete descriptive analysis"""
        self.calculate_basic_stats()
        self.test_normality()
        self.calculate_rolling_metrics()
        self.calculate_drawdowns()
        self.tail_risk_analysis()
        self.comparison_to_benchmarks()
        self.save_results()

        return self.results


def main():
    """Standalone execution"""
    # Load data
    from data.download import DataDownloader

    downloader = DataDownloader()
    if not downloader.load_data():
        print("No data found. Run data download first.")
        return

    # Run analysis
    analyzer = DescriptiveAnalyzer(downloader.prices, downloader.returns)
    results = analyzer.run_full_analysis()

    return analyzer, results


if __name__ == "__main__":
    analyzer, results = main()
