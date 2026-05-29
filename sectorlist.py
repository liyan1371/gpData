import os
import re
import tkinter as tk
from tkinter import ttk, messagebox, Listbox, MULTIPLE, END, Label, SINGLE

class SectorInfo:
    def __init__(self, sector_id, name, show_name, stock_count):
        self.sector_id = sector_id
        self.name = name
        self.show_name = show_name
        self.stock_count = stock_count
    
    def __repr__(self):
        return f"SectorInfo(id={self.sector_id}, name={self.name}, show_name={self.show_name}, count={self.stock_count})"

class SectorListSelector:
    def __init__(self, tdx_path='C:\\zd_huatai'):
        self.tdx_path = tdx_path
        self.selected_sectors = []
        self.concept_sectors = {}
        self.industry_sectors = {}
        self.custom_sectors = {}
        self.hy_code_map = {}
        self.selected_stocks = []
        self.selected_stocks_set = set()
        self.current_stock_listbox = None
        self.current_block_type = None
        self.current_sector_id = None
        self.load_hy_code_map_dynamic()
        self.load_sectors()
    
    def get_default_hy_code_map(self):
        """获取内置的默认行业代码映射表"""
        return {
            'T010101': '农林牧渔-农业综合',
            'T010102': '农林牧渔-种植业',
            'T010103': '农林牧渔-林业',
            'T010201': '农林牧渔-畜牧业',
            'T010202': '农林牧渔-渔业',
            'T010203': '农林牧渔-动物疫苗',
            'T010301': '农林牧渔-农产品加工',
            'T010302': '农林牧渔-饲料',
            'T010303': '农林牧渔-林业加工',
            'T020101': '采矿业-煤炭开采',
            'T020102': '采矿业-焦煤',
            'T020103': '采矿业-焦炭',
            'T020201': '采矿业-石油开采',
            'T020202': '采矿业-天然气',
            'T020203': '采矿业-页岩气',
            'T020204': '采矿业-煤层气',
            'T020205': '采矿业-油服工程',
            'T0203': '采矿业-黑色金属矿采选',
            'T020401': '采矿业-有色金属矿采选',
            'T020402': '采矿业-黄金',
            'T020403': '采矿业-稀土',
            'T020404': '采矿业-小金属',
            'T0205': '采矿业-非金属矿采选',
            'T020601': '采矿业-钻石',
            'T020602': '采矿业-锂矿',
            'T020603': '采矿业-铜矿',
            'T020604': '采矿业-铝矿',
            'T0207': '采矿业-其他采掘',
            'T0208': '采矿业-采掘服务',
            'T0301': '制造业-食品加工',
            'T030201': '制造业-白酒',
            'T030202': '制造业-啤酒',
            'T030203': '制造业-葡萄酒',
            'T030204': '制造业-黄酒',
            'T030205': '制造业-饮料制造',
            'T030206': '制造业-乳品',
            'T030301': '制造业-纺织制造',
            'T030302': '制造业-服装家纺',
            'T030303': '制造业-鞋帽',
            'T030401': '制造业-造纸',
            'T030402': '制造业-包装印刷',
            'T0401': '制造业-石油化工',
            'T040201': '制造业-化学原料',
            'T040202': '制造业-化学制品',
            'T0403': '制造业-化纤',
            'T040401': '制造业-塑料',
            'T040402': '制造业-橡胶',
            'T050101': '制造业-建材',
            'T050102': '制造业-水泥',
            'T050103': '制造业-玻璃',
            'T050104': '制造业-陶瓷',
            'T050105': '制造业-耐火材料',
            'T050106': '制造业-管材',
            'T0601': '制造业-钢铁',
            'T0602': '制造业-特钢',
            'T0603': '制造业-普钢',
            'T0701': '制造业-有色金属',
            'T0702': '制造业-铝',
            'T0703': '制造业-铜',
            'T0704': '制造业-铅锌',
            'T0705': '制造业-镍',
            'T0706': '制造业-锡',
            'T0707': '制造业-锑',
            'T0801': '制造业-金属制品',
            'T0802': '制造业-机械装备',
            'T0803': '制造业-机床',
            'T0804': '制造业-工程机械',
            'T0805': '制造业-通用设备',
            'T0901': '制造业-专用设备',
            'T0902': '制造业-仪器仪表',
            'T090301': '制造业-医疗器械',
            'T090302': '制造业-医疗服务',
            'T090303': '制造业-医美',
            'T090304': '制造业-生物制药',
            'T090305': '制造业-化学制药',
            'T090306': '制造业-中药',
            'T1001': '制造业-汽车整车',
            'T1002': '制造业-汽车零部件',
            'T1003': '制造业-新能源汽车',
            'T110101': '制造业-电力设备',
            'T110102': '制造业-电机',
            'T110201': '制造业-电池',
            'T110202': '制造业-锂电池',
            'T110203': '制造业-钠离子电池',
            'T110204': '制造业-氢能源',
            'T1103': '制造业-光伏设备',
            'T1104': '制造业-风电设备',
            'T1105': '制造业-储能设备',
            'T1201': '制造业-电子制造',
            'T1202': '制造业-半导体',
            'T1203': '制造业-集成电路',
            'T1204': '制造业-元件',
            'T1205': '制造业-消费电子',
            'T1206': '制造业-LED',
            'T1207': '制造业-面板',
            'T1301': '制造业-其他制造业',
            'T1401': '电力、热力-火电',
            'T1402': '电力、热力-水电',
            'T1403': '电力、热力-核电',
            'T1404': '电力、热力-风电',
            'T1405': '电力、热力-光伏',
            'T1406': '电力、热力-储能',
            'T1501': '燃气-燃气',
            'T1502': '燃气-供气服务',
            'T1601': '水-水务',
            'T1602': '水-污水处理',
            'T1701': '建筑业-房屋建设',
            'T1702': '建筑业-基础设施建设',
            'T1703': '建筑业-装修装饰',
            'T1704': '建筑业-园林工程',
            'T1705': '建筑业-钢结构',
            'T1801': '批发零售-贸易',
            'T1802': '批发零售-零售',
            'T1803': '批发零售-电商',
            'T1804': '批发零售-超市',
            'T1901': '交通运输-铁路',
            'T1902': '交通运输-公路',
            'T1903': '交通运输-航空',
            'T1904': '交通运输-航运',
            'T1905': '交通运输-物流',
            'T1906': '交通运输-快递',
            'T2001': '住宿餐饮-酒店',
            'T2002': '住宿餐饮-餐饮',
            'T2101': '信息传输-通信服务',
            'T2102': '信息传输-互联网服务',
            'T2103': '信息传输-软件开发',
            'T2104': '信息传输-IT服务',
            'T2201': '金融业-银行',
            'T2202': '金融业-证券',
            'T220301': '金融业-保险',
            'T220302': '金融业-多元金融',
            'T2204': '金融业-信托',
            'T2301': '房地产业-房地产开发',
            'T2302': '房地产业-物业管理',
            'T2303': '房地产业-装修服务',
            'T2401': '租赁商务-租赁',
            'T2402': '租赁商务-商务服务',
            'T2501': '科学研究-研发服务',
            'T2502': '科学研究-检测服务',
            'T2601': '水利环境-环保工程',
            'T2602': '水利环境-环境治理',
            'T2701': '居民服务-医疗服务',
            'T2702': '居民服务-教育',
            'T2703': '居民服务-文化娱乐',
            'T2704': '居民服务-体育',
            'T2705': '居民服务-旅游',
            'T2706': '居民服务-影视',
            'T2801': '综合-综合',
            # 补充缺失的行业板块映射
            'T020405': '采矿业-稀土矿',
            'T020406': '采矿业-稀有金属',
            'T030403': '制造业-印刷',
            'T030501': '制造业-家具',
            'T030502': '制造业-家居用品',
            'T030503': '制造业-文教用品',
            'T040203': '制造业-农药',
            'T040204': '制造业-化肥',
            'T040501': '制造业-涂料',
            'T040502': '制造业-油墨',
            'T040503': '制造业-胶粘剂',
            'T050107': '制造业-保温材料',
            'T060101': '制造业-铁矿石',
            'T060102': '制造业-钢铁加工',
            'T060501': '制造业-特钢',
            'T060502': '制造业-不锈钢',
            'T070401': '制造业-铅锌',
            'T070402': '制造业-贵金属',
            'T070501': '制造业-镍',
            'T070502': '制造业-锡',
            'T070504': '制造业-钴',
            'T070505': '制造业-锑',
            'T070506': '制造业-铝',
            'T090101': '制造业-专用设备',
            'T090102': '制造业-工程机械',
            'T090103': '制造业-机床',
            'T090104': '制造业-工业机器人',
            # 补充一级行业代码映射
            'T0404': '制造业-塑料',
            'T0502': '制造业-其他建材',
            'T0604': '制造业-钢铁贸易',
            'T0708': '制造业-其他有色',
            'T1004': '制造业-汽车服务'
        }
    
    def load_hy_code_map_dynamic(self):
        """动态加载行业代码映射表，支持从多个来源获取映射"""
        # 1. 首先加载内置默认映射
        self.hy_code_map = self.get_default_hy_code_map()
        
        # 2. 尝试从外部配置文件加载自定义映射（允许用户手动添加）
        self._load_custom_config_map()
        
        # 3. 从通达信数据文件中动态提取行业名称
        self._extract_from_tdx_files()
        
        # 4. 尝试从通达信安装目录查找行业名称定义
        self._extract_from_tdx_definitions()
        
        print(f"行业代码映射表加载完成，共 {len(self.hy_code_map)} 条映射")
    
    def _load_custom_config_map(self):
        """从外部配置文件加载自定义映射"""
        config_path = os.path.join(os.path.dirname(__file__), 'hy_code_map.ini')
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            parts = line.split('=', 1)
                            if len(parts) == 2:
                                code = parts[0].strip()
                                name = parts[1].strip()
                                if code.startswith('T') and len(code) == 7:
                                    self.hy_code_map[code] = name
                print(f"从配置文件加载了行业映射")
            except Exception as e:
                print(f"加载配置文件失败: {e}")
    
    def _extract_from_tdx_files(self):
        """从通达信数据文件中动态提取行业名称"""
        # 尝试从 block_gn.dat 等文件提取行业信息
        block_gn_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'block_gn.dat')
        if os.path.exists(block_gn_path):
            try:
                with open(block_gn_path, 'rb') as f:
                    content = f.read().decode('gbk', errors='ignore')
                    # 尝试匹配行业代码和名称模式
                    pattern = re.compile(r'T(\d{6})\|([^\|]+)')
                    matches = pattern.findall(content)
                    for code, name in matches:
                        full_code = 'T' + code
                        if full_code not in self.hy_code_map and name and not name.startswith('CmdNum'):
                            # 尝试解析一级和二级行业
                            if '-' in name:
                                self.hy_code_map[full_code] = name
                            else:
                                # 尝试从已有映射推断一级行业
                                first_level = self._infer_first_level(full_code)
                                self.hy_code_map[full_code] = f"{first_level}-{name}"
            except Exception as e:
                pass
    
    def _extract_from_tdx_definitions(self):
        """从通达信定义文件提取行业名称"""
        # 尝试查找行业定义文件
        def_files = [
            os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'tdxhy.cfg'),
            os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'tdxzs.cfg'),
            os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'code2name.ini')
        ]
        
        for file_path in def_files:
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r', encoding='gbk', errors='ignore') as f:
                        content = f.read()
                        # 查找行业代码模式 TXXXXXX
                        pattern = re.compile(r'T(\d{6})\s*[=\|]\s*([^\|=\r\n]+)')
                        matches = pattern.findall(content)
                        for code, name in matches:
                            full_code = 'T' + code
                            clean_name = name.strip()
                            if (full_code not in self.hy_code_map and 
                                clean_name and 
                                len(clean_name) > 1 and 
                                not clean_name.startswith('CmdNum') and
                                not clean_name.isdigit()):
                                first_level = self._infer_first_level(full_code)
                                self.hy_code_map[full_code] = f"{first_level}-{clean_name}"
                except Exception as e:
                    pass
    
    def _infer_first_level(self, code):
        """根据行业代码推断一级行业名称"""
        # 行业代码结构：T + 一级代码(2位) + 二级代码(2位) + 三级代码(2位)
        if len(code) >= 3:
            first_code = code[1:3]  # 获取一级代码
            first_level_map = {
                '01': '农林牧渔',
                '02': '采矿业',
                '03': '制造业',
                '04': '制造业',
                '05': '制造业',
                '06': '制造业',
                '07': '制造业',
                '08': '制造业',
                '09': '制造业',
                '10': '制造业',
                '11': '制造业',
                '12': '制造业',
                '13': '制造业',
                '14': '电力、热力',
                '15': '燃气',
                '16': '水',
                '17': '建筑业',
                '18': '批发零售',
                '19': '交通运输',
                '20': '住宿餐饮',
                '21': '信息传输',
                '22': '金融业',
                '23': '房地产业',
                '24': '租赁商务',
                '25': '科学研究',
                '26': '水利环境',
                '27': '居民服务',
                '28': '综合'
            }
            return first_level_map.get(first_code, '其他行业')
        return '其他行业'
    
    def update_hy_code_map(self, code, name):
        """动态更新行业代码映射"""
        if code.startswith('T') and len(code) == 7:
            self.hy_code_map[code] = name
            # 同时保存到配置文件
            self._save_to_config(code, name)
            return True
        return False
    
    def _save_to_config(self, code, name):
        """保存映射到配置文件"""
        config_path = os.path.join(os.path.dirname(__file__), 'hy_code_map.ini')
        try:
            # 先读取现有内容
            existing_lines = []
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    existing_lines = f.readlines()
            
            # 检查是否已存在
            found = False
            for i, line in enumerate(existing_lines):
                if line.startswith(code + '='):
                    existing_lines[i] = f"{code}={name}\n"
                    found = True
                    break
            
            if not found:
                existing_lines.append(f"{code}={name}\n")
            
            # 写入文件
            with open(config_path, 'w', encoding='utf-8') as f:
                f.writelines(existing_lines)
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def load_sectors(self):
        self.load_concept_sectors()
        self.load_industry_sectors()
        self.load_custom_sectors()
    
    def load_concept_sectors(self):
        cloud_dax_path = os.path.join(self.tdx_path, 'T0002', 'cloud_dax')
        if os.path.exists(cloud_dax_path):
            for filename in os.listdir(cloud_dax_path):
                if filename.endswith('.sp'):
                    sector_id = filename[:-3]
                    filepath = os.path.join(cloud_dax_path, filename)
                    info = self.parse_sp_file(filepath, sector_id)
                    if info:
                        self.concept_sectors[sector_id] = info
    
    def load_industry_sectors(self):
        tdxhy_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'tdxhy.cfg')
        if os.path.exists(tdxhy_path):
            sector_stock_count = {}
            with open(tdxhy_path, 'r', encoding='gbk', errors='ignore') as f:
                for line in f:
                    parts = line.strip().split('|')
                    # 支持一级行业代码（如 T01, T02）和二级行业代码（如 T010101）
                    if len(parts) >= 3 and parts[2].startswith('T') and len(parts[2]) >= 3:
                        hy_code = parts[2]
                        sector_stock_count[hy_code] = sector_stock_count.get(hy_code, 0) + 1
            
            # 记录未映射的代码，用于后续处理
            unmapped_codes = []
            
            for hy_code, count in sector_stock_count.items():
                # 尝试从映射表获取名称
                if hy_code in self.hy_code_map:
                    full_name = self.hy_code_map[hy_code]
                    parts = full_name.split('-', 1)
                    if len(parts) == 2:
                        first_level = parts[0]
                        second_level = parts[1]
                    else:
                        first_level = full_name
                        second_level = full_name
                else:
                    # 未映射的新代码，自动推断一级行业
                    first_level = self._infer_first_level(hy_code)
                    second_level = f"未知行业({hy_code[3:]})"
                    full_name = f"{first_level}-{second_level}"
                    unmapped_codes.append(hy_code)
                
                self.industry_sectors[hy_code] = SectorInfo(
                    sector_id=hy_code,
                    name=second_level,
                    show_name=full_name,
                    stock_count=count
                )
            
            # 如果有未映射的代码，打印提示
            if unmapped_codes:
                print(f"发现 {len(unmapped_codes)} 个未映射的行业代码: {unmapped_codes[:5]}...")
                print("建议手动添加到 hy_code_map.ini 配置文件中")
    
    def load_custom_sectors(self):
        blocknew_path = os.path.join(self.tdx_path, 'T0002', 'blocknew')
        if os.path.exists(blocknew_path):
            for filename in os.listdir(blocknew_path):
                if filename.endswith('.blk'):
                    sector_id = filename[:-4]
                    filepath = os.path.join(blocknew_path, filename)
                    info = self.parse_blk_file(filepath, sector_id)
                    if info:
                        if sector_id in ['zxg', 'zxgmore', 'tjg']:
                            self.custom_sectors[sector_id] = info
    
    def parse_blk_file(self, filepath, sector_id):
        stock_count = 0
        try:
            # 获取股票名称映射
            base_dbf_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'base.dbf')
            code_name_map = {}
            if os.path.exists(base_dbf_path):
                code_name_map = self.parse_dbf_for_names(base_dbf_path)
            
            with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
                seen_codes = set()
                for line in f:
                    line = line.strip()
                    if not line or len(line) < 6:
                        continue
                    code = line[-6:]
                    market = line[0]
                    
                    # 解析股票代码
                    if market == '1':
                        code = '6' + code[1:]
                    elif market == '0' or market == '3':
                        if len(code) == 6:
                            code = code
                    elif market == '2':
                        if len(code) == 6:
                            code = code
                    
                    # 去重并检查名称
                    if code in seen_codes:
                        continue
                    seen_codes.add(code)
                    
                    # 只统计能找到名称的股票
                    name = code_name_map.get(code, '未知')
                    if name != '未知':
                        stock_count += 1
        except Exception:
            pass
        
        custom_names = {
            'zxg': ('自选股', '自选股'),
            'zxgmore': ('自选股更多', '自选股更多'),
            'tjg': ('条件股', '条件股')
        }
        
        if sector_id in custom_names:
            name, show_name = custom_names[sector_id]
        else:
            name = sector_id
            show_name = sector_id
        
        return SectorInfo(sector_id, name, show_name, stock_count)
    
    def parse_sp_file(self, filepath, sector_id):
        name = sector_id
        show_name = sector_id
        stock_count = 0
        
        try:
            with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
                content = f.read()
                
                name_match = re.search(r'Name\s*=\s*([^\r\n]+)', content)
                if name_match:
                    name = name_match.group(1).strip()
                
                show_name_match = re.search(r'ShowName\s*=\s*([^\r\n]+)', content)
                if show_name_match:
                    show_name = show_name_match.group(1).strip()
                
                if show_name.startswith('CmdNum=') or not self.is_valid_chinese_name(show_name):
                    show_name = name
                
                matches = re.findall(r'GPSetCode_Code\d+=(\d)_(\d+)', content)
                stock_count = len(matches)
                
        except Exception as e:
            print(f"解析SP文件失败 {filepath}: {e}")
        
        return SectorInfo(sector_id, name, show_name, stock_count)
    
    def is_valid_chinese_name(self, text):
        if not text or len(text) < 2:
            return False
        if text.startswith('CmdNum='):
            return False
        chinese_count = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        return chinese_count >= 1
    
    def get_sector_type_info(self, sector_type):
        if sector_type == 'concept':
            return self.concept_sectors
        elif sector_type == 'industry':
            return self.industry_sectors
        elif sector_type == 'custom':
            return self.custom_sectors
        return {}
    
    def select_sectors_gui(self, parent=None):
        self.current_stock_listbox = None
        self.current_block_type = None
        self.current_sector_id = None
        self.selected_stocks = []
        self.selected_stocks_set = set()

        if parent is None:
            root = tk.Tk()
            root.title("板块选择")
            root.geometry("800x500")
            use_toplevel = False
        else:
            root = tk.Toplevel(parent)
            root.title("板块选择")
            root.geometry("800x500")
            use_toplevel = True

        main_frame = ttk.Frame(root, padding="5")
        main_frame.pack(fill=tk.BOTH, expand=True)

        notebook = ttk.Notebook(main_frame)

        concept_frame = ttk.Frame(notebook)
        industry_frame = ttk.Frame(notebook)
        custom_frame = ttk.Frame(notebook)

        notebook.add(concept_frame, text='概念板块')
        notebook.add(industry_frame, text='二级行业板块')
        notebook.add(custom_frame, text='自选板块')
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.create_block_panel(concept_frame, 'concept')
        self.create_block_panel(industry_frame, 'industry')
        self.create_block_panel(custom_frame, 'custom')

        bottom_frame = ttk.Frame(root, padding="5")
        bottom_frame.pack(fill=tk.X)

        self.selected_count_label = Label(bottom_frame, text="已选: 0 只股票")
        self.selected_count_label.pack(side=tk.LEFT, padx=10)

        clear_btn = ttk.Button(bottom_frame, text="清空已选", command=self.clear_selected_stocks)
        clear_btn.pack(side=tk.LEFT, padx=10)

        if use_toplevel:
            ok_btn = ttk.Button(bottom_frame, text="确定", command=lambda: self.select_sectors_from_dialog(root))
            ok_btn.pack(side=tk.RIGHT, padx=5)
            cancel_btn = ttk.Button(bottom_frame, text="取消", command=root.destroy)
            cancel_btn.pack(side=tk.RIGHT, padx=5)
            root.transient(parent)
            root.grab_set()
            root.wait_window()
        else:
            ok_btn = ttk.Button(bottom_frame, text="确定", command=lambda: self.select_sectors_from_dialog(root))
            ok_btn.pack(side=tk.RIGHT, padx=5)
            cancel_btn = ttk.Button(bottom_frame, text="取消", command=root.destroy)
            cancel_btn.pack(side=tk.RIGHT, padx=5)
            root.mainloop()

        return self.selected_sectors, {}

    def refresh_current_stock_list(self):
        if self.current_stock_listbox:
            for i in range(self.current_stock_listbox.size()):
                item = self.current_stock_listbox.get(i)
                parts = item.split(' - ')
                if len(parts) >= 2:
                    code = parts[0].strip()
                    if code in self.selected_stocks_set:
                        self.current_stock_listbox.selection_set(i)

    def clear_selected_stocks(self):
        self.selected_stocks = []
        self.selected_stocks_set = set()
        self.update_selected_count()
        self.refresh_current_stock_list()

    def update_selected_count(self):
        count = len(self.selected_stocks)
        self.selected_count_label.config(text=f"已选: {count} 只股票")

    def select_all_stocks(self, stock_listbox, block_type):
        """全选当前板块中的所有股票"""
        if stock_listbox.size() == 0:
            return
        for idx in range(stock_listbox.size()):
            item = stock_listbox.get(idx)
            parts = item.split(' - ')
            if len(parts) >= 2:
                code = parts[0].strip()
                name = parts[1].strip()
                if code not in self.selected_stocks_set:
                    self.selected_stocks.append((name, code))
                    self.selected_stocks_set.add(code)
                stock_listbox.selection_set(idx)
        self.update_selected_count()

    def deselect_all_stocks(self, stock_listbox):
        """取消全选当前板块中的所有股票"""
        if stock_listbox.size() == 0:
            return
        for idx in range(stock_listbox.size()):
            item = stock_listbox.get(idx)
            parts = item.split(' - ')
            if len(parts) >= 2:
                code = parts[0].strip()
                if code in self.selected_stocks_set:
                    self.selected_stocks_set.discard(code)
                    for i, (n, c) in enumerate(self.selected_stocks):
                        if c == code:
                            self.selected_stocks.pop(i)
                            break
                stock_listbox.selection_clear(idx)
        self.update_selected_count()

    def create_block_panel(self, parent, block_type):
        sectors = self.get_sector_type_info(block_type)

        left_frame = ttk.Frame(parent)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        Label(left_frame, text="板块列表").pack(pady=5)
        block_listbox = Listbox(left_frame, width=40, selectmode=SINGLE)
        block_listbox.pack(fill=tk.Y, expand=True)

        for sector_id in sorted(sectors.keys(), key=lambda x: sectors[x].show_name):
            info = sectors[sector_id]
            display_name = info.show_name if info.show_name else info.name
            block_listbox.insert(END, f"{display_name} ({info.stock_count}只)")

        right_frame = ttk.Frame(parent)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        Label(right_frame, text="股票列表（可多选）").pack(pady=5)

        stock_listbox = Listbox(right_frame, width=50, selectmode=MULTIPLE)
        stock_listbox.pack(fill=tk.BOTH, expand=True)
        stock_listbox.bind('<ButtonRelease-1>', self.on_stock_click)

        # 全选/取消全选按钮区域（放在股票列表下方）
        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        select_all_btn = ttk.Button(btn_frame, text="全选",
            command=lambda sl=stock_listbox, bt=block_type: self.select_all_stocks(sl, bt))
        select_all_btn.pack(side=tk.LEFT, padx=2)
        deselect_all_btn = ttk.Button(btn_frame, text="取消全选",
            command=lambda sl=stock_listbox: self.deselect_all_stocks(sl))
        deselect_all_btn.pack(side=tk.LEFT, padx=2)

        block_listbox.bind('<<ListboxSelect>>',
            lambda e, bt=block_type, bl=block_listbox, sl=stock_listbox:
            self.on_block_select(bt, bl, sl))

    def on_stock_click(self, event):
        stock_listbox = event.widget
        idx = stock_listbox.nearest(event.y)
        if idx < 0 or idx >= stock_listbox.size():
            return
        item = stock_listbox.get(idx)
        parts = item.split(' - ')
        if len(parts) >= 2:
            code = parts[0].strip()
            name = parts[1].strip()
            if code in self.selected_stocks_set:
                self.selected_stocks_set.discard(code)
                for i, (n, c) in enumerate(self.selected_stocks):
                    if c == code:
                        self.selected_stocks.pop(i)
                        break
                stock_listbox.selection_clear(idx)
            else:
                self.selected_stocks.append((name, code))
                self.selected_stocks_set.add(code)
                stock_listbox.selection_set(idx)
        self.update_selected_count()

    def on_block_select(self, block_type, block_listbox, stock_listbox):
        selected = block_listbox.curselection()
        if not selected:
            return

        item = block_listbox.get(selected[0])
        display_name = item.split(' (')[0]

        sectors = self.get_sector_type_info(block_type)
        target_sector_id = None
        for sector_id, info in sectors.items():
            info_name = info.show_name if info.show_name else info.name
            if info_name == display_name:
                target_sector_id = sector_id
                break

        if target_sector_id is None:
            return

        if self.current_stock_listbox is stock_listbox and self.current_block_type == block_type:
            if self.current_sector_id == target_sector_id:
                return

        self.current_stock_listbox = stock_listbox
        self.current_block_type = block_type
        self.current_sector_id = target_sector_id

        stock_listbox.delete(0, END)
        stocks = self.get_stocks_in_sector(block_type, target_sector_id)
        for code, name in stocks:
            stock_listbox.insert(END, f"{code} - {name}")

        for idx in range(stock_listbox.size()):
            item = stock_listbox.get(idx)
            parts = item.split(' - ')
            if len(parts) >= 2:
                code = parts[0].strip()
                if code in self.selected_stocks_set:
                    stock_listbox.selection_set(idx)

    def get_stocks_in_sector(self, sector_type, sector_id):
        stocks = []
        
        if sector_type == 'industry':
            tdxhy_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'tdxhy.cfg')
            base_dbf_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'base.dbf')
            
            code_name_map = {}
            if os.path.exists(base_dbf_path):
                code_name_map = self.parse_dbf_for_names(base_dbf_path)
            
            if os.path.exists(tdxhy_path):
                with open(tdxhy_path, 'r', encoding='gbk', errors='ignore') as f:
                    for line in f:
                        parts = line.strip().split('|')
                        if len(parts) >= 3 and parts[2] == sector_id:
                            market = parts[0]
                            code = parts[1]
                            if market == '1':
                                code = '6' + code[1:] if len(code) > 1 else code
                            name = code_name_map.get(code, '未知')
                            stocks.append((code, name))
        
        elif sector_type == 'concept':
            sp_path = os.path.join(self.tdx_path, 'T0002', 'cloud_dax', f"{sector_id}.sp")
            base_dbf_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'base.dbf')

            code_name_map = {}
            if os.path.exists(base_dbf_path):
                code_name_map = self.parse_dbf_for_names(base_dbf_path)

            if os.path.exists(sp_path):
                seen_codes = set()
                with open(sp_path, 'r', encoding='gbk', errors='ignore') as f:
                    content = f.read()
                    matches = re.findall(r'GPSetCode_Code\d+=(\d)_(\d+)', content)
                    for market, code in matches:
                        if len(code) >= 6:
                            code = code[-6:]
                            if market == '1':
                                code = '6' + code[1:]
                            if code in seen_codes:
                                continue
                            seen_codes.add(code)
                            name = code_name_map.get(code, '未知')
                            stocks.append((code, name))
        
        elif sector_type == 'custom':
            blk_path = os.path.join(self.tdx_path, 'T0002', 'blocknew', f"{sector_id}.blk")
            base_dbf_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'base.dbf')

            code_name_map = {}
            if os.path.exists(base_dbf_path):
                code_name_map = self.parse_dbf_for_names(base_dbf_path)

            if os.path.exists(blk_path):
                seen_codes = set()
                with open(blk_path, 'r', encoding='gbk', errors='ignore') as f:
                    for line in f:
                        line = line.strip()
                        if not line or len(line) < 6:
                            continue
                        code = line[-6:]
                        market = line[0]
                        if market == '1':
                            code = '6' + code[1:]
                        elif market == '0' or market == '3':
                            if len(code) == 6:
                                code = code
                        elif market == '2':
                            if len(code) == 6:
                                code = code
                        if code in seen_codes:
                            continue
                        seen_codes.add(code)
                        name = code_name_map.get(code, '未知')
                        if name != '未知':
                            stocks.append((code, name))

        return stocks
    
    def parse_dbf_for_names(self, filepath):
        code_name_map = {}
        try:
            infoharbor_code_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'infoharbor_ex.code')
            if os.path.exists(infoharbor_code_path):
                code_name_map = self.parse_infoharbor_code(infoharbor_code_path)
                if code_name_map:
                    return code_name_map
        except Exception as e:
            print(f"从infoharbor_ex.code获取股票名称失败: {e}")

        try:
            ds_stk_path = os.path.join(self.tdx_path, 'T0002', 'hq_cache', 'ds_stk.dat')
            if os.path.exists(ds_stk_path):
                code_name_map = self.parse_ds_stk_for_names(ds_stk_path)
                if code_name_map:
                    return code_name_map
        except Exception as e:
            print(f"从ds_stk.dat获取股票名称失败: {e}")

        try:
            with open(filepath, 'rb') as f:
                header = f.read(32)
                if len(header) < 32:
                    return code_name_map

                num_records = int.from_bytes(header[4:8], 'little')
                header_len = int.from_bytes(header[8:10], 'little')
                record_len = int.from_bytes(header[10:12], 'little')

                f.seek(header_len)

                for _ in range(num_records):
                    record = f.read(record_len)
                    if len(record) < record_len:
                        break

                    if record[0] == 0x2A:
                        continue

                    code = record[0:6].decode('ascii', errors='ignore').strip()
                    name = record[16:32].decode('gbk', errors='ignore').strip()

                    if code and name:
                        code_name_map[code] = name
        except Exception as e:
            print(f"解析DBF失败: {e}")
        return code_name_map

    def parse_infoharbor_code(self, filepath):
        code_name_map = {}
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            text = content.decode('gbk', errors='ignore')
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                parts = line.split('|')
                if len(parts) >= 2:
                    code = parts[0].strip()
                    name = parts[1].strip()
                    if len(code) >= 6 and name:
                        code_name_map[code] = name
        except Exception as e:
            print(f"解析infoharbor_ex.code失败: {e}")
        return code_name_map

    def parse_ds_stk_for_names(self, filepath):
        code_name_map = {}
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            text = content.decode('gbk', errors='ignore')
            lines = text.split('\n')
            for line in lines:
                if not line.strip():
                    continue
                import re
                pattern = re.compile(r'(600\d{3}|000\d{3}|300\d{3}|200\d{3}|688\d{3})[^\u4e00-\u9fff]*([\u4e00-\u9fff·]+)')
                matches = pattern.findall(line)
                for code, name in matches:
                    code_name_map[code] = name
        except Exception as e:
            print(f"解析ds_stk.dat失败: {e}")
        return code_name_map
    
    def select_sectors_from_dialog(self, root):
        if self.current_stock_listbox:
            for idx in self.current_stock_listbox.curselection():
                item = self.current_stock_listbox.get(idx)
                parts = item.split(' - ')
                if len(parts) >= 2:
                    code = parts[0].strip()
                    name = parts[1].strip()
                    if code not in self.selected_stocks_set:
                        self.selected_stocks.append((name, code))
                        self.selected_stocks_set.add(code)
        self.selected_sectors = list(self.selected_stocks)
        root.destroy()
        return self.selected_sectors, {}

    def get_selected_sectors(self):
        return self.selected_sectors

