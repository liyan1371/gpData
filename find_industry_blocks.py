import os

tdx_path = 'C:\\zd_huatai'
blocknew_path = os.path.join(tdx_path, 'T0002', 'blocknew')

if os.path.exists(blocknew_path):
    all_files = os.listdir(blocknew_path)
    blk_files = [f for f in all_files if f.endswith('.blk')]
    
    print("blocknew目录下的所有BLK文件:")
    print("="*60)
    
    for f in sorted(blk_files):
        filepath = os.path.join(blocknew_path, f)
        size = os.path.getsize(filepath)
        print(f"{f} ({size} bytes)")
    
    print("\n" + "="*60)
    print("\n查找行业板块相关文件:")
    
    industry_files = [f for f in blk_files if 'hy' in f.lower()]
    print(f"\n包含 'hy' 的文件: {industry_files}")
    
    for f in industry_files:
        filepath = os.path.join(blocknew_path, f)
        with open(filepath, 'r', encoding='gbk', errors='ignore') as file:
            lines = file.readlines()[:5]
            print(f"\n文件: {f}")
            print("前5行内容:")
            for line in lines:
                print(f"  {line.strip()}")
    
    print("\n" + "="*60)
    print("\n查找其他可能的行业板块文件:")
    for f in sorted(blk_files):
        if len(f) == 8 and f.endswith('.blk'):
            print(f"可能的二级行业文件: {f}")