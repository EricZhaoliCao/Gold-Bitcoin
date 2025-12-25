"""
Portfolio Optimization Module
Monte Carlo simulation and efficient frontier construction
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import sys
import os
from scipy.optimize import minimize

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import utils


class PortfolioOptimizer:
    """
    Portfolio optimization using Monte Carlo simulation and analytical methods
    """

    def __init__(self, returns, assets=['bitcoin', 'gold'], risk_free_rate=0.0):
        """
        Initialize optimizer

        Parameters:
        -----------
        returns : pd.DataFrame
            Daily returns
        assets : list
            List of assets to include
        risk_free_rate : float
            Annual risk-free rate
        """
        self.returns = returns[assets].dropna()
        self.assets = assets
        self.risk_free_rate = risk_free_rate
        self.n_assets = len(assets)

        # Calculate expected returns and covariance
        self.annual_returns = self.returns.mean() * config.TRADING_DAYS_PER_YEAR
        self.cov_matrix = self.returns.cov() * config.TRADING_DAYS_PER_YEAR

        self.results = {}

    def portfolio_stats(self, weights):
        """
        Calculate portfolio statistics

        Parameters:
        -----------
        weights : np.array
            Portfolio weights

        Returns:
        --------
        ret : float
            Expected annual return
        vol : float
            Annual volatility
        sharpe : float
            Sharpe ratio
        """
        weights = np.array(weights)

        # Portfolio return
        ret = np.sum(self.annual_returns * weights)

        # Portfolio volatility
        vol = np.sqrt(np.dot(weights.T, np.dot(self.cov_matrix, weights)))

        # Sharpe ratio
        sharpe = (ret - self.risk_free_rate) / vol if vol > 0 else 0

        return ret, vol, sharpe

    def monte_carlo_simulation(self, n_portfolios=10000):
        """
        Monte Carlo simulation to generate random portfolios

        Parameters:
        -----------
        n_portfolios : int
            Number of random portfolios to generate

        Returns:
        --------
        results_df : pd.DataFrame
            Portfolio statistics
        """
        utils.print_section_header("MONTE CARLO PORTFOLIO SIMULATION")

        print(f"Generating {n_portfolios:,} random portfolios...")
        print(f"Assets: {', '.join(self.assets)}")

        np.random.seed(config.RANDOM_SEED)

        results = {
            'returns': [],
            'volatility': [],
            'sharpe': [],
        }

        # Add weights columns
        for asset in self.assets:
            results[f'weight_{asset}'] = []

        for _ in range(n_portfolios):
            # Generate random weights
            weights = np.random.random(self.n_assets)
            weights /= np.sum(weights)  # Normalize to sum to 1

            # Calculate portfolio stats
            ret, vol, sharpe = self.portfolio_stats(weights)

            # Store results
            results['returns'].append(ret)
            results['volatility'].append(vol)
            results['sharpe'].append(sharpe)

            for i, asset in enumerate(self.assets):
                results[f'weight_{asset}'].append(weights[i])

        results_df = pd.DataFrame(results)

        # Find special portfolios
        max_sharpe_idx = results_df['sharpe'].idxmax()
        min_vol_idx = results_df['volatility'].idxmin()

        self.mc_results = results_df
        self.max_sharpe_portfolio = results_df.iloc[max_sharpe_idx]
        self.min_vol_portfolio = results_df.iloc[min_vol_idx]

        print(f"\n✓ Generated {len(results_df):,} portfolios")

        print("\n" + "="*80)
        print("MAX SHARPE PORTFOLIO:")
        print("="*80)
        print(f"  Return: {self.max_sharpe_portfolio['returns']:.2%}")
        print(f"  Volatility: {self.max_sharpe_portfolio['volatility']:.2%}")
        print(f"  Sharpe Ratio: {self.max_sharpe_portfolio['sharpe']:.4f}")
        print("  Weights:")
        for asset in self.assets:
            weight = self.max_sharpe_portfolio[f'weight_{asset}']
            print(f"    {asset.upper():15s}: {weight:.2%}")

        print("\n" + "="*80)
        print("MINIMUM VOLATILITY PORTFOLIO:")
        print("="*80)
        print(f"  Return: {self.min_vol_portfolio['returns']:.2%}")
        print(f"  Volatility: {self.min_vol_portfolio['volatility']:.2%}")
        print(f"  Sharpe Ratio: {self.min_vol_portfolio['sharpe']:.4f}")
        print("  Weights:")
        for asset in self.assets:
            weight = self.min_vol_portfolio[f'weight_{asset}']
            print(f"    {asset.upper():15s}: {weight:.2%}")

        self.results['monte_carlo'] = results_df

        return results_df

    def optimize_sharpe(self):
        """
        Analytical optimization to maximize Sharpe ratio
        """
        def neg_sharpe(weights):
            ret, vol, sharpe = self.portfolio_stats(weights)
            return -sharpe

        # Constraints: weights sum to 1
        constraints = {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}

        # Bounds: 0 <= weight <= 1
        bounds = tuple((0, 1) for _ in range(self.n_assets))

        # Initial guess: equal weights
        init_guess = np.array([1/self.n_assets] * self.n_assets)

        # Optimize
        result = minimize(
            neg_sharpe,
            init_guess,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )

        optimal_weights = result.x
        opt_ret, opt_vol, opt_sharpe = self.portfolio_stats(optimal_weights)

        self.optimal_sharpe_weights = optimal_weights
        self.optimal_sharpe_stats = {
            'return': opt_ret,
            'volatility': opt_vol,
            'sharpe': opt_sharpe
        }

        print("\n" + "="*80)
        print("ANALYTICAL MAX SHARPE PORTFOLIO:")
        print("="*80)
        print(f"  Return: {opt_ret:.2%}")
        print(f"  Volatility: {opt_vol:.2%}")
        print(f"  Sharpe Ratio: {opt_sharpe:.4f}")
        print("  Weights:")
        for i, asset in enumerate(self.assets):
            print(f"    {asset.upper():15s}: {optimal_weights[i]:.2%}")

        return optimal_weights

    def optimize_min_variance(self):
        """
        Analytical optimization to minimize variance
        """
        def portfolio_variance(weights):
            return np.dot(weights.T, np.dot(self.cov_matrix, weights))

        constraints = {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}
        bounds = tuple((0, 1) for _ in range(self.n_assets))
        init_guess = np.array([1/self.n_assets] * self.n_assets)

        result = minimize(
            portfolio_variance,
            init_guess,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )

        optimal_weights = result.x
        opt_ret, opt_vol, opt_sharpe = self.portfolio_stats(optimal_weights)

        self.optimal_minvol_weights = optimal_weights
        self.optimal_minvol_stats = {
            'return': opt_ret,
            'volatility': opt_vol,
            'sharpe': opt_sharpe
        }

        return optimal_weights

    def generate_efficient_frontier(self, n_points=50):
        """
        Generate efficient frontier

        Parameters:
        -----------
        n_points : int
            Number of points on the frontier
        """
        utils.print_section_header("EFFICIENT FRONTIER GENERATION")

        # Get range of target returns
        min_ret = self.annual_returns.min()
        max_ret = self.annual_returns.max()
        target_returns = np.linspace(min_ret, max_ret, n_points)

        frontier_vols = []
        frontier_rets = []
        frontier_weights = []

        for target_ret in target_returns:
            def portfolio_variance(weights):
                return np.dot(weights.T, np.dot(self.cov_matrix, weights))

            constraints = [
                {'type': 'eq', 'fun': lambda x: np.sum(x) - 1},  # Sum to 1
                {'type': 'eq', 'fun': lambda x: np.sum(self.annual_returns * x) - target_ret}  # Target return
            ]

            bounds = tuple((0, 1) for _ in range(self.n_assets))
            init_guess = np.array([1/self.n_assets] * self.n_assets)

            result = minimize(
                portfolio_variance,
                init_guess,
                method='SLSQP',
                bounds=bounds,
                constraints=constraints,
                options={'maxiter': 1000}
            )

            if result.success:
                weights = result.x
                ret, vol, sharpe = self.portfolio_stats(weights)
                frontier_vols.append(vol)
                frontier_rets.append(ret)
                frontier_weights.append(weights)

        self.frontier = pd.DataFrame({
            'return': frontier_rets,
            'volatility': frontier_vols,
        })

        print(f"✓ Generated efficient frontier with {len(frontier_rets)} points")
        print(f"  Volatility range: {min(frontier_vols):.2%} to {max(frontier_vols):.2%}")
        print(f"  Return range: {min(frontier_rets):.2%} to {max(frontier_rets):.2%}")

        self.results['efficient_frontier'] = self.frontier

        return self.frontier

    def plot_efficient_frontier(self, show_mc=True):
        """
        Plot efficient frontier with Monte Carlo results
        Professional visualization matching academic standards
        """
        fig, ax = plt.subplots(figsize=(12, 8))

        # Set white background
        ax.set_facecolor('white')
        fig.patch.set_facecolor('white')

        # Plot Monte Carlo simulations as background cloud
        if show_mc and hasattr(self, 'mc_results'):
            # Use blue gradient for scatter points
            scatter = ax.scatter(
                self.mc_results['volatility'],
                self.mc_results['returns'],
                c='#6CA6CD',  # Steel blue
                alpha=0.15,
                s=8,
                edgecolors='none',
                label='Random Portfolios'
            )

        # Plot efficient frontier as prominent red line
        if hasattr(self, 'frontier'):
            ax.plot(
                self.frontier['volatility'],
                self.frontier['return'],
                color='red',
                linewidth=2.5,
                label='Efficient Frontier',
                zorder=3
            )

        # Plot individual assets as RED dots with labels
        for asset in self.assets:
            ret = self.annual_returns[asset]
            vol = np.sqrt(self.cov_matrix.loc[asset, asset])

            ax.scatter(vol, ret,
                      marker='o',
                      s=150,
                      c='red',
                      edgecolors='darkred',
                      linewidth=1.5,
                      zorder=5)

            # Add text label
            ax.annotate(asset.upper(),
                       xy=(vol, ret),
                       xytext=(5, 5),
                       textcoords='offset points',
                       fontsize=10,
                       fontweight='bold',
                       color='darkred')

        # Plot max Sharpe portfolio (optional - star marker)
        if hasattr(self, 'max_sharpe_portfolio'):
            ax.scatter(
                self.max_sharpe_portfolio['volatility'],
                self.max_sharpe_portfolio['returns'],
                marker='*',
                s=400,
                c='gold',
                edgecolors='black',
                linewidth=1.5,
                label='Max Sharpe',
                zorder=6
            )

        ax.set_xlabel('Volatility', fontsize=13, fontweight='bold')
        ax.set_ylabel('Return', fontsize=13, fontweight='bold')
        ax.set_title(f'Efficient Frontier', fontsize=15, fontweight='bold', pad=20)

        # Format axes as percentages
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.1%}'))
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.1%}'))

        # Clean grid
        ax.grid(True, alpha=0.2, linestyle='-', linewidth=0.5)
        ax.legend(loc='upper left', fontsize=10, framealpha=0.9)

        # Remove top and right spines for cleaner look
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()

        # Save
        filepath = os.path.join(config.FIGURE_DIR, 'efficient_frontier.png')
        fig.savefig(filepath, dpi=config.FIGURE_DPI, bbox_inches='tight')
        print(f"\n✓ Saved: {filepath}")

        return fig

    def plot_allocation_pie(self):
        """Plot allocation pie charts for optimal portfolios"""
        fig, axes = plt.subplots(1, 2, figsize=config.FIGURE_SIZES['wide'])

        # Max Sharpe allocation
        if hasattr(self, 'max_sharpe_portfolio'):
            weights = [self.max_sharpe_portfolio[f'weight_{asset}'] for asset in self.assets]
            colors = [config.COLORS.get(asset, 'gray') for asset in self.assets]

            axes[0].pie(weights, labels=[a.upper() for a in self.assets],
                       autopct='%1.1f%%', colors=colors, startangle=90,
                       textprops={'fontsize': 12, 'fontweight': 'bold'})
            axes[0].set_title(f'Max Sharpe Portfolio\n(Sharpe={self.max_sharpe_portfolio["sharpe"]:.3f})',
                            fontsize=12, fontweight='bold')

        # Min Vol allocation
        if hasattr(self, 'min_vol_portfolio'):
            weights = [self.min_vol_portfolio[f'weight_{asset}'] for asset in self.assets]
            colors = [config.COLORS.get(asset, 'gray') for asset in self.assets]

            axes[1].pie(weights, labels=[a.upper() for a in self.assets],
                       autopct='%1.1f%%', colors=colors, startangle=90,
                       textprops={'fontsize': 12, 'fontweight': 'bold'})
            axes[1].set_title(f'Min Volatility Portfolio\n(Vol={self.min_vol_portfolio["volatility"]:.1%})',
                            fontsize=12, fontweight='bold')

        plt.tight_layout()

        # Save
        filepath = os.path.join(config.FIGURE_DIR, 'optimal_allocations.png')
        fig.savefig(filepath, dpi=config.FIGURE_DPI, bbox_inches='tight')
        print(f"✓ Saved: {filepath}")

        return fig

    def save_results(self):
        """Save optimization results to CSV"""
        # Save Monte Carlo results
        if 'monte_carlo' in self.results:
            filepath = os.path.join(config.TABLE_DIR, 'monte_carlo_portfolios.csv')
            self.mc_results.to_csv(filepath, index=False)
            print(f"✓ Saved Monte Carlo results: {filepath}")

        # Save efficient frontier
        if 'efficient_frontier' in self.results:
            filepath = os.path.join(config.TABLE_DIR, 'efficient_frontier.csv')
            self.frontier.to_csv(filepath, index=False)
            print(f"✓ Saved efficient frontier: {filepath}")

        # Save optimal portfolios
        optimal_portfolios = []

        if hasattr(self, 'max_sharpe_portfolio'):
            row = {'Type': 'Max Sharpe'}
            row.update({f'{asset}_weight': self.max_sharpe_portfolio[f'weight_{asset}']
                       for asset in self.assets})
            row['Return'] = self.max_sharpe_portfolio['returns']
            row['Volatility'] = self.max_sharpe_portfolio['volatility']
            row['Sharpe'] = self.max_sharpe_portfolio['sharpe']
            optimal_portfolios.append(row)

        if hasattr(self, 'min_vol_portfolio'):
            row = {'Type': 'Min Volatility'}
            row.update({f'{asset}_weight': self.min_vol_portfolio[f'weight_{asset}']
                       for asset in self.assets})
            row['Return'] = self.min_vol_portfolio['returns']
            row['Volatility'] = self.min_vol_portfolio['volatility']
            row['Sharpe'] = self.min_vol_portfolio['sharpe']
            optimal_portfolios.append(row)

        if optimal_portfolios:
            df = pd.DataFrame(optimal_portfolios)
            filepath = os.path.join(config.TABLE_DIR, 'optimal_portfolios.csv')
            df.to_csv(filepath, index=False)
            print(f"✓ Saved optimal portfolios: {filepath}")

    def run_full_optimization(self, n_portfolios=10000):
        """Run complete optimization analysis"""
        self.monte_carlo_simulation(n_portfolios)
        self.optimize_sharpe()
        self.optimize_min_variance()
        self.generate_efficient_frontier()
        self.plot_efficient_frontier()
        self.plot_allocation_pie()
        self.save_results()

        return self.results


def main():
    """Standalone execution"""
    from data.download import DataDownloader

    downloader = DataDownloader()
    if not downloader.load_data():
        print("No data found. Run data download first.")
        return

    # Optimize Bitcoin-Gold portfolio
    optimizer = PortfolioOptimizer(
        downloader.returns,
        assets=['bitcoin', 'gold'],
        risk_free_rate=config.RISK_FREE_RATE
    )

    results = optimizer.run_full_optimization(n_portfolios=10000)

    return optimizer, results


if __name__ == "__main__":
    optimizer, results = main()
