import tkinter as tk
from tkinter import ttk, Menu, messagebox, filedialog
import sys
import os
import pandas as pd
import numpy as np
sys.path.insert(0, r'E:\TraeTest\gpData')
from sectorlist import SectorListSelector
from DayKLine import DayKLineDialog

def read_tdx_day_file(filepath):
    """读取通达信.day文件"""
    try:
        with open(filepath, 'rb') as f:
            data = f.read()

        records = []
        for i in range(0, len(data), 32):
            if i + 32 > len(data):
                break
            date = int.from_bytes(data[i:i+4], 'little')
            open_price = int.from_bytes(data[i+4:i+8], 'little') / 100
            high = int.from_bytes(data[i+8:i+12], 'little') / 100
            low = int.from_bytes(data[i+12:i+16], 'little') / 100
            close = int.from_bytes(data[i+16:i+20], 'little') / 100
            volume = int.from_bytes(data[i+20:i+24], 'little')

            records.append({
                'Date': str(date),
                'Open': open_price,
                'High': high,
                'Low': low,
                'Close': close,
                'Volume': volume
            })

        if records:
            df = pd.DataFrame(records)
            df['Date'] = pd.to_datetime(df['Date'], format='%Y%m%d')
            df = df.sort_values('Date')
            return df
        return None
    except Exception as e:
        print(f"读取 {filepath} 失败: {e}")
        return None

def best_ma_rmse(df, ma_range=(5, 200)):
    """计算最佳均线周期（价值中枢）
    
    价值中枢的数学定义：均线对价格的"吸力"最强，即偏离后回归最快。
    使用均值回归速度作为衡量指标，而非简单的贴合度（RMSE）。
    """
    if df is None or len(df) < ma_range[1]:
        return None, None

    results = []
    
    for N in range(ma_range[0], ma_range[1] + 1):
        df['MA'] = df['Close'].rolling(window=N).mean()
        
        df['Deviation'] = df['Close'] - df['MA']
        
        valid = df.dropna().copy()
        
        if len(valid) < 30:
            continue
        
        valid['Delta_Dev'] = valid['Deviation'].diff().dropna()
        valid['Lag_Dev'] = valid['Deviation'].shift(1).dropna()
        
        reg_data = valid.dropna()
        if len(reg_data) < 20:
            continue
        
        cov_matrix = np.cov(reg_data['Delta_Dev'], reg_data['Lag_Dev'])
        cov = cov_matrix[0, 1]
        var = cov_matrix[1, 1]
        
        if var == 0:
            continue
        
        alpha = cov / var
        
        mean_reversion_score = 1 - abs(alpha + 1)
        
        rmse = np.sqrt((reg_data['Deviation'] ** 2).mean())
        
        results.append({
            'N': N, 
            'RMSE': rmse, 
            'Alpha': alpha,
            'MeanReversionScore': mean_reversion_score
        })
    
    if not results:
        return None, None
    
    result_df = pd.DataFrame(results)
    
    result_df['NormRMSE'] = 1 - (result_df['RMSE'] - result_df['RMSE'].min()) / (result_df['RMSE'].max() - result_df['RMSE'].min() + 0.0001)
    result_df['NormScore'] = (result_df['MeanReversionScore'] - result_df['MeanReversionScore'].min()) / (result_df['MeanReversionScore'].max() - result_df['MeanReversionScore'].min() + 0.0001)
    
    result_df['CombinedScore'] = 0.7 * result_df['NormScore'] + 0.3 * result_df['NormRMSE']
    
    best_N = result_df.loc[result_df['CombinedScore'].idxmax(), 'N']
    
    return best_N, result_df

def best_ma_tradeoff(df, ma_range=(5, 200), penalty_factor=1.0):
    """计算最佳均线周期正确的算法"""
    """
    找到兼顾低位偏差与较长周期的均线参数
    penalty_factor: 控制周期惩罚强度，越大越偏向长周期，建议0.5~2.0之间
    """
    if df is None or len(df) < ma_range[1]:
        return None, None

    results = []
    for N in range(ma_range[0], ma_range[1] + 1):
        ma = df['Close'].rolling(window=N).mean()
        # 对齐数据，去掉前N-1行
        valid_data = df.iloc[N-1:].copy()
        valid_ma = ma.iloc[N-1:]
        rmse = np.sqrt(((valid_data['Close'] - valid_ma) ** 2).mean())
        # 评分函数：偏离度 * 周期长度^penalty_factor
        score = rmse * (N ** penalty_factor)
        results.append({'N': N, 'RMSE': rmse, 'Score': score})

    result_df = pd.DataFrame(results)
    best_N = result_df.loc[result_df['Score'].idxmin(), 'N']
    return best_N, result_df

