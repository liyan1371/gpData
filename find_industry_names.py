import os

tdx_path = 'C:\\zd_huatai'

print("查找行业板块名称映射...")
print("="*60)

for root, dirs, files in os.walk(tdx_path):
    for file in files:
        if 'hy' in file.lower() and (file.endswith('.cfg') or file.endswith('.dat') or file.endswith('.txt')):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
                    content = f.read()
                    if 'T10' in content or 'T11' in content or 'T0' in content:
                        rel_path = os.path.relpath(filepath, tdx_path)
                        print(f"发现行业板块数据: {rel_path}")
            except:
                pass

print("\n" + "="*60)

tdxzsbase_path = os.path.join(tdx_path, 'T0002', 'hq_cache', 'tdxzsbase.cfg')
if os.path.exists(tdxzsbase_path):
    print(f"\n查看 tdxzsbase.cfg（行业板块名称可能在这里）:")
    print("-"*40)
    with open(tdxzsbase_path, 'r', encoding='gbk', errors='ignore') as f:
        lines = f.readlines()[:30]
        for line in lines:
            print(line.strip())

print("\n" + "="*60)

block_zs_path = os.path.join(tdx_path, 'T0002', 'hq_cache', 'block_zs.dat')
if os.path.exists(block_zs_path):
    print(f"\n查看 block_zs.dat（可能是板块数据）:")
    print("-"*40)
    with open(block_zs_path, 'rb') as f:
        content = f.read(500)
        print(content.hex())