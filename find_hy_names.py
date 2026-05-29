import os

tdx_path = 'C:\\zd_huatai'

print("查找行业板块代码与中文名称的映射...")
print("="*60)

cfg_path = os.path.join(tdx_path, 'T0002', 'cloud_cfg')
if os.path.exists(cfg_path):
    for filename in os.listdir(cfg_path):
        if filename.startswith('func_hy') and filename.endswith('.cfg'):
            filepath = os.path.join(cfg_path, filename)
            print(f"\n文件: {filename}")
            with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
                lines = f.readlines()[:20]
                for line in lines:
                    if line.strip():
                        print(f"  {line.strip()}")

print("\n" + "="*60)

print("\n搜索包含行业板块名称的文件:")
for root, dirs, files in os.walk(tdx_path):
    for file in files:
        if file.endswith('.ini') or file.endswith('.txt') or file.endswith('.cfg'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
                    content = f.read()
                    if 'T1001' in content and '行业' in content:
                        print(f"  {os.path.relpath(filepath, tdx_path)}")
            except:
                pass

print("\n" + "="*60)

print("\n查看 gbbq 文件（板块数据）:")
gbbq_path = os.path.join(tdx_path, 'T0002', 'hq_cache', 'gbbq')
if os.path.exists(gbbq_path):
    with open(gbbq_path, 'rb') as f:
        content = f.read(1000)
        print("十六进制前500字节:")
        print(content[:500].hex())