"""
专业投资组合模拟与有效前沿可视化
Professional Portfolio Simulation & Efficient Frontier Visualization

功能特性:
- 蒙特卡洛模拟 (50,000+ 样本)
- 有效前沿生成 (基于二次优化)
- 资本配置线 (CAL)
- 效用无差异曲线 (Utility Indifference Curves)
- 1x2 子图布局对比分析
- 演示级可视化 (300 DPI)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.optimize import minimize
from matplotlib.ticker import PercentFormatter
import os
import sys

# 添加项目根路径 (上一级目录)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class ProfessionalPortfolioSimulator:
    """
    专业投资组合模拟器
    Professional Portfolio Simulator with Advanced Visualization
    """

    def __init__(self, returns, assets, risk_free_rate=None):
        """
        初始化模拟器

        Parameters:
        -----------
        returns : pd.DataFrame
            资产日收益率数据
        assets : list
            资产名称列表
        risk_free_rate : float
            年化无风险利率 (默认使用config中的设置)
        """
        self.returns = returns[assets].dropna()
        self.assets = assets
        self.n_assets = len(assets)
        self.rf = risk_free_rate if risk_free_rate is not None else config.RISK_FREE_RATE

        # 计算年化统计量
        self.mean_returns = self.returns.mean() * config.TRADING_DAYS_PER_YEAR
        self.cov_matrix = self.returns.cov() * config.TRADING_DAYS_PER_YEAR

        # 存储结果
        self.mc_results = None
        self.efficient_frontier = None
        self.max_sharpe_portfolio = None
        self.min_vol_portfolio = None

    def portfolio_performance(self, weights):
        """
        计算投资组合表现

        Returns:
        --------
        returns : float
            年化收益率
        volatility : float
            年化波动率
        sharpe : float
            夏普比率
        """
        weights = np.array(weights)
        returns = np.sum(self.mean_returns * weights)
        volatility = np.sqrt(np.dot(weights.T, np.dot(self.cov_matrix, weights)))
        sharpe = (returns - self.rf) / volatility if volatility > 0 else 0
        return returns, volatility, sharpe

    def monte_carlo_simulation(self, n_simulations=None):
        """
        蒙特卡洛模拟生成随机投资组合

        Parameters:
        -----------
        n_simulations : int
            模拟次数 (默认使用config中的设置)
        """
        if n_simulations is None:
            n_simulations = config.MONTE_CARLO_SIMULATIONS

        print(f"\n{'='*80}")
        print(f"蒙特卡洛投资组合模拟")
        print(f"{'='*80}")
        print(f"资产数量: {self.n_assets}")
        print(f"资产列表: {', '.join([a.upper() for a in self.assets])}")
        print(f"模拟次数: {n_simulations:,}")

        np.random.seed(config.RANDOM_SEED)

        results = {
            'returns': np.zeros(n_simulations),
            'volatility': np.zeros(n_simulations),
            'sharpe': np.zeros(n_simulations),
        }

        # 存储权重
        weights_record = np.zeros((n_simulations, self.n_assets))

        for i in range(n_simulations):
            # 生成随机权重 (Dirichlet分布保证和为1)
            weights = np.random.dirichlet(np.ones(self.n_assets))
            weights_record[i, :] = weights

            # 计算组合表现
            ret, vol, sharpe = self.portfolio_performance(weights)
            results['returns'][i] = ret
            results['volatility'][i] = vol
            results['sharpe'][i] = sharpe

        # 转换为DataFrame
        self.mc_results = pd.DataFrame(results)
        for i, asset in enumerate(self.assets):
            self.mc_results[f'weight_{asset}'] = weights_record[:, i]

        # 找到特殊组合
        max_sharpe_idx = self.mc_results['sharpe'].idxmax()
        min_vol_idx = self.mc_results['volatility'].idxmin()

        self.max_sharpe_portfolio = self.mc_results.iloc[max_sharpe_idx]
        self.min_vol_portfolio = self.mc_results.iloc[min_vol_idx]

        print(f"\n✓ 完成 {n_simulations:,} 次模拟")
        print(f"\n最大夏普比率组合:")
        print(f"  收益率: {self.max_sharpe_portfolio['returns']:.2%}")
        print(f"  波动率: {self.max_sharpe_portfolio['volatility']:.2%}")
        print(f"  夏普比率: {self.max_sharpe_portfolio['sharpe']:.4f}")
        for asset in self.assets:
            print(f"  {asset.upper()}: {self.max_sharpe_portfolio[f'weight_{asset}']:.2%}")

        return self.mc_results

    def optimize_portfolio(self, target_return=None):
        """
        优化投资组合 (最小化波动率)

        Parameters:
        -----------
        target_return : float
            目标收益率 (如果为None则优化夏普比率)
        """
        def neg_sharpe(weights):
            ret, vol, sharpe = self.portfolio_performance(weights)
            return -sharpe

        def portfolio_volatility(weights):
            _, vol, _ = self.portfolio_performance(weights)
            return vol

        def portfolio_return(weights):
            ret, _, _ = self.portfolio_performance(weights)
            return ret

        # 约束条件
        constraints = [{'type': 'eq', 'fun': lambda x: np.sum(x) - 1}]  # 权重和为1

        if target_return is not None:
            constraints.append({
                'type': 'eq',
                'fun': lambda x: portfolio_return(x) - target_return
            })

        # 边界条件
        bounds = tuple((config.PORTFOLIO_CONSTRAINTS['min_weight'],
                       config.PORTFOLIO_CONSTRAINTS['max_weight'])
                      for _ in range(self.n_assets))

        # 初始猜测 (等权重)
        init_guess = np.array([1/self.n_assets] * self.n_assets)

        # 优化
        if target_return is None:
            # 优化夏普比率
            result = minimize(neg_sharpe, init_guess, method='SLSQP',
                            bounds=bounds, constraints=constraints)
        else:
            # 优化波动率
            result = minimize(portfolio_volatility, init_guess, method='SLSQP',
                            bounds=bounds, constraints=constraints)

        return result.x if result.success else None

    def generate_efficient_frontier(self, n_points=None):
        """
        生成有效前沿

        Parameters:
        -----------
        n_points : int
            前沿点数 (默认使用config中的设置)
        """
        if n_points is None:
            n_points = config.EFFICIENT_FRONTIER_POINTS

        print(f"\n{'='*80}")
        print(f"生成有效前沿")
        print(f"{'='*80}")

        # 确定收益率范围
        min_ret = self.mean_returns.min()
        max_ret = self.mean_returns.max()
        target_returns = np.linspace(min_ret, max_ret, n_points)

        frontier_vols = []
        frontier_rets = []
        frontier_sharpes = []

        for target_ret in target_returns:
            weights = self.optimize_portfolio(target_return=target_ret)
            if weights is not None:
                ret, vol, sharpe = self.portfolio_performance(weights)
                frontier_vols.append(vol)
                frontier_rets.append(ret)
                frontier_sharpes.append(sharpe)

        self.efficient_frontier = pd.DataFrame({
            'return': frontier_rets,
            'volatility': frontier_vols,
            'sharpe': frontier_sharpes
        })

        print(f"✓ 生成 {len(frontier_rets)} 个有效前沿点")
        print(f"  收益率范围: {min(frontier_rets):.2%} - {max(frontier_rets):.2%}")
        print(f"  波动率范围: {min(frontier_vols):.2%} - {max(frontier_vols):.2%}")

        return self.efficient_frontier

    def calculate_utility(self, returns, volatility, risk_aversion):
        """
        计算效用值
        U = E(R) - 0.5 * A * σ²

        Parameters:
        -----------
        returns : float or array
            期望收益率
        volatility : float or array
            波动率
        risk_aversion : float
            风险厌恶系数 A
        """
        return returns - 0.5 * risk_aversion * (volatility ** 2)

    def generate_indifference_curves(self, risk_aversion, utility_levels=None):
        """
        生成效用无差异曲线

        Parameters:
        -----------
        risk_aversion : float
            风险厌恶系数
        utility_levels : list
            效用水平列表 (如果为None则自动生成)
        """
        if utility_levels is None:
            # 基于有效前沿自动生成效用水平
            if self.efficient_frontier is not None:
                min_util = self.calculate_utility(
                    self.efficient_frontier['return'].min(),
                    self.efficient_frontier['volatility'].min(),
                    risk_aversion
                )
                max_util = self.calculate_utility(
                    self.efficient_frontier['return'].max(),
                    self.efficient_frontier['volatility'].min(),
                    risk_aversion
                )
                utility_levels = np.linspace(min_util, max_util, 5)

        curves = []
        vol_range = np.linspace(0.01, 0.6, 200)

        for U in utility_levels:
            # 从效用函数反解: R = U + 0.5 * A * σ²
            returns = U + 0.5 * risk_aversion * (vol_range ** 2)
            curves.append({
                'volatility': vol_range,
                'return': returns,
                'utility': U,
                'risk_aversion': risk_aversion
            })

        return curves

    def plot_professional_frontier(self, ax, show_mc=True, show_cal=True,
                                   show_utility=False, risk_aversion=None):
        """
        在给定的Axes上绘制专业有效前沿

        Parameters:
        -----------
        ax : matplotlib.axes.Axes
            绘图坐标轴
        show_mc : bool
            是否显示蒙特卡洛散点
        show_cal : bool
            是否显示资本配置线
        show_utility : bool
            是否显示效用无差异曲线
        risk_aversion : float
            风险厌恶系数 (用于效用曲线)
        """
        # 1. 蒙特卡洛散点云 (背景层)
        if show_mc and self.mc_results is not None:
            ax.scatter(
                self.mc_results['volatility'],
                self.mc_results['returns'],
                c='#6495ED',  # Cornflower Blue
                alpha=0.08,   # 低透明度
                s=5,          # 小点
                edgecolors='none',
                label='Monte Carlo Simulations',
                zorder=1
            )

        # 2. 有效前沿曲线 (主要元素)
        if self.efficient_frontier is not None:
            ax.plot(
                self.efficient_frontier['volatility'],
                self.efficient_frontier['return'],
                color='#DC143C',  # Crimson Red
                linewidth=3,
                label='Efficient Frontier',
                zorder=3
            )

        # 3. 个别资产点
        for asset in self.assets:
            ret = self.mean_returns[asset]
            vol = np.sqrt(self.cov_matrix.loc[asset, asset])

            # 不同资产用不同颜色
            color = config.COLORS.get(asset, '#333333')

            ax.scatter(vol, ret,
                      marker='D',  # 菱形
                      s=200,
                      c=color,
                      edgecolors='black',
                      linewidth=2,
                      zorder=5,
                      label=asset.upper())

            # 添加标签
            ax.annotate(asset.upper(),
                       xy=(vol, ret),
                       xytext=(8, 8),
                       textcoords='offset points',
                       fontsize=10,
                       fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.3',
                                facecolor=color,
                                alpha=0.3,
                                edgecolor='none'))

        # 4. 最大夏普比率组合 (切点组合) - 使用专业圆点标记
        if self.max_sharpe_portfolio is not None:
            ax.scatter(
                self.max_sharpe_portfolio['volatility'],
                self.max_sharpe_portfolio['returns'],
                marker='o',  # 圆点
                s=250,
                c='#00CED1',  # Dark Turquoise 深青色 (区别于其他资产)
                edgecolors='#008B8B',  # Dark Cyan 深青边框
                linewidth=2.5,
                label=f'Max Sharpe (SR={self.max_sharpe_portfolio["sharpe"]:.2f})',
                zorder=6
            )

            # 添加简洁的坐标注释
            ax.annotate(
                f'SR={self.max_sharpe_portfolio["sharpe"]:.2f}',
                xy=(self.max_sharpe_portfolio['volatility'],
                    self.max_sharpe_portfolio['returns']),
                xytext=(10, 10),
                textcoords='offset points',
                fontsize=9,
                fontweight='bold',
                color='#008B8B',
                bbox=dict(boxstyle='round,pad=0.4',
                         facecolor='white',
                         alpha=0.9,
                         edgecolor='#008B8B',
                         linewidth=1.5)
            )

        # 5. 无风险利率点
        if show_cal:
            ax.scatter(0, self.rf,
                      marker='o',
                      s=150,
                      c='#32CD32',  # 绿色
                      edgecolors='darkgreen',
                      linewidth=2,
                      label=f'Risk-Free Rate ({self.rf:.1%})',
                      zorder=5)

        # 6. 资本配置线 CAL (连接无风险资产和切点组合)
        if show_cal and self.max_sharpe_portfolio is not None:
            # CAL的斜率就是夏普比率
            sharpe = self.max_sharpe_portfolio['sharpe']

            # 生成CAL线
            vol_range = np.linspace(0, 0.7, 100)
            cal_returns = self.rf + sharpe * vol_range

            ax.plot(vol_range, cal_returns,
                   color='#32CD32',  # 绿色
                   linestyle='--',
                   linewidth=2.5,
                   label='Capital Allocation Line (CAL)',
                   zorder=2)

        # 7. 效用无差异曲线 (可选)
        if show_utility and risk_aversion is not None:
            curves = self.generate_indifference_curves(risk_aversion)

            for i, curve in enumerate(curves):
                if i == 0 or i == len(curves) - 1:  # 只显示首尾两条
                    ax.plot(
                        curve['volatility'],
                        curve['return'],
                        color='purple',
                        linestyle=':',
                        linewidth=1.5,
                        alpha=0.6,
                        zorder=0
                    )

            # 找到CAL与最高效用曲线的切点 (即最优组合)
            # 这个点就是max_sharpe_portfolio
            if len(curves) > 0:
                ax.text(
                    0.98, 0.02,
                    f'Utility Curves (A={risk_aversion})',
                    transform=ax.transAxes,
                    fontsize=9,
                    verticalalignment='bottom',
                    horizontalalignment='right',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5)
                )

        return ax

    def format_axes(self, ax, title):
        """
        格式化坐标轴 (专业风格)

        Parameters:
        -----------
        ax : matplotlib.axes.Axes
            坐标轴对象
        title : str
            子图标题
        """
        # 标题
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)

        # 坐标轴标签
        ax.set_xlabel('Volatility (Annualized)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Return (Annualized)', fontsize=12, fontweight='bold')

        # 百分比格式化
        ax.xaxis.set_major_formatter(PercentFormatter(1.0))
        ax.yaxis.set_major_formatter(PercentFormatter(1.0))

        # 网格
        ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)

        # 图例 (紧凑型, 放在最佳位置)
        ax.legend(loc='upper left',
                 fontsize=8,
                 framealpha=0.95,
                 edgecolor='gray',
                 fancybox=True,
                 shadow=True)

        # 设置合理的坐标轴范围
        ax.set_xlim(left=0)

        return ax

    def create_weight_table(self, ax, weights, stats, x_pos=0.5, y_pos=-0.36):
        """
        在子图下方创建权重表格（与图表保持适当间距）

        Parameters:
        -----------
        ax : matplotlib.axes.Axes
            坐标轴对象
        weights : dict
            资产权重字典
        stats : dict
            统计指标字典 (return, volatility, sharpe)
        x_pos, y_pos : float
            表格位置 (相对于axes，负值越大表格越往下)
        """
        # 准备表格数据
        table_data = []
        for asset in self.assets:
            weight = weights.get(f'weight_{asset}', weights.get(asset, 0))
            # 简化资产名称显示
            asset_name = asset.upper().replace('_', ' ')[:10]  # 限制长度
            table_data.append([asset_name, f'{weight:.1%}'])

        # 添加分隔行
        table_data.append(['---', '---'])

        # 添加统计行
        table_data.append(['Return', f'{stats["return"]:.1%}'])
        table_data.append(['Vol', f'{stats["volatility"]:.1%}'])
        table_data.append(['Sharpe', f'{stats["sharpe"]:.2f}'])

        # 创建表格 - 恢复原始尺寸
        table = ax.table(
            cellText=table_data,
            colLabels=['Asset', 'Weight'],
            loc='bottom',
            bbox=[x_pos - 0.22, y_pos, 0.33, 0.30],  # 恢复原始宽高
            cellLoc='center'
        )

        # 美化表格 - 增大行高
        table.auto_set_font_size(False)
        table.set_fontsize(9)  # 字体大小
        table.scale(1, 2.8)  # 增大行高

        # 表头和单元格样式
        for (i, j), cell in table.get_celld().items():
            cell.set_edgecolor('#CCCCCC')  # 浅灰色边框
            cell.set_linewidth(0.5)

            if i == 0:  # 表头
                cell.set_text_props(weight='bold', color='white', fontsize=10)
                cell.set_facecolor('#4472C4')
                cell.set_height(0.08)
            elif i == len(self.assets) + 1:  # 分隔行
                cell.set_facecolor('#E7E6E6')
                cell.set_height(0.04)
                cell.set_text_props(fontsize=7)
            else:
                if j == 0:  # 第一列
                    cell.set_text_props(weight='bold', fontsize=9)
                else:  # 第二列
                    cell.set_text_props(fontsize=9)

                # 交替行颜色
                if i <= len(self.assets):
                    cell.set_facecolor('#F8F9FA' if i % 2 == 0 else 'white')
                else:  # 统计指标行
                    cell.set_facecolor('#E8F4F8')

        return table

    def plot_dual_comparison(self, save_path=None):
        """
        绘制1x2双子图对比 (3资产 vs 4资产)

        Parameters:
        -----------
        save_path : str
            保存路径 (如果为None则使用默认路径)

        Returns:
        --------
        fig : matplotlib.figure.Figure
            图形对象
        """
        # 设置Seaborn样式
        sns.set_style(config.SEABORN_STYLE)
        sns.set_context(config.SEABORN_CONTEXT)

        # 创建1x2子图 - 略微缩短高度
        fig, axes = plt.subplots(1, 2, figsize=(18, 10))
        fig.suptitle('Portfolio Simulation: Efficient Frontier Analysis',
                    fontsize=18, fontweight='bold', y=0.98)

        # 检测数据中可用的资产
        available_assets = [col for col in self.returns.columns]

        # 构建3资产和4资产组合
        # 优先顺序: sp500, treasury_10y/bonds, gold, bitcoin
        assets_pool = []
        if 'sp500' in available_assets:
            assets_pool.append('sp500')
        if 'treasury_10y' in available_assets:
            assets_pool.append('treasury_10y')
        elif 'bonds' in available_assets:
            assets_pool.append('bonds')
        if 'gold' in available_assets:
            assets_pool.append('gold')
        if 'bitcoin' in available_assets:
            assets_pool.append('bitcoin')

        # 定义两个不同的投资组合进行对比
        # Portfolio A: 2资产避险组合 (Gold + Bitcoin)
        # Portfolio B: 3资产多元化组合 (Stock + Gold + Bitcoin)
        assets_3 = ['gold', 'bitcoin']  # 避险资产
        assets_4 = ['sp500', 'gold', 'bitcoin']  # 多元化组合

        # 确保资产在数据中存在
        assets_3 = [a for a in assets_3 if a in available_assets]
        assets_4 = [a for a in assets_4 if a in available_assets]

        # ===== 左图: 3资产组合 =====
        sim_3 = ProfessionalPortfolioSimulator(
            self.returns,
            assets_3,
            risk_free_rate=self.rf
        )
        sim_3.monte_carlo_simulation()
        sim_3.generate_efficient_frontier()

        ax_left = axes[0]
        sim_3.plot_professional_frontier(
            ax_left,
            show_mc=True,
            show_cal=True,
            show_utility=False  # 可以设为True并传入risk_aversion参数
        )

        # 生成动态标题
        title_3 = 'Portfolio A: ' + ' + '.join([a.upper().replace('_', ' ') for a in assets_3])
        sim_3.format_axes(ax_left, title_3)

        # 添加权重表格
        weights_3 = {asset: sim_3.max_sharpe_portfolio[f'weight_{asset}']
                     for asset in assets_3}
        stats_3 = {
            'return': sim_3.max_sharpe_portfolio['returns'],
            'volatility': sim_3.max_sharpe_portfolio['volatility'],
            'sharpe': sim_3.max_sharpe_portfolio['sharpe']
        }
        sim_3.create_weight_table(ax_left, weights_3, stats_3, y_pos=-0.36)

        # ===== 右图: 4资产组合 =====
        sim_4 = ProfessionalPortfolioSimulator(
            self.returns,
            assets_4,
            risk_free_rate=self.rf
        )
        sim_4.monte_carlo_simulation()
        sim_4.generate_efficient_frontier()

        ax_right = axes[1]
        sim_4.plot_professional_frontier(
            ax_right,
            show_mc=True,
            show_cal=True,
            show_utility=False
        )

        # 生成动态标题
        title_4 = 'Portfolio B: ' + ' + '.join([a.upper().replace('_', ' ') for a in assets_4])
        sim_4.format_axes(ax_right, title_4)

        # 添加权重表格
        weights_4 = {asset: sim_4.max_sharpe_portfolio[f'weight_{asset}']
                     for asset in assets_4}
        stats_4 = {
            'return': sim_4.max_sharpe_portfolio['returns'],
            'volatility': sim_4.max_sharpe_portfolio['volatility'],
            'sharpe': sim_4.max_sharpe_portfolio['sharpe']
        }
        sim_4.create_weight_table(ax_right, weights_4, stats_4, y_pos=-0.36)

        # 调整布局 - 底部留出适当空间给表格（增加间距）
        plt.tight_layout(rect=[0, 0.12, 1, 0.96])

        # 保存图形
        if save_path is None:
            save_path = os.path.join(
                config.FIGURE_DIR,
                'portfolio_simulation_dual.png'
            )

        fig.savefig(
            save_path,
            dpi=config.FIGURE_DPI,
            bbox_inches='tight',
            facecolor='white',
            edgecolor='none'
        )

        print(f"\n{'='*80}")
        print(f"✓ 专业投资组合模拟图已保存:")
        print(f"  {save_path}")
        print(f"  分辨率: {config.FIGURE_DPI} DPI")
        print(f"  图形尺寸: {fig.get_size_inches()}")
        print(f"{'='*80}")

        return fig


def main():
    """
    主函数 - 演示用法
    """
    # 加载数据
    print("加载数据...")
    try:
        prices = pd.read_csv(
            os.path.join(config.DATA_DIR, 'prices.csv'),
            index_col=0,
            parse_dates=True
        )
        returns = pd.read_csv(
            os.path.join(config.DATA_DIR, 'returns.csv'),
            index_col=0,
            parse_dates=True
        )
    except FileNotFoundError:
        print("错误: 未找到数据文件!")
        print("请先运行 data/download.py 下载数据")
        return None

    print(f"✓ 数据加载成功")
    print(f"  时间范围: {returns.index[0]} 至 {returns.index[-1]}")
    print(f"  可用资产: {', '.join(returns.columns)}")

    # 检查数据中实际的列名
    # 如果数据中没有'bonds'和'equity'，则使用'treasury_10y'和'sp500'作为替代
    asset_mapping = {
        'bonds': 'treasury_10y' if 'treasury_10y' in returns.columns else None,
        'equity': 'sp500' if 'sp500' in returns.columns else None,
        'gold': 'gold' if 'gold' in returns.columns else None,
        'bitcoin': 'bitcoin' if 'bitcoin' in returns.columns else None
    }

    # 过滤掉不存在的资产
    asset_mapping = {k: v for k, v in asset_mapping.items() if v is not None}

    # 如果数据列名已经是标准名称，直接使用
    if all(asset in returns.columns for asset in ['bitcoin', 'gold']):
        # 使用4资产组合进行演示
        available_assets = [a for a in ['sp500', 'gold', 'bitcoin']
                          if a in returns.columns]

        if len(available_assets) < 2:
            print("错误: 数据中至少需要2个资产!")
            return None

        simulator = ProfessionalPortfolioSimulator(
            returns=returns,
            assets=available_assets,
            risk_free_rate=config.RISK_FREE_RATE
        )

        # 运行蒙特卡洛模拟
        simulator.monte_carlo_simulation()

        # 生成有效前沿
        simulator.generate_efficient_frontier()

        # 绘制专业双子图对比
        fig = simulator.plot_dual_comparison()

        plt.show()

        return simulator
    else:
        print("错误: 数据格式不符合预期!")
        return None


if __name__ == "__main__":
    simulator = main()