def main():
    print("正在读取通达信板块数据...")
    
    selector = SectorListSelector('C:\\zd_huatai')
    
    print(f"\n概念板块数量: {len(selector.concept_sectors)}")
    print(f"二级行业板块数量: {len(selector.industry_sectors)}")
    print(f"自选板块数量: {len(selector.custom_sectors)}")
    
    print("\n概念板块示例（显示可读名称）:")
    for i, (sector_id, info) in enumerate(list(selector.concept_sectors.items())[:5]):
        display_name = info.show_name if info.show_name else info.name
        print(f"  {display_name} ({info.stock_count}只股票)")
    
    print("\n二级行业板块示例:")
    for i, (sector_id, info) in enumerate(list(selector.industry_sectors.items())[:8]):
        display_name = info.show_name if info.show_name else info.name
        print(f"  {display_name} ({info.stock_count}只股票)")
    
    print("\n自选板块:")
    for sector_id, info in selector.custom_sectors.items():
        display_name = info.show_name if info.show_name else info.name
        print(f"  {display_name} ({info.stock_count}只股票)")
    
    print("\n" + "="*50)
    print("启动GUI选择界面...")
    
    selected, details = selector.select_sectors_gui()
    
    print("\n用户选择的板块:")
    for name, code in selected:
        print(f"  {name} ({code})")
    
    return selected, details

if __name__ == "__main__":
    selected_sectors, sector_details = main()
    print(f"\n最终返回结果:")
    print(f"  选择的股票数量: {len(selected_sectors)}")
