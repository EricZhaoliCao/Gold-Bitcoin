"""
Correlation Analysis Module
Analyzes correlation structure and dynamics
"""
import pandas as pd
import numpy as np
from scipy import stats
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import utils


class CorrelationAnalyzer:
    """Analyze correlation structure"""

    def __init__(self, prices, returns):
        self.prices = prices
        self.returns = returns
        self.results = {}

    def calculate_correlation_matrix(self):
        """Calculate correlation matrices for prices and returns"""
        utils.print_section_header("CORRELATION ANALYSIS")

        # Price correlation
        price_corr = self.prices.corr()
        print("Price Correlation Matrix:")
        print(price_corr.to_string())

        # Returns correlation
        returns_corr = self.returns.corr()
        print("\nReturns Correlation Matrix:")
        print(returns_corr.to_string())

        self.results['price_correlation'] = price_corr
        self.results['returns_correlation'] = returns_corr

        return price_corr, returns_corr

    def rolling_correlation(self, asset1='bitcoin', asset2='gold'):
        """Calculate rolling correlations between two assets"""
        utils.print_section_header(f"ROLLING CORRELATION: {asset1.upper()} vs {asset2.upper()}")

        if asset1 not in self.returns.columns or asset2 not in self.returns.columns:
            print(f"Warning: Assets not found in data")
            return None

        rolling_corrs = {}

        for window in config.CORRELATION_WINDOWS:
            key = f'corr_{window}d'
            rolling_corrs[key] = self.returns[asset1].rolling(window).corr(self.returns[asset2])

            # Calculate statistics
            corr_mean = rolling_corrs[key].mean()
            corr_std = rolling_corrs[key].std()
            corr_min = rolling_corrs[key].min()
            corr_max = rolling_corrs[key].max()

            print(f"\n{window}-day Rolling Correlation:")
            print(f"  Mean: {corr_mean:.4f}")
            print(f"  Std Dev: {corr_std:.4f}")
            print(f"  Range: [{corr_min:.4f}, {corr_max:.4f}]")

        self.results[f'rolling_corr_{asset1}_{asset2}'] = pd.DataFrame(rolling_corrs)

        return self.results[f'rolling_corr_{asset1}_{asset2}']

    def pairwise_rolling_correlations(self):
        """Calculate rolling correlations for all pairs"""
        utils.print_section_header("PAIRWISE ROLLING CORRELATIONS")

        # Focus on key pairs
        key_pairs = [
            ('bitcoin', 'gold'),
            ('bitcoin', 'sp500'),
            ('gold', 'sp500'),
            ('bitcoin', 'dollar'),
            ('gold', 'dollar'),
        ]

        all_rolling_corrs = {}

        for asset1, asset2 in key_pairs:
            if asset1 in self.returns.columns and asset2 in self.returns.columns:
                print(f"\nProcessing {asset1} vs {asset2}...")

                for window in [90]:  # Use 90-day for summary
                    key = f'{asset1}_{asset2}_{window}d'
                    corr = self.returns[asset1].rolling(window).corr(self.returns[asset2])
                    all_rolling_corrs[key] = corr

        self.results['all_rolling_correlations'] = pd.DataFrame(all_rolling_corrs)

        print(f"\n✓ Calculated {len(all_rolling_corrs)} rolling correlation series")

        return self.results['all_rolling_correlations']

    def correlation_stability_test(self):
        """Test if correlations are stable over time"""
        utils.print_section_header("CORRELATION STABILITY TESTS")

        # Split data into periods
        n = len(self.returns)
        mid_point = n // 2

        first_half = self.returns.iloc[:mid_point]
        second_half = self.returns.iloc[mid_point:]

        # Calculate correlations for each period
        corr_first = first_half.corr()
        corr_second = second_half.corr()

        # Calculate difference
        corr_diff = corr_second - corr_first

        print("Correlation Change (Second Half - First Half):")
        print(corr_diff.to_string())

        # Statistical test for correlation stability (Fisher's Z-transform)
        stability_results = {}

        pairs = [('bitcoin', 'gold'), ('bitcoin', 'sp500'), ('gold', 'sp500')]

        for asset1, asset2 in pairs:
            if asset1 in self.returns.columns and asset2 in self.returns.columns:
                r1 = first_half[asset1].corr(second_half[asset2])
                r2 = second_half[asset1].corr(second_half[asset2])
                n1 = len(first_half)
                n2 = len(second_half)

                # Fisher Z-transform
                z1 = 0.5 * np.log((1 + r1) / (1 - r1))
                z2 = 0.5 * np.log((1 + r2) / (1 - r2))

                # Test statistic
                se = np.sqrt(1/(n1-3) + 1/(n2-3))
                z_stat = (z1 - z2) / se
                p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))

                stability_results[f'{asset1}_{asset2}'] = {
                    'Corr Period 1': r1,
                    'Corr Period 2': r2,
                    'Change': r2 - r1,
                    'Z-statistic': z_stat,
                    'P-value': p_value,
                    'Stable (p>0.05)': p_value > 0.05
                }

        self.results['correlation_stability'] = pd.DataFrame(stability_results).T

        print("\nStability Test Results:")
        print(self.results['correlation_stability'].to_string())

        return self.results['correlation_stability']

    def conditional_correlation(self, condition_asset='sp500', condition_type='negative'):
        """
        Calculate correlation conditional on market conditions

        Parameters:
        -----------
        condition_asset : str
            Asset to use for conditioning
        condition_type : str
            'negative', 'positive', 'high_vol', 'low_vol'
        """
        utils.print_section_header(f"CONDITIONAL CORRELATION ({condition_type.upper()})")

        if condition_asset not in self.returns.columns:
            print(f"Warning: {condition_asset} not found")
            return None

        # Define condition
        condition_ret = self.returns[condition_asset]

        if condition_type == 'negative':
            mask = condition_ret < 0
        elif condition_type == 'positive':
            mask = condition_ret > 0
        elif condition_type == 'high_vol':
            vol = condition_ret.rolling(30).std()
            mask = vol > vol.median()
        elif condition_type == 'low_vol':
            vol = condition_ret.rolling(30).std()
            mask = vol <= vol.median()
        else:
            raise ValueError(f"Unknown condition type: {condition_type}")

        # Calculate conditional correlations
        unconditional_corr = self.returns.corr()
        conditional_corr = self.returns[mask].corr()

        print(f"\nUnconditional Correlation:")
        print(unconditional_corr.to_string())

        print(f"\nConditional Correlation ({condition_type} {condition_asset}):")
        print(conditional_corr.to_string())

        self.results[f'conditional_corr_{condition_type}'] = {
            'unconditional': unconditional_corr,
            'conditional': conditional_corr,
            'difference': conditional_corr - unconditional_corr
        }

        print(f"\nCorrelation Change:")
        print(self.results[f'conditional_corr_{condition_type}']['difference'].to_string())

        return self.results[f'conditional_corr_{condition_type}']

    def tail_correlation_analysis(self, quantile=0.05):
        """Analyze correlation in tail events"""
        utils.print_section_header(f"TAIL CORRELATION (Q={quantile})")

        tail_corrs = {}

        # Focus on key assets
        key_assets = ['bitcoin', 'gold', 'sp500']
        available_assets = [a for a in key_assets if a in self.returns.columns]

        for i, asset1 in enumerate(available_assets):
            for asset2 in available_assets[i+1:]:
                # Overall correlation
                overall_corr = self.returns[asset1].corr(self.returns[asset2])

                # Lower tail
                lower_tail_corr = utils.tail_correlation(
                    self.returns[asset1],
                    self.returns[asset2],
                    quantile=quantile
                )

                # Upper tail
                upper_tail_corr = utils.tail_correlation(
                    -self.returns[asset1],  # Flip for upper tail
                    -self.returns[asset2],
                    quantile=quantile
                )

                tail_corrs[f'{asset1}_{asset2}'] = {
                    'Overall': overall_corr,
                    'Lower Tail': lower_tail_corr,
                    'Upper Tail': upper_tail_corr,
                    'Tail Asymmetry': lower_tail_corr - upper_tail_corr if not pd.isna(lower_tail_corr) and not pd.isna(upper_tail_corr) else np.nan
                }

                print(f"\n{asset1.upper()} vs {asset2.upper()}:")
                print(f"  Overall Correlation: {overall_corr:.4f}")
                print(f"  Lower Tail ({quantile:.0%}): {lower_tail_corr:.4f}")
                print(f"  Upper Tail ({quantile:.0%}): {upper_tail_corr:.4f}")

        self.results['tail_correlations'] = pd.DataFrame(tail_corrs).T

        return self.results['tail_correlations']

    def save_results(self):
        """Save correlation analysis results"""
        utils.print_section_header("SAVING CORRELATION RESULTS")

        # Save correlation matrices
        if 'price_correlation' in self.results:
            utils.save_table_csv(self.results['price_correlation'], 'price_correlation.csv')

        if 'returns_correlation' in self.results:
            utils.save_table_csv(self.results['returns_correlation'], 'returns_correlation.csv')

        # Save stability tests
        if 'correlation_stability' in self.results:
            utils.save_table_csv(self.results['correlation_stability'], 'correlation_stability.csv')

        # Save tail correlations
        if 'tail_correlations' in self.results:
            utils.save_table_csv(self.results['tail_correlations'], 'tail_correlations.csv')

        print("✓ Correlation results saved")

    def run_full_analysis(self):
        """Run complete correlation analysis"""
        self.calculate_correlation_matrix()
        self.rolling_correlation('bitcoin', 'gold')
        self.pairwise_rolling_correlations()
        self.correlation_stability_test()
        self.conditional_correlation('sp500', 'negative')
        self.tail_correlation_analysis(quantile=0.05)
        self.save_results()

        return self.results


def main():
    """Standalone execution"""
    from data.download import DataDownloader

    downloader = DataDownloader()
    if not downloader.load_data():
        print("No data found. Run data download first.")
        return

    analyzer = CorrelationAnalyzer(downloader.prices, downloader.returns)
    results = analyzer.run_full_analysis()

    return analyzer, results


if __name__ == "__main__":
    analyzer, results = main()