def best_ma_half_life_ratio(df, ma_range=(5, 200)):
    results = []
    for N in range(ma_range[0], ma_range[1] + 1):
        ma = df['Close'].rolling(N).mean()
        dev = df['Close'] - ma
        data = pd.DataFrame({'dev': dev}).dropna()
        if len(data) < 30:
            continue
        
        # 计算Δdev(t) = α * dev(t-1) + ε
        data['delta_dev'] = data['dev'].diff()
        data['lag_dev'] = data['dev'].shift(1)
        reg = data.dropna()
        cov = np.cov(reg['delta_dev'], reg['lag_dev'])
        alpha = cov[0,1] / cov[1,1] if cov[1,1] != 0 else 0
        
        if alpha <= -2 or alpha >= 0:   # 不合理的回归系数
            continue
        
        # 半衰期（偏差减少一半所需步数）
        half_life = -np.log(2) / np.log(abs(1+alpha)) if abs(1+alpha) < 1 else 1e6
        
        # 理想状况：半衰期应与均线周期相当
        ratio = half_life / N
        # 越接近1越好，越偏离1越差（对称评分）
        score = 1 - min(abs(ratio - 1), 1)   # 最大1，最小0
        
        results.append({'N': N, 'Alpha': alpha, 'HalfLife': half_life, 'Ratio': ratio, 'Score': score})
    
    if not results:
        return None, None
    result_df = pd.DataFrame(results)
    best_N = result_df.loc[result_df['Score'].idxmax(), 'N']
    return best_N, result_df

def get_stock_data(tdx_path, code):
    """从通达信目录获取股票行情数据"""
    if code.startswith('6'):
        market = 'sh'
    else:
        market = 'sz'

    day_file = f"{market}{code}.day"
    day_path = os.path.join(tdx_path, 'vipdoc', market, 'lday', day_file)

    if os.path.exists(day_path):
        return read_tdx_day_file(day_path)

    return None


def count_days_below_value_line(df, ma_period, search_days):
    """
    从最新交易日开始回溯，统计连续低于价值曲线（MA均线）的天数
    
    从最新交易日向前遍历，遇到收盘价 >= 价值曲线时停止计数。
    如果最新交易日收盘价 >= 价值曲线，返回0。
    
    参数:
        df: 包含日K线数据的DataFrame（需有Close列）
        ma_period: 均线周期（拟合周期）
        search_days: 搜索的天数范围（最大回溯天数）
    
    返回:
        int: 连续低于价值曲线的天数（0表示当前在价值曲线之上）
    """
    if df is None or len(df) < ma_period:
        return None
    
    # 计算价值曲线（移动平均线）
    df = df.copy()
    df['MA'] = df['Close'].rolling(window=ma_period).mean()
    
    # 取最近 search_days 个交易日的数据（含MA值）
    recent_df = df.tail(search_days + ma_period).dropna()
    
    if len(recent_df) == 0:
        return None
    
    # 只取最近 search_days 个有效数据
    recent_df = recent_df.tail(search_days)
    
    if len(recent_df) == 0:
        return None
    
    # 从最新交易日开始向前遍历，统计连续低于MA的天数
    consecutive_days = 0
    for i in range(len(recent_df) - 1, -1, -1):
        row = recent_df.iloc[i]
        if row['Close'] < row['MA']:
            consecutive_days += 1
        else:
            break  # 遇到收盘价 >= MA，停止计数
    
    return consecutive_days


