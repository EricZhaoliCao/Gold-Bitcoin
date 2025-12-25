"""
Volatility Targeting Strategy
Dynamic asset allocation based on realized volatility
"""
import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import utils


class VolatilityTargeting:
    """
    Volatility targeting strategy

    Adjusts position size to maintain constant volatility:
    weight_t = target_vol / realized_vol_t
    """

    def __init__(self, prices, returns, assets=['bitcoin', 'gold']):
        self.prices = prices
        self.returns = returns
        self.assets = [a for a in assets if a in returns.columns]
        self.results = {}

    def calculate_vol_target_weights(self, asset, target_vol=0.10, lookback=30):
        """
        Calculate volatility-targeted weights

        Parameters:
        -----------
        asset : str
            Asset to apply vol targeting
        target_vol : float
            Target annualized volatility
        lookback : int
            Lookback window for vol estimation

        Returns:
        --------
        weights : pd.Series
            Position weights over time
        """
        ret = self.returns[asset]

        # Calculate realized volatility (annualized)
        realized_vol = ret.rolling(lookback).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)

        # Calculate weights
        weights = target_vol / realized_vol

        # Apply constraints
        weights = weights.clip(
            lower=config.VOL_TARGET['min_weight'],
            upper=config.VOL_TARGET['max_weight']
        )

        # Fill initial NaN with 1.0 (full weight before we have vol estimates)
        weights = weights.fillna(1.0)

        return weights

    def backtest_vol_targeting(self, asset, target_vol=0.10, lookback=30):
        """
        Backtest volatility targeting strategy for single asset

        Returns:
        --------
        results : dict
            Strategy performance metrics
        """
        utils.print_section_header(f"VOL TARGETING: {asset.upper()}")

        # Calculate weights
        weights = self.calculate_vol_target_weights(asset, target_vol, lookback)

        # Calculate strategy returns
        asset_ret = self.returns[asset]
        strategy_ret = weights.shift(1) * asset_ret  # Use previous day's weight
        strategy_ret = strategy_ret.dropna()

        # Buy-and-hold returns for comparison
        bh_ret = asset_ret.loc[strategy_ret.index]

        # Calculate metrics
        strategy_metrics = utils.calculate_all_metrics(strategy_ret, config.TRADING_DAYS_PER_YEAR)
        bh_metrics = utils.calculate_all_metrics(bh_ret, config.TRADING_DAYS_PER_YEAR)

        # Cumulative returns
        strategy_cum = (1 + strategy_ret).cumprod()
        bh_cum = (1 + bh_ret).cumprod()

        # Realized volatility of strategy
        realized_vol = strategy_ret.std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)

        print(f"Target Volatility: {target_vol:.1%}")
        print(f"Realized Volatility: {realized_vol:.1%}")
        print(f"\nStrategy Performance:")
        for key in ['Annualized Return', 'Annualized Volatility', 'Sharpe Ratio', 'Max Drawdown']:
            print(f"  {key}: {utils.format_metric(strategy_metrics[key], key)}")

        print(f"\nBuy-and-Hold Performance:")
        for key in ['Annualized Return', 'Annualized Volatility', 'Sharpe Ratio', 'Max Drawdown']:
            print(f"  {key}: {utils.format_metric(bh_metrics[key], key)}")

        results = {
            'strategy_returns': strategy_ret,
            'bh_returns': bh_ret,
            'weights': weights,
            'strategy_cumulative': strategy_cum,
            'bh_cumulative': bh_cum,
            'strategy_metrics': strategy_metrics,
            'bh_metrics': bh_metrics,
            'realized_vol': realized_vol,
        }

        self.results[f'{asset}_vol_target'] = results

        return results

    def multi_asset_vol_parity(self, target_vol=0.10, lookback=30):
        """
        Multi-asset volatility parity allocation

        Allocates across assets to equalize risk contribution
        """
        utils.print_section_header("MULTI-ASSET VOLATILITY PARITY")

        # Calculate individual vol-targeted weights for each asset
        all_weights = {}

        for asset in self.assets:
            weights = self.calculate_vol_target_weights(asset, target_vol, lookback)
            all_weights[asset] = weights

        weights_df = pd.DataFrame(all_weights)

        # Normalize so weights sum to 1
        # Each asset gets weight proportional to 1/vol
        realized_vols = {}
        for asset in self.assets:
            vol = self.returns[asset].rolling(lookback).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
            realized_vols[asset] = vol

        vols_df = pd.DataFrame(realized_vols)

        # Inverse volatility weighting
        inv_vols = 1 / vols_df
        normalized_weights = inv_vols.div(inv_vols.sum(axis=1), axis=0)

        # Calculate portfolio returns
        portfolio_ret = (normalized_weights.shift(1) * self.returns[self.assets]).sum(axis=1)
        portfolio_ret = portfolio_ret.dropna()

        # Benchmark: equal weight
        equal_weight_ret = self.returns[self.assets].mean(axis=1)
        equal_weight_ret = equal_weight_ret.loc[portfolio_ret.index]

        # Metrics
        portfolio_metrics = utils.calculate_all_metrics(portfolio_ret, config.TRADING_DAYS_PER_YEAR)
        ew_metrics = utils.calculate_all_metrics(equal_weight_ret, config.TRADING_DAYS_PER_YEAR)

        print(f"\nVolatility Parity Portfolio:")
        for key in ['Annualized Return', 'Annualized Volatility', 'Sharpe Ratio', 'Max Drawdown']:
            print(f"  {key}: {utils.format_metric(portfolio_metrics[key], key)}")

        print(f"\nEqual Weight Portfolio:")
        for key in ['Annualized Return', 'Annualized Volatility', 'Sharpe Ratio', 'Max Drawdown']:
            print(f"  {key}: {utils.format_metric(ew_metrics[key], key)}")

        # Average weights
        print(f"\nAverage Allocation (Vol Parity):")
        for asset in self.assets:
            avg_weight = normalized_weights[asset].mean()
            print(f"  {asset.upper()}: {avg_weight:.1%}")

        results = {
            'portfolio_returns': portfolio_ret,
            'weights': normalized_weights,
            'portfolio_metrics': portfolio_metrics,
            'equal_weight_metrics': ew_metrics,
        }

        self.results['vol_parity'] = results

        return results

    def plot_vol_targeting_results(self, asset):
        """Plot volatility targeting results for an asset"""
        import matplotlib.pyplot as plt

        if f'{asset}_vol_target' not in self.results:
            print(f"No results for {asset}")
            return None

        results = self.results[f'{asset}_vol_target']

        fig, axes = plt.subplots(3, 1, figsize=(14, 10))

        # 1. Cumulative returns comparison
        axes[0].plot(results['strategy_cumulative'].index,
                    results['strategy_cumulative'],
                    label='Vol Targeting', linewidth=2, color='blue')
        axes[0].plot(results['bh_cumulative'].index,
                    results['bh_cumulative'],
                    label='Buy & Hold', linewidth=2, color='orange', alpha=0.7)
        axes[0].set_title(f'{asset.upper()} - Volatility Targeting Performance', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Cumulative Return')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)

        # 2. Position weights over time
        axes[1].plot(results['weights'].index, results['weights'],
                    label='Position Weight', linewidth=1.5, color='green')
        axes[1].axhline(y=1.0, color='black', linestyle='--', alpha=0.5, label='100%')
        axes[1].set_title('Dynamic Position Sizing', fontsize=12, fontweight='bold')
        axes[1].set_ylabel('Weight')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)

        # 3. Rolling volatility
        strategy_vol = results['strategy_returns'].rolling(30).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
        bh_vol = results['bh_returns'].rolling(30).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)

        axes[2].plot(strategy_vol.index, strategy_vol,
                    label='Vol Targeting', linewidth=2, color='blue')
        axes[2].plot(bh_vol.index, bh_vol,
                    label='Buy & Hold', linewidth=2, color='orange', alpha=0.7)
        axes[2].axhline(y=config.VOL_TARGET['target_vol'], color='red',
                       linestyle='--', label=f'Target ({config.VOL_TARGET["target_vol"]:.0%})')
        axes[2].set_title('30-Day Rolling Volatility', fontsize=12, fontweight='bold')
        axes[2].set_ylabel('Annualized Volatility')
        axes[2].set_xlabel('Date')
        axes[2].legend()
        axes[2].grid(True, alpha=0.3)

        plt.tight_layout()

        # Save
        filepath = os.path.join(config.FIGURE_DIR, f'vol_targeting_{asset}.png')
        fig.savefig(filepath, dpi=config.FIGURE_DPI, bbox_inches='tight')
        print(f"✓ Saved: {filepath}")

        return fig

    def run_full_backtest(self):
        """Run complete volatility targeting backtest"""
        # Individual asset vol targeting
        for asset in self.assets:
            self.backtest_vol_targeting(
                asset,
                target_vol=config.VOL_TARGET['target_vol'],
                lookback=config.VOL_TARGET['lookback']
            )
            self.plot_vol_targeting_results(asset)

        # Multi-asset vol parity
        if len(self.assets) >= 2:
            self.multi_asset_vol_parity(
                target_vol=config.RISK_PARITY_VOL_TARGET,
                lookback=config.VOL_TARGET['lookback']
            )

        return self.results


def main():
    """Standalone execution"""
    from data.download import DataDownloader

    downloader = DataDownloader()
    if not downloader.load_data():
        print("No data found. Run data download first.")
        return

    strategy = VolatilityTargeting(downloader.prices, downloader.returns)
    results = strategy.run_full_backtest()

    return strategy, results


if __name__ == "__main__":
    strategy, results = main()
