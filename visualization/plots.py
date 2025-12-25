"""
Visualization Module
Generates all professional charts and plots
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import utils

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


class Visualizer:
    """Create professional visualizations"""

    def __init__(self, prices, returns):
        self.prices = prices
        self.returns = returns

    def plot_price_comparison(self, normalize=True, log_scale=False):
        """Plot price comparison (normalized or log)"""
        fig, ax = plt.subplots(figsize=config.FIGURE_SIZES['double'])

        if normalize:
            # Normalize to 100
            plot_data = (self.prices / self.prices.iloc[0]) * 100
            ylabel = 'Normalized Price (Base=100)'
            title = 'Normalized Price Comparison'
        else:
            plot_data = self.prices
            ylabel = 'Price'
            title = 'Price Comparison'

        for col in plot_data.columns:
            color = config.COLORS.get(col, None)
            ax.plot(plot_data.index, plot_data[col], label=col.upper(), color=color, linewidth=1.5)

        if log_scale:
            ax.set_yscale('log')
            title += ' (Log Scale)'

        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        return fig

    def plot_returns_distribution(self):
        """Plot returns distribution with histograms and KDE"""
        assets = ['bitcoin', 'gold', 'sp500']
        available = [a for a in assets if a in self.returns.columns]

        fig, axes = plt.subplots(len(available), 2, figsize=config.FIGURE_SIZES['grid_3x2'])
        if len(available) == 1:
            axes = axes.reshape(1, -1)

        for i, asset in enumerate(available):
            ret = self.returns[asset].dropna()
            color = config.COLORS.get(asset, 'blue')

            # Histogram
            axes[i, 0].hist(ret, bins=100, alpha=0.7, color=color, edgecolor='black', density=True)
            axes[i, 0].axvline(ret.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean={ret.mean():.4f}')
            axes[i, 0].axvline(ret.median(), color='green', linestyle='--', linewidth=2, label=f'Median={ret.median():.4f}')
            axes[i, 0].set_title(f'{asset.upper()} Returns Distribution', fontweight='bold')
            axes[i, 0].set_xlabel('Daily Return')
            axes[i, 0].set_ylabel('Density')
            axes[i, 0].legend()
            axes[i, 0].grid(True, alpha=0.3)

            # QQ plot
            from scipy import stats
            stats.probplot(ret, dist="norm", plot=axes[i, 1])
            axes[i, 1].set_title(f'{asset.upper()} Q-Q Plot', fontweight='bold')
            axes[i, 1].grid(True, alpha=0.3)

        plt.tight_layout()
        return fig

    def plot_cumulative_returns(self):
        """Plot cumulative returns"""
        fig, ax = plt.subplots(figsize=config.FIGURE_SIZES['double'])

        cumulative = (1 + self.returns).cumprod()

        for col in cumulative.columns:
            color = config.COLORS.get(col, None)
            ax.plot(cumulative.index, cumulative[col], label=col.upper(), color=color, linewidth=1.5)

        ax.set_yscale('log')  # 设置y轴为对数刻度
        ax.set_title('Cumulative Returns (Log Scale)', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Cumulative Return (1 = 100%) - Log Scale', fontsize=12)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3, which='both')  # 同时显示主网格和次网格
        ax.axhline(y=1, color='black', linestyle='-', alpha=0.3)

        plt.tight_layout()
        return fig

    def plot_drawdowns(self):
        """Plot drawdown curves"""
        fig, ax = plt.subplots(figsize=config.FIGURE_SIZES['double'])

        for col in self.returns.columns:
            dd = utils.drawdown_series(self.returns[col])
            color = config.COLORS.get(col, None)
            ax.fill_between(dd.index, dd, 0, alpha=0.3, color=color)
            ax.plot(dd.index, dd, label=col.upper(), color=color, linewidth=1.5)

        ax.set_title('Drawdown Analysis', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Drawdown', fontsize=12)
        ax.legend(loc='lower right', fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.axhline(y=-0.1, color='red', linestyle='--', alpha=0.5, label='-10%')
        ax.axhline(y=-0.2, color='darkred', linestyle='--', alpha=0.5, label='-20%')

        plt.tight_layout()
        return fig

    def plot_rolling_volatility(self, window=30):
        """Plot rolling volatility"""
        fig, ax = plt.subplots(figsize=config.FIGURE_SIZES['double'])

        for col in self.returns.columns:
            vol = self.returns[col].rolling(window).std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
            color = config.COLORS.get(col, None)
            ax.plot(vol.index, vol, label=col.upper(), color=color, linewidth=1.5)

        ax.set_title(f'{window}-Day Rolling Volatility (Annualized)', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Volatility', fontsize=12)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        return fig

    def plot_rolling_correlation(self, asset1='bitcoin', asset2='gold', windows=[30, 90, 180]):
        """Plot rolling correlation between two assets"""
        fig, ax = plt.subplots(figsize=config.FIGURE_SIZES['double'])

        if asset1 not in self.returns.columns or asset2 not in self.returns.columns:
            print(f"Assets not found: {asset1}, {asset2}")
            return None

        for window in windows:
            corr = self.returns[asset1].rolling(window).corr(self.returns[asset2])
            ax.plot(corr.index, corr, label=f'{window}d', linewidth=1.5)

        ax.set_title(f'Rolling Correlation: {asset1.upper()} vs {asset2.upper()}', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Correlation', fontsize=12)
        ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax.axhline(y=0.5, color='gray', linestyle='--', alpha=0.3)
        ax.axhline(y=-0.5, color='gray', linestyle='--', alpha=0.3)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        return fig

    def plot_correlation_heatmap(self):
        """Plot correlation heatmap"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=config.FIGURE_SIZES['wide'])

        # Price correlation
        price_corr = self.prices.corr()
        sns.heatmap(price_corr, annot=True, fmt='.3f', cmap='coolwarm', center=0,
                    vmin=-1, vmax=1, ax=ax1, square=True, cbar_kws={'label': 'Correlation'})
        ax1.set_title('Price Correlation Matrix', fontsize=12, fontweight='bold')

        # Returns correlation
        returns_corr = self.returns.corr()
        sns.heatmap(returns_corr, annot=True, fmt='.3f', cmap='coolwarm', center=0,
                    vmin=-1, vmax=1, ax=ax2, square=True, cbar_kws={'label': 'Correlation'})
        ax2.set_title('Returns Correlation Matrix', fontsize=12, fontweight='bold')

        plt.tight_layout()
        return fig

    def plot_scatter_matrix(self):
        """Plot scatter matrix of returns"""
        assets = ['bitcoin', 'gold', 'sp500']
        available = [a for a in assets if a in self.returns.columns]

        data = self.returns[available]

        fig = plt.figure(figsize=config.FIGURE_SIZES['grid_3x2'])
        axes = pd.plotting.scatter_matrix(data, alpha=0.5, figsize=config.FIGURE_SIZES['grid_3x2'],
                                          diagonal='kde', grid=True)

        for ax in axes.flatten():
            ax.xaxis.label.set_rotation(45)
            ax.yaxis.label.set_rotation(45)
            ax.xaxis.label.set_ha('right')

        plt.suptitle('Returns Scatter Matrix', fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()

        return fig

    def plot_risk_return_scatter(self, annotate=True):
        """Plot risk-return scatter"""
        fig, ax = plt.subplots(figsize=config.FIGURE_SIZES['single'])

        metrics = {}
        for col in self.returns.columns:
            ret = self.returns[col].dropna()
            ann_ret = utils.annualized_return(ret, config.TRADING_DAYS_PER_YEAR)
            ann_vol = utils.annualized_volatility(ret, config.TRADING_DAYS_PER_YEAR)
            metrics[col] = (ann_vol, ann_ret)

        for asset, (vol, ret) in metrics.items():
            color = config.COLORS.get(asset, 'blue')
            ax.scatter(vol, ret, s=200, alpha=0.6, color=color, edgecolors='black', linewidth=2)

            if annotate:
                ax.annotate(asset.upper(), (vol, ret), fontsize=10, fontweight='bold',
                           xytext=(5, 5), textcoords='offset points')

        ax.set_title('Risk-Return Profile', fontsize=14, fontweight='bold')
        ax.set_xlabel('Annualized Volatility', fontsize=12)
        ax.set_ylabel('Annualized Return', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)

        plt.tight_layout()
        return fig

    def save_all_plots(self):
        """Generate and save all standard plots"""
        utils.print_section_header("GENERATING VISUALIZATIONS")

        plots = {
            'price_normalized': self.plot_price_comparison(normalize=True),
            'price_log': self.plot_price_comparison(normalize=True, log_scale=True),
            'returns_distribution': self.plot_returns_distribution(),
            'cumulative_returns': self.plot_cumulative_returns(),
            'drawdowns': self.plot_drawdowns(),
            'rolling_volatility': self.plot_rolling_volatility(window=30),
            'rolling_correlation_btc_gold': self.plot_rolling_correlation('bitcoin', 'gold'),
            'correlation_heatmap': self.plot_correlation_heatmap(),
            'scatter_matrix': self.plot_scatter_matrix(),
            'risk_return': self.plot_risk_return_scatter(),
        }

        for name, fig in plots.items():
            if fig is not None:
                filepath = os.path.join(config.FIGURE_DIR, f'{name}.png')
                fig.savefig(filepath, dpi=config.FIGURE_DPI, bbox_inches='tight')
                print(f"✓ Saved: {name}.png")
                plt.close(fig)

        print(f"\n✓ All visualizations saved to: {config.FIGURE_DIR}")


def main():
    """Standalone execution"""
    from data.download import DataDownloader

    downloader = DataDownloader()
    if not downloader.load_data():
        print("No data found. Run data download first.")
        return

    visualizer = Visualizer(downloader.prices, downloader.returns)
    visualizer.save_all_plots()

    return visualizer


if __name__ == "__main__":
    visualizer = main()
