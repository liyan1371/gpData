import pandas as pd
import numpy as np
import os

def read_tdx_day_file(filepath):
    """读取通达信.day文件"""
    try:
        with open(filepath, 'rb') as f:
            data = f.read()
        
        # 通达信.day文件格式：每32字节为一条记录
        # 格式：日期(4字节) + 开盘(4字节) + 最高(4字节) + 最低(4字节) + 收盘(4字节) + 成交量(4字节) + 成交额(4字节) + 保留(4字节)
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
            amount = int.from_bytes(data[i+24:i+28], 'little')
            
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
    """计算最佳均线周期"""
    if df is None or len(df) < ma_range[1]:
        return None, None
    
    results = []
    for N in range(ma_range[0], ma_range[1] + 1):
        df['MA'] = df['Close'].rolling(window=N).mean()
        valid = df.dropna()
        rmse = np.sqrt(((valid['Close'] - valid['MA']) ** 2).mean())
        results.append({'N': N, 'RMSE': rmse})
    
    result_df = pd.DataFrame(results)
    best_N = result_df.loc[result_df['RMSE'].idxmin(), 'N']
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

# 使用示例（假定 df 已包含历史日线数据）
best_N, res_df = best_ma_tradeoff(df, ma_range=(5, 200), penalty_factor=0.5)
print(f"最佳价值中心周期: {best_N} 日均线")

def get_stock_data(tdx_path, code):
    """从通达信目录获取股票行情数据"""
    # 确定市场代码
    market_code = 'sh' if code.startswith('6') else 'sz'
    
    # 构建文件路径
    # 通达信新版格式：T0002/hq_cache/day/市场代码/股票代码.day
    day_path = os.path.join(tdx_path, 'T0002', 'hq_cache', 'day', market_code, f"{code}.day")
    
    if os.path.exists(day_path):
        return read_tdx_day_file(day_path)
    
    # 尝试旧版格式
    old_day_path = os.path.join(tdx_path, 'vipdoc', market_code, 'day', f"{code}.day")
    if os.path.exists(old_day_path):
        return read_tdx_day_file(old_day_path)
    
    return None

def calculate_fitting_periods(selected_stocks, tdx_path='C:\\zd_huatai', ma_range=(5, 200)):
    """计算股票列表中所有股票的最佳拟合周期"""
    results = []
    
    for name, code in selected_stocks:
        print(f"正在计算 {name} ({code})...")
        df = get_stock_data(tdx_path, code)
        
        if df is None or len(df) < ma_range[1]:
            print(f"  无法获取数据或数据不足")
            results.append({'股票编码': code, '股票名称': name, '拟合周期': '数据不足'})
            continue
        
        best_N, _ = best_ma_tradeoff(df, ma_range)
        if best_N is not None:
            print(f"  最佳拟合周期: {best_N} 日")
            results.append({'股票编码': code, '股票名称': name, '拟合周期': int(best_N)})
        else:
            results.append({'股票编码': code, '股票名称': name, '拟合周期': '计算失败'})
    
    return pd.DataFrame(results)

if __name__ == "__main__":
    # 示例：从 sectorlist 获取股票列表
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    try:
        from sectorlist import SectorListSelector
        
        print("=" * 60)
        print("启动板块选择对话框...")
        print("=" * 60)
        
        selector = SectorListSelector('C:\\zd_huatai')
        selected_stocks, _ = selector.select_sectors_gui()
        
        if not selected_stocks:
            print("未选择任何股票")
            sys.exit(0)
        
        print("\n" + "=" * 60)
        print(f"开始计算 {len(selected_stocks)} 只股票的最佳拟合周期...")
        print("=" * 60)
        
        result_df = calculate_fitting_periods(selected_stocks)
        
        print("\n" + "=" * 60)
        print("计算结果:")
        print("=" * 60)
        print(result_df.to_string(index=False))
        
        # 保存结果
        output_file = '股票拟合周期结果.csv'
        result_df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"\n结果已保存到 {output_file}")
        
    except ImportError:
        print("错误：无法导入 sectorlist 模块")
        # 测试模式：使用示例数据
        test_stocks = [('贵州茅台', '600519'), ('五粮液', '000858'), ('比亚迪', '002594')]
        result_df = calculate_fitting_periods(test_stocks)
        print(result_df)