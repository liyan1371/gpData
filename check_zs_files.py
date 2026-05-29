import os

tdx_path = 'C:\\zd_huatai'

print("查看板块代码与名称映射文件...")
print("="*60)

tdxzs_path = os.path.join(tdx_path, 'T0002', 'hq_cache', 'tdxzs.cfg')
if os.path.exists(tdxzs_path):
    print(f"\ntdxzs.cfg 文件内容（前30行）:")
    print("-"*40)
    with open(tdxzs_path, 'r', encoding='gbk', errors='ignore') as f:
        lines = f.readlines()[:30]
        for line in lines:
            print(line.strip())

print("\n" + "="*60)

tdxzs3_path = os.path.join(tdx_path, 'T0002', 'hq_cache', 'tdxzs3.cfg')
if os.path.exists(tdxzs3_path):
    print(f"\ntdxzs3.cfg 文件内容（前30行）:")
    print("-"*40)
    with open(tdxzs3_path, 'r', encoding='gbk', errors='ignore') as f:
        lines = f.readlines()[:30]
        for line in lines:
            print(line.strip())

print("\n" + "="*60)

print("\n搜索包含行业板块映射的文件:")
for root, dirs, files in os.walk(tdx_path):
    for file in files:
        if file == 'tdxhy.cfg':
            continue
        filepath = os.path.join(root, file)
        try:
            with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
                content = f.read()
                if 'T1001' in content and len(content) < 10000:
                    print(f"  {os.path.relpath(filepath, tdx_path)}")
        except:
            pass