class SimpleStockApp:
    def __init__(self, root):
        self.root = root
        self.root.title("股票数据分析")
        self.root.geometry("1000x650")

        self.stock_data = []
        self.selector = SectorListSelector('C:\\zd_huatai')
        self.tdx_path = 'C:\\zd_huatai'
        self.search_days = tk.IntVar(value=30)

        self.create_menu()
        self.create_workspace()
        self.load_sample_data()

    def create_menu(self):
        menubar = Menu(self.root)

        file_menu = Menu(menubar, tearoff=0)
        file_menu.add_command(label="导出CSV", command=self.export_to_csv)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="文件", menu=file_menu)

        settings_menu = Menu(menubar, tearoff=0)
        settings_menu.add_command(label="选择股票范围", command=self.select_stock_range)
        menubar.add_cascade(label="设置", menu=settings_menu)

        calc_menu = Menu(menubar, tearoff=0)
        calc_menu.add_command(label="执行计算", command=self.execute_calculation)
        calc_menu.add_command(label="搜索低于价值曲线天数", command=self.search_below_value_line)
        menubar.add_cascade(label="计算", menu=calc_menu)

        self.root.config(menu=menubar)

    def select_stock_range(self):
        self.selector.selected_stocks = []
        self.selector.selected_stocks_set = set()
        self.selector.select_sectors_gui(parent=self.root)

        selected = self.selector.selected_sectors
        if not selected:
            return

        self.tree.delete(*self.tree.get_children())
        self.stock_data = []

        for name, code in selected:
            self.stock_data.append({
                '股票编码': code,
                '股票名称': name,
                '拟合周期': '',
                '低于价值曲线天数': ''
            })
            self.tree.insert('', tk.END, values=(code, name, '', ''))

        messagebox.showinfo("提示", f"已选择 {len(selected)} 只股票")

    def execute_calculation(self):
        if not self.stock_data:
            messagebox.showinfo("提示", "请先选择股票范围")
            return

        empty_rows = [i for i, d in enumerate(self.stock_data) if d['拟合周期'] == '']

        if not empty_rows:
            messagebox.showinfo("提示", "所有股票已完成计算")
            return

        for idx in empty_rows:
            item = self.tree.get_children()[idx]
            name = self.stock_data[idx]['股票名称']
            code = self.stock_data[idx]['股票编码']

            self.tree.item(item, values=(code, name, '计算中...'))
            self.root.update()

            df = get_stock_data(self.tdx_path, code)

            if df is None or len(df) < 200:
                period = '数据不足'
            else:
                best_N, _ = best_ma_half_life_ratio(df, ma_range=(5, 200))
                period = int(best_N) if best_N is not None else '计算失败'

            self.stock_data[idx]['拟合周期'] = period
            self.tree.item(item, values=(code, name, period, ''))

        messagebox.showinfo("提示", "计算完成")

    def export_to_csv(self):
        if not self.stock_data:
            messagebox.showinfo("提示", "没有数据可导出")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")],
            initialfile="股票拟合周期结果.csv"
        )

        if not file_path:
            return

        try:
            df = pd.DataFrame(self.stock_data)
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            messagebox.showinfo("提示", f"已导出到 {file_path}")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {e}")

    def create_workspace(self):
        # 顶部参数设置区域
        param_frame = ttk.Frame(self.root, padding="5")
        param_frame.pack(fill=tk.X)

        ttk.Label(param_frame, text="搜索天数范围 N：").pack(side=tk.LEFT, padx=5)
        search_spinbox = ttk.Spinbox(param_frame, from_=5, to=500, textvariable=self.search_days, width=8)
        search_spinbox.pack(side=tk.LEFT, padx=5)
        ttk.Label(param_frame, text="天（从最新交易日回溯连续低于价值曲线的天数）").pack(side=tk.LEFT, padx=5)

        # 搜索按钮
        search_btn = ttk.Button(param_frame, text="搜索低于价值曲线天数", command=self.search_below_value_line)
        search_btn.pack(side=tk.RIGHT, padx=10)

        # 表格区域
        frame = ttk.Frame(self.root, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        columns = ('股票编码', '股票名称', '拟合周期', '低于价值曲线天数')
        self.tree = ttk.Treeview(frame, columns=columns, show='headings')
        self.tree.heading('股票编码', text='股票编码')
        self.tree.heading('股票名称', text='股票名称')
        self.tree.heading('拟合周期', text='拟合周期（日）')
        self.tree.heading('低于价值曲线天数', text='低于价值曲线天数')
        self.tree.column('股票编码', width=120)
        self.tree.column('股票名称', width=200)
        self.tree.column('拟合周期', width=120)
        self.tree.column('低于价值曲线天数', width=160)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind('<Double-1>', self.on_tree_double_click)

    def on_tree_double_click(self, event):
        item = self.tree.selection()[0]
        values = self.tree.item(item, 'values')
        if len(values) >= 2:
            code = values[0]
            name = values[1]
            ma_period = None
            if len(values) >= 3 and values[2]:
                try:
                    ma_period = int(values[2])
                except ValueError:
                    pass
            DayKLineDialog(self.root, code, name, ma_period=ma_period)

    def load_sample_data(self):
        sample_data = [
            ('600519', '贵州茅台', ''),
            ('300750', '宁德时代', ''),
            ('002594', '比亚迪', ''),
            ('600036', '招商银行', ''),
            ('000651', '格力电器', ''),
            ('000858', '五粮液', ''),
            ('688981', '中芯国际', ''),
            ('002230', '科大讯飞', ''),
            ('601012', '隆基绿能', ''),
            ('300274', '阳光电源', '')
        ]

        for code, name, period in sample_data:
            self.stock_data.append({
                '股票编码': code,
                '股票名称': name,
                '拟合周期': period,
                '低于价值曲线天数': ''
            })
            self.tree.insert('', tk.END, values=(code, name, period, ''))

    def search_below_value_line(self):
        """
        搜索每只股票在最近N个交易日中，收盘价低于价值曲线（拟合周期均线）的天数
        只计算有有效拟合周期的股票，无数据的跳过
        并按天数从大到小排序，无天数的排在最后
        """
        if not self.stock_data:
            messagebox.showinfo("提示", "请先选择股票范围")
            return

        search_n = self.search_days.get()
        if search_n <= 0:
            messagebox.showwarning("提示", "搜索天数必须大于0")
            return

        # 逐只股票计算低于价值曲线的天数（只计算有有效拟合周期的）
        calculated_count = 0
        skipped_count = 0
        for idx, stock in enumerate(self.stock_data):
            code = stock['股票编码']
            name = stock['股票名称']
            period = stock['拟合周期']

            # 跳过没有有效拟合周期的股票
            if period == '' or period == '数据不足' or period == '计算失败':
                skipped_count += 1
                continue

            item = self.tree.get_children()[idx]
            # 显示计算中
            self.tree.item(item, values=(code, name, period, '计算中...'))
            self.root.update()

            # 获取K线数据
            df = get_stock_data(self.tdx_path, code)

            if df is None or len(df) < int(period):
                days = '数据不足'
            else:
                try:
                    ma_period = int(period)
                    below_days = count_days_below_value_line(df, ma_period, search_n)
                    days = below_days if below_days is not None else '计算失败'
                except (ValueError, TypeError):
                    days = '计算失败'

            self.stock_data[idx]['低于价值曲线天数'] = days
            self.tree.item(item, values=(code, name, period, days))
            calculated_count += 1

        # 按低于价值曲线天数从大到小排序（无天数的排在最后）
        self._sort_by_below_days()

        msg = f"搜索完成！已按低于价值曲线天数从大到小排列。"
        if skipped_count > 0:
            msg += f"\n（{skipped_count} 只股票因无拟合周期已跳过）"
        messagebox.showinfo("提示", msg)

    def _sort_by_below_days(self):
        """按低于价值曲线天数从大到小排序，无天数的排在最后"""
        def sort_key(item):
            days = item['低于价值曲线天数']
            if isinstance(days, (int, float)):
                return (0, -days)  # 有数值的排前面，按天数从大到小
            return (1, 0)  # 无数值的排最后

        self.stock_data.sort(key=sort_key)

        # 刷新表格显示
        self.tree.delete(*self.tree.get_children())
        for stock in self.stock_data:
            self.tree.insert('', tk.END, values=(
                stock['股票编码'],
                stock['股票名称'],
                stock['拟合周期'],
                stock['低于价值曲线天数']
            ))

if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleStockApp(root)
    root.mainloop()
