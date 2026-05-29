import os
import sys
import numpy as np
import pandas as pd
import tkinter as tk
from tkinter import ttk
import traceback

HAS_MATPLOTLIB = False
plt = None
FigureCanvasTkAgg = None

try:
    import matplotlib
    matplotlib.use('TkAgg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    
    plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    
    HAS_MATPLOTLIB = True
except ImportError as e:
    print(f"matplotlib 导入失败: {e}")
    HAS_MATPLOTLIB = False
except Exception as e:
    print(f"matplotlib 初始化失败: {e}")
    traceback.print_exc()
    HAS_MATPLOTLIB = False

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
            volume_raw = int.from_bytes(data[i+20:i+24], 'little')
            
            volume = volume_raw / 100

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

class DayKLineDialog:
    def __init__(self, parent, code, name, tdx_path='C:\\zd_huatai', ma_period=None):
        self.parent = parent
        self.code = code
        self.name = name
        self.tdx_path = tdx_path
        self.ma_period = ma_period if ma_period else 60

        self.top = tk.Toplevel(parent)
        self.top.title(f"日K线 - {name} ({code})")
        self.top.geometry("900x600")
        self.top.transient(parent)
        self.top.grab_set()

        self.df = None
        self.current_start = 0
        self.current_end = 100
        self.min_display = 100
        self.max_display = None
        
        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self.top, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        if HAS_MATPLOTLIB:
            self.plot_kline(main_frame)
        else:
            self.show_text_data(main_frame)

        close_btn = ttk.Button(main_frame, text="关闭", command=self.top.destroy)
        close_btn.pack(pady=10)

    def plot_kline(self, parent):
        self.df = get_stock_data(self.tdx_path, self.code)
        
        if self.df is None or len(self.df) == 0:
            ttk.Label(parent, text="无法获取K线数据").pack(pady=20)
            return

        self.max_display = len(self.df)
        self.current_start = max(0, self.max_display - 100)
        self.current_end = self.max_display
        
        self.df['MA'] = self.df['Close'].rolling(window=self.ma_period).mean()

        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(10, 6), gridspec_kw={'height_ratios': [3, 1]})
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.canvas.mpl_connect('key_press_event', self.on_key_press)
        self.canvas.mpl_connect('button_press_event', self.on_mouse_press)
        self.canvas.mpl_connect('button_release_event', self.on_mouse_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_mouse_move)
        
        self.drag_start = None
        self.drag_rect = None
        
        self.update_plot()
        
        self.top.bind('<Key>', self.on_key_press_top)

    def update_plot(self):
        if self.df is None:
            return
        
        display_count = self.current_end - self.current_start
        df_display = self.df.iloc[self.current_start:self.current_end].copy()
        df_display['index'] = np.arange(len(df_display))
        
        self.ax1.clear()
        self.ax2.clear()
        
        opens = df_display['Open'].values
        closes = df_display['Close'].values
        highs = df_display['High'].values
        lows = df_display['Low'].values
        volumes = df_display['Volume'].values
        indices = df_display['index'].values
        ma_values = self.df['MA'].iloc[self.current_start:self.current_end].values
        dates = df_display['Date']
        
        body_width = 0.6
        
        if display_count <= 150:
            colors = ['red' if c >= o else 'green' for o, c in zip(opens, closes)]
            
            self.ax1.bar(indices, np.abs(closes - opens), bottom=np.minimum(opens, closes), width=body_width, color=colors)
            
            for i in range(len(indices)):
                self.ax1.plot([indices[i], indices[i]], [lows[i], highs[i]], color=colors[i], linewidth=1)
        else:
            self.ax1.plot(indices, closes, color='green', linewidth=1.5)
        
        self.ax1.plot(indices, ma_values, color='orange', linewidth=2, label=f'{self.ma_period}日均线')
        self.ax1.legend()
        
        title_range = f"{dates.iloc[0].strftime('%Y-%m-%d')} 至 {dates.iloc[-1].strftime('%Y-%m-%d')}"
        self.ax1.set_title(f"{self.name} ({self.code}) - 日K线 [{display_count}天] {title_range}")
        self.ax1.set_xlabel("日期")
        self.ax1.set_ylabel("价格")
        self.ax1.grid(True)
        
        tick_step = max(1, len(indices) // 10)
        self.ax1.set_xticks(indices[::tick_step])
        self.ax1.set_xticklabels(dates.dt.strftime('%Y-%m-%d')[::tick_step], rotation=45)
        
        if display_count <= 150:
            colors = ['red' if c >= o else 'green' for o, c in zip(opens, closes)]
            self.ax2.bar(indices, volumes, width=body_width, color=colors)
        else:
            self.ax2.plot(indices, volumes, color='blue', linewidth=1)
        
        self.ax2.set_ylabel("成交量（万手）")
        self.ax2.grid(True)
        self.ax2.set_xticks(indices[::tick_step])
        self.ax2.set_xticklabels(dates.dt.strftime('%Y-%m-%d')[::tick_step], rotation=45)
        
        if len(volumes) > 0 and volumes.max() > 0:
            vol_min = volumes.min()
            vol_max = volumes.max()
            vol_range = vol_max - vol_min
            
            if vol_range < vol_max * 0.01:
                vol_min = vol_max * 0.9
                vol_max = vol_max * 1.1
                vol_range = vol_max - vol_min
            
            padding = vol_range * 0.15
            self.ax2.set_ylim(bottom=max(0, vol_min - padding), top=vol_max + padding)
        
        self.fig.tight_layout()
        self.canvas.draw()
    
    def on_key_press(self, event):
        self.handle_key(event.key)
    
    def on_key_press_top(self, event):
        self.handle_key(event.keysym)
    
    def handle_key(self, key):
        display_count = self.current_end - self.current_start
        
        if key == 'down' or key == 'Down':
            new_count = min(display_count + 50, self.max_display)
            self.current_start = max(0, self.current_end - new_count)
            
        elif key == 'up' or key == 'Up':
            if display_count > self.min_display:
                new_count = max(display_count - 50, self.min_display)
                self.current_start = self.current_end - new_count
        
        elif key == 'left' or key == 'Left':
            shift_amount = min(50, self.current_start)
            self.current_start -= shift_amount
            self.current_end -= shift_amount
        
        elif key == 'right' or key == 'Right':
            shift_amount = min(50, self.max_display - self.current_end)
            self.current_start += shift_amount
            self.current_end += shift_amount
        
        self.update_plot()
    
    def on_mouse_press(self, event):
        if event.button == 1 and event.inaxes == self.ax1:
            self.drag_start = event.xdata
            self.drag_rect = None
    
    def on_mouse_move(self, event):
        if self.drag_start is not None and event.inaxes == self.ax1:
            if self.drag_rect is not None:
                self.drag_rect.remove()
            
            x_start = min(self.drag_start, event.xdata)
            x_end = max(self.drag_start, event.xdata)
            y_start = event.ydata
            y_end = self.ax1.get_ylim()[1]
            
            self.drag_rect = self.ax1.add_patch(
                plt.Rectangle((x_start, y_start), x_end - x_start, y_end - y_start,
                            fill=False, edgecolor='blue', linestyle='--', linewidth=1, alpha=0.7)
            )
            self.canvas.draw()
    
    def on_mouse_release(self, event):
        if event.button == 1 and self.drag_start is not None and event.inaxes == self.ax1:
            if self.drag_rect is not None:
                self.drag_rect.remove()
                self.drag_rect = None
            
            drag_end = event.xdata
            
            if drag_end is not None and self.drag_start != drag_end:
                start_idx = int(min(self.drag_start, drag_end))
                end_idx = int(max(self.drag_start, drag_end)) + 1
                
                total_count = self.current_end - self.current_start
                new_start = self.current_start + start_idx
                new_end = self.current_start + min(end_idx, total_count)
                
                new_display_count = new_end - new_start
                
                if new_display_count >= 2 and new_display_count <= self.max_display:
                    self.current_start = new_start
                    self.current_end = new_end
                
            self.drag_start = None
            self.update_plot()

    def show_text_data(self, parent):
        df = get_stock_data(self.tdx_path, self.code)
        
        if df is None or len(df) == 0:
            ttk.Label(parent, text="无法获取K线数据").pack(pady=20)
            return

        df = df.tail(30)

        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True)

        tree = ttk.Treeview(frame, columns=('日期', '开盘', '最高', '最低', '收盘', '成交量'), show='headings')
        tree.heading('日期', text='日期')
        tree.heading('开盘', text='开盘')
        tree.heading('最高', text='最高')
        tree.heading('最低', text='最低')
        tree.heading('收盘', text='收盘')
        tree.heading('成交量', text='成交量')

        tree.column('日期', width=100)
        tree.column('开盘', width=80)
        tree.column('最高', width=80)
        tree.column('最低', width=80)
        tree.column('收盘', width=80)
        tree.column('成交量', width=100)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)

        for _, row in df.iterrows():
            tree.insert('', tk.END, values=(
                row['Date'].strftime('%Y-%m-%d'),
                f"{row['Open']:.2f}",
                f"{row['High']:.2f}",
                f"{row['Low']:.2f}",
                f"{row['Close']:.2f}",
                row['Volume']
            ))

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    app = DayKLineDialog(root, '600519', '贵州茅台')
    root.mainloop()
