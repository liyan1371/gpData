import os

tdx_path = 'C:\\zd_huatai'

print("查找行业板块代码与名称的映射...")
print("="*60)

cloud_dax_path = os.path.join(tdx_path, 'T0002', 'cloud_dax')
if os.path.exists(cloud_dax_path):
    sp_files = [f for f in os.listdir(cloud_dax_path) if f.endswith('.sp')]
    
    for sp_file in sp_files:
        filepath = os.path.join(cloud_dax_path, sp_file)
        with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
            content = f.read()
            if 'T10' in content or 'T11' in content:
                print(f"\n文件: {sp_file}")
                lines = content.split('\n')[:15]
                for line in lines:
                    if line:
                        print(f"  {line}")

print("\n" + "="*60)

print("\n从 tdxhy.cfg 提取行业板块代码:")
tdxhy_path = os.path.join(tdx_path, 'T0002', 'hq_cache', 'tdxhy.cfg')
hy_codes = set()
if os.path.exists(tdxhy_path):
    with open(tdxhy_path, 'r', encoding='gbk', errors='ignore') as f:
        for line in f:
            parts = line.strip().split('|')
            if len(parts) >= 3 and parts[2].startswith('T'):
                hy_codes.add(parts[2])
    
    print(f"找到 {len(hy_codes)} 个不同的行业板块代码")
    print("前20个行业板块代码:")
    for code in sorted(hy_codes)[:20]:
        print(f"  {code}")

print("\n分析行业板块代码结构:")
code_lengths = {}
for code in hy_codes:
    length = len(code)
    if length not in code_lengths:
        code_lengths[length] = []
    code_lengths[length].append(code)

for length, codes in sorted(code_lengths.items()):
    print(f"\n代码长度 {length} 的板块数量: {len(codes)}")
    print(f"示例: {sorted(codes)[:5]}")