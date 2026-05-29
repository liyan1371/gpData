import os
import xml.etree.ElementTree as ET

tdx_path = 'C:\\zd_huatai'

print("分析行业板块数据文件")
print("="*60)

tdxhy_path = os.path.join(tdx_path, 'T0002', 'hq_cache', 'tdxhy.cfg')
if os.path.exists(tdxhy_path):
    print(f"\ntdxhy.cfg 文件内容（前50行）:")
    print("-"*40)
    with open(tdxhy_path, 'r', encoding='gbk', errors='ignore') as f:
        lines = f.readlines()[:50]
        for line in lines:
            print(line.strip())

print("\n" + "="*60)

hy_tree_path = os.path.join(tdx_path, 'T0002', 'cloud_cfg', 'hy_tree.xml')
if os.path.exists(hy_tree_path):
    print(f"\nhy_tree.xml 文件内容:")
    print("-"*40)
    tree = ET.parse(hy_tree_path)
    root = tree.getroot()
    
    for child in root[:10]:
        print(f"标签: {child.tag}")
        for key, value in child.attrib.items():
            print(f"  {key}: {value}")

print("\n" + "="*60)

cloud_dax_path = os.path.join(tdx_path, 'T0002', 'cloud_dax')
hy_sp_files = [f for f in os.listdir(cloud_dax_path) if f.startswith('HY') and f.endswith('.sp')]
print(f"\ncloud_dax目录下的行业板块SP文件: {hy_sp_files}")

for sp_file in hy_sp_files:
    filepath = os.path.join(cloud_dax_path, sp_file)
    print(f"\n文件: {sp_file}")
    with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
        lines = f.readlines()[:10]
        for line in lines:
            print(f"  {line.strip()}")