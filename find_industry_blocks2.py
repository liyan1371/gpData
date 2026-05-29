import os

tdx_path = 'C:\\zd_huatai'

print("搜索通达信行业板块数据...")
print("="*60)

for root, dirs, files in os.walk(tdx_path):
    for file in files:
        if file.endswith('.blk'):
            filepath = os.path.join(root, file)
            size = os.path.getsize(filepath)
            rel_path = os.path.relpath(filepath, tdx_path)
            print(f"{rel_path} ({size} bytes)")

print("\n" + "="*60)
print("\n搜索行业板块相关的其他文件:")

industry_keywords = ['industry', 'hy', 'hangye', '行业']
for root, dirs, files in os.walk(tdx_path):
    for file in files:
        lower_name = file.lower()
        for keyword in industry_keywords:
            if keyword in lower_name:
                filepath = os.path.join(root, file)
                size = os.path.getsize(filepath)
                rel_path = os.path.relpath(filepath, tdx_path)
                print(f"{rel_path} ({size} bytes)")

print("\n" + "="*60)
print("\n查看hq_cache目录:")
hq_cache_path = os.path.join(tdx_path, 'T0002', 'hq_cache')
if os.path.exists(hq_cache_path):
    for file in os.listdir(hq_cache_path):
        filepath = os.path.join(hq_cache_path, file)
        if os.path.isfile(filepath):
            size = os.path.getsize(filepath)
            print(f"{file} ({size} bytes)")