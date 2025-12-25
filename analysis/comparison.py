"""
Quantitative Comparison Module
Explicit volatility and correlation comparisons between Bitcoin and Gold
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import utils


class QuantitativeComparison:
    """Detailed quantitative comparison of Bitcoin vs Gold"""

    def __init__(self, prices, returns):
        self.prices = prices
        self.returns = returns
        self.results = {}

    def volatility_comparison(self):
        """
        Calculate and compare volatility levels
        Explicitly show Bitcoin vol as multiple of Gold vol
        """
        utils.print_section_header("VOLATILITY QUANTITATIVE COMPARISON")

        vol_stats = {}

        for asset in ['bitcoin', 'gold', 'sp500']:
            if asset not in self.returns.columns:
                continue

            ret = self.returns[asset].dropna()

            # Realized volatility (annualized)
            daily_vol = ret.std()
            annual_vol = daily_vol * np.sqrt(config.TRADING_DAYS_PER_YEAR)

            # Rolling volatility statistics
            rolling_vol = ret.rolling(30).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)

            vol_stats[asset] = {
                'Daily Volatility': daily_vol,
                'Annual Volatility': annual_vol,
                'Avg 30d Rolling Vol': rolling_vol.mean(),
                'Min 30d Rolling Vol': rolling_vol.min(),
                'Max 30d Rolling Vol': rolling_vol.max(),
                'Vol of Vol': rolling_vol.std(),
            }

        vol_df = pd.DataFrame(vol_stats).T

        print("\nVolatility Statistics:")
        print(vol_df.to_string())

        # Volatility ratios
        if 'bitcoin' in vol_stats and 'gold' in vol_stats:
            btc_vol = vol_stats['bitcoin']['Annual Volatility']
            gold_vol = vol_stats['gold']['Annual Volatility']
            vol_ratio = btc_vol / gold_vol

            print("\n" + "="*80)
            print("BITCOIN vs GOLD VOLATILITY:")
            print("="*80)
            print(f"  Bitcoin Annual Vol:  {btc_vol:.2%}")
            print(f"  Gold Annual Vol:     {gold_vol:.2%}")
            print(f"  ▶ Bitcoin vol is {vol_ratio:.2f}x Gold vol")
            print(f"  ▶ Difference: {btc_vol - gold_vol:+.2%}")

        if 'bitcoin' in vol_stats and 'sp500' in vol_stats:
            btc_vol = vol_stats['bitcoin']['Annual Volatility']
            spx_vol = vol_stats['sp500']['Annual Volatility']
            vol_ratio = btc_vol / spx_vol

            print("\n" + "="*80)
            print("BITCOIN vs S&P 500 VOLATILITY:")
            print("="*80)
            print(f"  Bitcoin Annual Vol:  {btc_vol:.2%}")
            print(f"  S&P 500 Annual Vol:  {spx_vol:.2%}")
            print(f"  ▶ Bitcoin vol is {vol_ratio:.2f}x S&P 500 vol")

        self.results['volatility_comparison'] = vol_df

        return vol_df

    def correlation_comparison_matrix(self):
        """
        Create comprehensive correlation comparison
        Show Bitcoin and Gold correlations with all other assets
        """
        utils.print_section_header("CORRELATION COMPARISON MATRIX")

        # Full correlation matrix
        corr_matrix = self.returns.corr()

        # Extract Bitcoin and Gold rows
        comparison_assets = ['bitcoin', 'gold']
        available = [a for a in comparison_assets if a in corr_matrix.index]

        if len(available) < 2:
            print("Insufficient assets for comparison")
            return None

        comparison_df = corr_matrix.loc[available, :]

        print("\nReturns Correlation Comparison:")
        print(comparison_df.to_string())

        # Calculate correlation differences
        if 'bitcoin' in available and 'gold' in available:
            corr_diff = corr_matrix.loc['bitcoin'] - corr_matrix.loc['gold']
            corr_diff = corr_diff.drop(['bitcoin', 'gold'], errors='ignore')

            print("\n" + "="*80)
            print("CORRELATION DIFFERENCE (Bitcoin - Gold):")
            print("="*80)
            for asset in corr_diff.index:
                btc_corr = corr_matrix.loc['bitcoin', asset]
                gold_corr = corr_matrix.loc['gold', asset]
                diff = corr_diff[asset]

                print(f"  {asset.upper():15s}: BTC={btc_corr:+.4f}, GOLD={gold_corr:+.4f}, Diff={diff:+.4f}")

        self.results['correlation_comparison'] = comparison_df

        return comparison_df

    def correlation_with_traditional_assets(self):
        """
        Specific focus on correlation with traditional assets
        """
        utils.print_section_header("CORRELATION WITH TRADITIONAL ASSETS")

        traditional_assets = ['sp500', 'dollar', 'treasury_10y', 'oil']
        crypto_safe = ['bitcoin', 'gold']

        available_trad = [a for a in traditional_assets if a in self.returns.columns]
        available_cs = [a for a in crypto_safe if a in self.returns.columns]

        if not available_trad or not available_cs:
            print("Insufficient assets")
            return None

        # Create sub-correlation matrix
        corr_matrix = self.returns[available_cs + available_trad].corr()
        trad_corr = corr_matrix.loc[available_cs, available_trad]

        print("\nCorrelation with Traditional Assets:")
        print(trad_corr.to_string())

        # Statistical significance test
        from scipy.stats import pearsonr

        print("\n" + "="*80)
        print("CORRELATION SIGNIFICANCE TESTS:")
        print("="*80)

        for crypto in available_cs:
            print(f"\n{crypto.upper()}:")
            for trad in available_trad:
                ret1 = self.returns[crypto].dropna()
                ret2 = self.returns[trad].dropna()

                # Align
                aligned = pd.concat([ret1, ret2], axis=1).dropna()

                if len(aligned) > 30:
                    corr, pvalue = pearsonr(aligned.iloc[:, 0], aligned.iloc[:, 1])
                    sig = "***" if pvalue < 0.01 else "**" if pvalue < 0.05 else "*" if pvalue < 0.10 else ""

                    print(f"  vs {trad.upper():15s}: r={corr:+.4f} (p={pvalue:.4f}) {sig}")

        self.results['traditional_correlation'] = trad_corr

        return trad_corr

    def volatility_stability_comparison(self):
        """
        Compare volatility stability over time
        """
        utils.print_section_header("VOLATILITY STABILITY COMPARISON")

        vol_stability = {}

        for asset in ['bitcoin', 'gold', 'sp500']:
            if asset not in self.returns.columns:
                continue

            ret = self.returns[asset]

            # Calculate rolling volatility
            rolling_vol = ret.rolling(90).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)

            # Volatility of volatility
            vol_of_vol = rolling_vol.std()
            avg_vol = rolling_vol.mean()
            cv_vol = vol_of_vol / avg_vol if avg_vol > 0 else 0  # Coefficient of variation

            vol_stability[asset] = {
                'Avg Volatility (90d)': avg_vol,
                'Volatility of Volatility': vol_of_vol,
                'Coef. of Variation': cv_vol,
                'Min 90d Vol': rolling_vol.min(),
                'Max 90d Vol': rolling_vol.max(),
                'Vol Range': rolling_vol.max() - rolling_vol.min(),
            }

        stability_df = pd.DataFrame(vol_stability).T

        print("\nVolatility Stability Metrics:")
        print(stability_df.to_string())

        print("\n" + "="*80)
        print("INTERPRETATION:")
        print("="*80)
        print("  High 'Volatility of Volatility' → Less stable, regime-switching")
        print("  High 'Coef. of Variation' → Volatility varies significantly over time")

        self.results['volatility_stability'] = stability_df

        return stability_df

    def risk_reward_comparison(self):
        """
        Risk-reward profile comparison
        """
        utils.print_section_header("RISK-REWARD COMPARISON")

        risk_reward = {}

        for asset in self.returns.columns:
            ret = self.returns[asset].dropna()

            ann_ret = utils.annualized_return(ret, config.TRADING_DAYS_PER_YEAR)
            ann_vol = utils.annualized_volatility(ret, config.TRADING_DAYS_PER_YEAR)
            sharpe = utils.sharpe_ratio(ret, config.RISK_FREE_RATE, config.TRADING_DAYS_PER_YEAR)
            max_dd, _ = utils.max_drawdown(ret)

            risk_reward[asset] = {
                'Return': ann_ret,
                'Volatility': ann_vol,
                'Sharpe': sharpe,
                'Max DD': max_dd,
                'Return/Vol': ann_ret / ann_vol if ann_vol > 0 else 0,
                'Return/DD': abs(ann_ret / max_dd) if max_dd != 0 else 0,
            }

        rr_df = pd.DataFrame(risk_reward).T

        print("\nRisk-Reward Metrics:")
        print(rr_df.to_string())

        # Rankings
        print("\n" + "="*80)
        print("RANKINGS:")
        print("="*80)

        print("\nBy Sharpe Ratio:")
        sorted_sharpe = rr_df.sort_values('Sharpe', ascending=False)
        for i, (asset, row) in enumerate(sorted_sharpe.iterrows(), 1):
            print(f"  {i}. {asset.upper():15s}: {row['Sharpe']:.4f}")

        print("\nBy Return/Volatility:")
        sorted_rv = rr_df.sort_values('Return/Vol', ascending=False)
        for i, (asset, row) in enumerate(sorted_rv.iterrows(), 1):
            print(f"  {i}. {asset.upper():15s}: {row['Return/Vol']:.4f}")

        self.results['risk_reward'] = rr_df

        return rr_df

    def plot_volatility_comparison(self):
        """Plot rolling volatility comparison"""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=config.FIGURE_SIZES['double'])

        # Rolling volatility
        for asset in ['bitcoin', 'gold', 'sp500']:
            if asset not in self.returns.columns:
                continue

            rolling_vol = self.returns[asset].rolling(30).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
            color = config.COLORS.get(asset, 'blue')
            ax1.plot(rolling_vol.index, rolling_vol, label=asset.upper(), color=color, linewidth=1.5)

        ax1.set_title('30-Day Rolling Volatility Comparison', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Annualized Volatility', fontsize=11)
        ax1.legend(loc='upper right')
        ax1.grid(True, alpha=0.3)

        # Volatility ratio (Bitcoin / Gold)
        if 'bitcoin' in self.returns.columns and 'gold' in self.returns.columns:
            btc_vol = self.returns['bitcoin'].rolling(30).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
            gold_vol = self.returns['gold'].rolling(30).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
            vol_ratio = btc_vol / gold_vol

            ax2.plot(vol_ratio.index, vol_ratio, color='purple', linewidth=2)
            ax2.axhline(y=vol_ratio.mean(), color='red', linestyle='--',
                       label=f'Mean={vol_ratio.mean():.2f}x', linewidth=2)
            ax2.set_title('Bitcoin Volatility / Gold Volatility Ratio', fontsize=12, fontweight='bold')
            ax2.set_ylabel('Volatility Ratio', fontsize=11)
            ax2.set_xlabel('Date', fontsize=11)
            ax2.legend()
            ax2.grid(True, alpha=0.3)

        plt.tight_layout()

        filepath = os.path.join(config.FIGURE_DIR, 'volatility_comparison.png')
        fig.savefig(filepath, dpi=config.FIGURE_DPI, bbox_inches='tight')
        print(f"\n✓ Saved: {filepath}")

        return fig

    def plot_correlation_heatmap_comparison(self):
        """Plot side-by-side correlation comparison"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=config.FIGURE_SIZES['wide'])

        corr_matrix = self.returns.corr()

        # Bitcoin correlations
        if 'bitcoin' in corr_matrix.index:
            btc_corr = corr_matrix['bitcoin'].drop('bitcoin').sort_values(ascending=False)
            ax1.barh(range(len(btc_corr)), btc_corr.values, color='orange', alpha=0.7)
            ax1.set_yticks(range(len(btc_corr)))
            ax1.set_yticklabels([a.upper() for a in btc_corr.index])
            ax1.set_xlabel('Correlation with Bitcoin', fontsize=11)
            ax1.set_title('Bitcoin Correlations', fontsize=12, fontweight='bold')
            ax1.axvline(x=0, color='black', linewidth=1)
            ax1.grid(True, alpha=0.3, axis='x')

        # Gold correlations
        if 'gold' in corr_matrix.index:
            gold_corr = corr_matrix['gold'].drop('gold').sort_values(ascending=False)
            ax2.barh(range(len(gold_corr)), gold_corr.values, color='gold', alpha=0.7)
            ax2.set_yticks(range(len(gold_corr)))
            ax2.set_yticklabels([a.upper() for a in gold_corr.index])
            ax2.set_xlabel('Correlation with Gold', fontsize=11)
            ax2.set_title('Gold Correlations', fontsize=12, fontweight='bold')
            ax2.axvline(x=0, color='black', linewidth=1)
            ax2.grid(True, alpha=0.3, axis='x')

        plt.tight_layout()

        filepath = os.path.join(config.FIGURE_DIR, 'correlation_comparison_bars.png')
        fig.savefig(filepath, dpi=config.FIGURE_DPI, bbox_inches='tight')
        print(f"✓ Saved: {filepath}")

        return fig

    def save_results(self):
        """Save all comparison results"""
        utils.print_section_header("SAVING COMPARISON RESULTS")

        if 'volatility_comparison' in self.results:
            utils.save_table_csv(self.results['volatility_comparison'], 'volatility_comparison.csv')

        if 'correlation_comparison' in self.results:
            utils.save_table_csv(self.results['correlation_comparison'], 'correlation_comparison.csv')

        if 'risk_reward' in self.results:
            utils.save_table_csv(self.results['risk_reward'], 'risk_reward_comparison.csv')

        print("✓ All comparison results saved")

    def run_full_comparison(self):
        """Run complete quantitative comparison"""
        self.volatility_comparison()
        self.correlation_comparison_matrix()
        self.correlation_with_traditional_assets()
        self.volatility_stability_comparison()
        self.risk_reward_comparison()
        self.plot_volatility_comparison()
        self.plot_correlation_heatmap_comparison()
        self.save_results()

        return self.results


def main():
    """Standalone execution"""
    from data.download import DataDownloader

    downloader = DataDownloader()
    if not downloader.load_data():
        print("No data found. Run data download first.")
        return

    analyzer = QuantitativeComparison(downloader.prices, downloader.returns)
    results = analyzer.run_full_comparison()

    return analyzer, results


if __name__ == "__main__":
    analyzer, results = main()
