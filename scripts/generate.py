#!/usr/bin/env python3
"""
中国古代官职架构可视化 - 静态网站生成器

用法：
  python3 scripts/generate.py          # 生成所有朝代页面
  python3 scripts/generate.py 清       # 只生成清朝页面

数据源：data/*.json
输出：dist/
"""

import json
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / 'data'
DIST_DIR = BASE_DIR / 'dist'

CDN = {
    'bootstrap_css': 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
    'echarts': 'https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js',
    'bootstrap_js': 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js',
}

# 各朝主要年号（用于甘特图年号行）
EMPEROR_ERAS = [
    # 汉 西汉 (-206-9)
    ("汉·建元", -140, -135), ("汉·元光", -134, -129), ("汉·元朔", -128, -123),
    ("汉·元狩", -122, -117), ("汉·元鼎", -116, -111), ("汉·元封", -110, -105),
    ("汉·太初", -104, -101), ("汉·天汉", -100, -97), ("汉·太始", -96, -93),
    ("汉·征和", -92, -89), ("汉·后元", -88, -87),
    ("汉·始元", -86, -81), ("汉·元凤", -80, -75), ("汉·元平", -74, -74),
    ("汉·本始", -73, -70), ("汉·地节", -69, -66), ("汉·元康", -65, -62),
    ("汉·神爵", -61, -58), ("汉·五凤", -57, -54), ("汉·甘露", -53, -50),
    ("汉·黄龙", -49, -49),
    ("汉·初元", -48, -44), ("汉·永光", -43, -39), ("汉·建昭", -38, -34),
    ("汉·竟宁", -33, -33),
    ("汉·建始", -32, -28), ("汉·河平", -27, -24), ("汉·阳朔", -23, -20),
    ("汉·鸿嘉", -19, -16), ("汉·永始", -15, -12), ("汉·元延", -11, -8),
    ("汉·绥和", -7, -6), ("汉·建平", -5, -2), ("汉·元寿", -1, 1),
    ("汉·元始", 2, 5), ("汉·居摄", 6, 8), ("汉·初始", 8, 8),
    # 汉 新 (9-23)
    ("汉·始建国", 9, 13), ("汉·天凤", 14, 19), ("汉·地皇", 20, 23),
    # 汉 更始 (23-25)
    ("汉·更始", 23, 25),
    # 汉 东汉 (25-220)
    ("汉·建武", 25, 55), ("汉·建武中元", 56, 57),
    ("汉·永平", 58, 75),
    ("汉·建初", 76, 83), ("汉·元和", 84, 86), ("汉·章和", 87, 88),
    ("汉·永元", 89, 104), ("汉·元兴", 105, 105), ("汉·延平", 106, 106),
    ("汉·永初", 107, 113), ("汉·元初", 114, 119), ("汉·永宁", 120, 121),
    ("汉·建光", 121, 121), ("汉·延光", 122, 125),
    ("汉·永建", 126, 131), ("汉·阳嘉", 132, 135), ("汉·永和", 136, 141),
    ("汉·汉安", 142, 143), ("汉·建康", 144, 144),
    ("汉·永嘉", 145, 145), ("汉·本初", 146, 146),
    ("汉·建和", 147, 149), ("汉·和平", 150, 150),
    ("汉·元嘉", 151, 152), ("汉·永兴", 153, 154), ("汉·永寿", 155, 157),
    ("汉·延熹", 158, 166), ("汉·永康", 167, 167),
    ("汉·建宁", 168, 171), ("汉·熹平", 172, 177),
    ("汉·光和", 178, 183), ("汉·中平", 184, 188),
    ("汉·光熹", 189, 189), ("汉·昭宁", 189, 189), ("汉·永汉", 189, 189),
    ("汉·初平", 190, 193), ("汉·兴平", 194, 195),
    ("汉·建安", 196, 219), ("汉·延康", 220, 220),
    # 三国 (220-280)
    ("三国·黄初", 220, 226), ("三国·太和", 227, 232), ("三国·青龙", 233, 236),
    ("三国·景初", 237, 239), ("三国·正始", 240, 248), ("三国·嘉平", 249, 254),
    ("三国·甘露", 256, 259), ("三国·景元", 260, 263), ("三国·咸熙", 264, 265),
    ("三国·章武", 221, 223), ("三国·建兴", 223, 237), ("三国·延熙", 238, 257),
    ("三国·景耀", 258, 262), ("三国·炎兴", 263, 263),
    ("三国·黄武", 222, 228), ("三国·黄龙", 229, 231), ("三国·嘉禾", 232, 237),
    ("三国·赤乌", 238, 249), ("三国·太元", 251, 251), ("三国·神凤", 252, 252),
    ("三国·五凤", 254, 255), ("三国·太平", 256, 257), ("三国·永安", 258, 263),
    ("三国·宝鼎", 266, 268), ("三国·建衡", 269, 271),
    ("三国·凤凰", 272, 273), ("三国·天册", 274, 275), ("三国·天玺", 276, 276),
    ("三国·天纪", 277, 280),
    # 晋 西晋 (265-316)
    ("晋·泰始", 265, 274), ("晋·咸宁", 275, 279),     ("晋·太康", 280, 289),
    ("晋·太熙", 290, 290), ("晋·永平", 290, 290), ("晋·元康", 291, 299),
    ("晋·永康", 300, 300), ("晋·永宁", 301, 301), ("晋·太安", 302, 302),
    ("晋·永安", 303, 303), ("晋·永兴", 304, 305),
    ("晋·光熙", 306, 306), ("晋·永嘉", 307, 312), ("晋·建兴", 313, 316),
    # 晋 东晋 (317-420)
    ("晋·建武", 317, 317), ("晋·大兴", 318, 321), ("晋·永昌", 322, 322),
    ("晋·太宁", 323, 325),
    ("晋·咸和", 326, 334), ("晋·咸康", 335, 342), ("晋·建元", 343, 344),
    ("晋·永和", 345, 356), ("晋·升平", 357, 361),
    ("晋·隆和", 362, 362), ("晋·兴宁", 363, 365), ("晋·太和", 366, 370),
    ("晋·咸安", 371, 372), ("晋·宁康", 373, 375), ("晋·太元", 376, 396),
    ("晋·隆安", 397, 401), ("晋·元兴", 402, 404), ("晋·义熙", 405, 418),
    ("晋·元熙", 419, 420),
    # 南北朝 (420-589)
    ("南北朝·永初", 420, 422), ("南北朝·景平", 423, 424),
    ("南北朝·元嘉", 424, 452), ("南北朝·孝建", 454, 456),
    ("南北朝·大明", 457, 464), ("南北朝·永光", 465, 465),
    ("南北朝·景和", 465, 465), ("南北朝·泰始", 466, 471),
    ("南北朝·泰豫", 472, 472), ("南北朝·元徽", 473, 476),
    ("南北朝·升明", 477, 479),
    ("南北朝·建元", 479, 482), ("南北朝·永明", 483, 493),
    ("南北朝·隆昌", 494, 494), ("南北朝·延兴", 494, 494),
    ("南北朝·建武", 495, 498), ("南北朝·永泰", 498, 498),
    ("南北朝·中兴", 501, 501),
    ("南北朝·天监", 502, 519), ("南北朝·普通", 520, 526),
    ("南北朝·大通", 527, 528), ("南北朝·中大通", 529, 534),
    ("南北朝·大同", 535, 545), ("南北朝·中大同", 546, 546),
    ("南北朝·太清", 547, 549),
    ("南北朝·永定", 557, 559), ("南北朝·天嘉", 560, 565),
    ("南北朝·天康", 566, 566), ("南北朝·光大", 567, 568),
    ("南北朝·太建", 569, 582), ("南北朝·至德", 583, 586),
    ("南北朝·祯明", 587, 589),
    ("南北朝·登国", 386, 395), ("南北朝·皇始", 396, 398),
    ("南北朝·天兴", 398, 404), ("南北朝·天赐", 404, 409),
    ("南北朝·永兴", 409, 413), ("南北朝·神瑞", 414, 415),
    ("南北朝·泰常", 416, 423),
    ("南北朝·始光", 424, 427), ("南北朝·神麚", 428, 431),
    ("南北朝·延和", 432, 434), ("南北朝·太延", 435, 439),
    ("南北朝·太平真君", 440, 450), ("南北朝·正平", 451, 451),
    ("南北朝·承平", 452, 452),
    ("南北朝·兴安", 452, 453), ("南北朝·兴光", 454, 454),
    ("南北朝·太安", 455, 459), ("南北朝·和平", 460, 465),
    ("南北朝·天安", 466, 466), ("南北朝·皇兴", 467, 471),
    ("南北朝·延兴", 472, 476), ("南北朝·承明", 476, 476),
    ("南北朝·太和", 477, 499),
    ("南北朝·景明", 500, 503), ("南北朝·正始", 504, 508),
    ("南北朝·永平", 509, 511), ("南北朝·延昌", 512, 515),
    ("南北朝·熙平", 516, 517), ("南北朝·神龟", 518, 519),
    ("南北朝·正光", 520, 524), ("南北朝·孝昌", 525, 527),
    ("南北朝·武泰", 528, 528), ("南北朝·建义", 528, 528),
    ("南北朝·永安", 528, 529), ("南北朝·中兴", 530, 531),
    ("南北朝·普泰", 531, 531), ("南北朝·太昌", 532, 532),
    ("南北朝·永熙", 532, 534),
    ("南北朝·天平", 534, 537), ("南北朝·元象", 538, 538),
    ("南北朝·兴和", 539, 542), ("南北朝·武定", 543, 549),
    ("南北朝·天保", 550, 559), ("南北朝·乾明", 560, 560),
    ("南北朝·皇建", 560, 560), ("南北朝·太宁", 561, 561),
    ("南北朝·河清", 562, 564), ("南北朝·天统", 565, 568),
    ("南北朝·武平", 569, 576), ("南北朝·隆化", 576, 576),
    ("南北朝·承光", 577, 577),
    ("南北朝·大统", 535, 551),
    ("南北朝·武成", 559, 559), ("南北朝·保定", 560, 565),
    ("南北朝·天和", 566, 571), ("南北朝·建德", 572, 577),
    ("南北朝·宣政", 578, 578), ("南北朝·大成", 579, 579),
    ("南北朝·大象", 579, 580), ("南北朝·大定", 581, 581),
    # 隋 (581-618)
    ("隋·开皇", 581, 600), ("隋·仁寿", 601, 604), ("隋·大业", 605, 618),
    # 唐 (618-907)
    ("唐·武德", 618, 626), ("唐·贞观", 627, 649), ("唐·永徽", 650, 655),
    ("唐·显庆", 656, 660), ("唐·龙朔", 661, 663), ("唐·麟德", 664, 665),
    ("唐·乾封", 666, 666), ("唐·总章", 667, 668), ("唐·咸亨", 669, 670),
    ("唐·上元", 671, 674), ("唐·仪凤", 675, 676), ("唐·调露", 677, 678),
    ("唐·永隆", 679, 679), ("唐·开耀", 680, 680), ("唐·永淳", 681, 682),
    ("唐·弘道", 682, 682),
    ("唐·嗣圣", 683, 683), ("唐·文明", 684, 684), ("唐·光宅", 684, 684),
    ("唐·垂拱", 685, 687), ("唐·永昌", 688, 688), ("唐·载初", 689, 690),
    ("唐·天授", 690, 691), ("唐·如意", 692, 692), ("唐·长寿", 693, 694),
    ("唐·延载", 695, 695), ("唐·证圣", 695, 695), ("唐·天册万岁", 696, 696),
    ("唐·万岁通天", 696, 697), ("唐·神功", 697, 697),
    ("唐·圣历", 698, 699), ("唐·久视", 700, 700), ("唐·大足", 701, 701),
    ("唐·长安", 701, 704), ("唐·神龙", 705, 706), ("唐·景龙", 707, 709),
    ("唐·景云", 710, 710), ("唐·太极", 711, 711), ("唐·延和", 711, 711),
    ("唐·先天", 712, 712), ("唐·开元", 713, 741), ("唐·天宝", 742, 756),
    ("唐·至德", 757, 757), ("唐·乾元", 758, 759), ("唐·上元", 760, 760),
    ("唐·宝应", 761, 762), ("唐·广德", 763, 763), ("唐·永泰", 764, 764),
    ("唐·大历", 765, 779), ("唐·建中", 780, 782), ("唐·兴元", 783, 783),
    ("唐·贞元", 784, 804), ("唐·永贞", 805, 805), ("唐·元和", 806, 820),
    ("唐·长庆", 821, 823), ("唐·宝历", 824, 826), ("唐·大和", 827, 835),
    ("唐·开成", 836, 840), ("唐·会昌", 841, 846), ("唐·大中", 847, 859),
    ("唐·咸通", 860, 873), ("唐·乾符", 874, 879), ("唐·广明", 880, 880),
    ("唐·中和", 881, 884), ("唐·光启", 885, 887), ("唐·文德", 888, 888),
    ("唐·龙纪", 889, 889), ("唐·大顺", 890, 891), ("唐·景福", 892, 893),
    ("唐·乾宁", 894, 897), ("唐·光化", 898, 900), ("唐·天复", 901, 903),
    ("唐·天祐", 904, 907),
    # 五代十国 (907-960)
    ("五代·开平", 907, 910), ("五代·乾化", 911, 912),
    ("五代·凤历", 913, 914), ("五代·贞明", 915, 920), ("五代·龙德", 921, 923),
    ("五代·同光", 923, 925), ("五代·天成", 926, 929), ("五代·长兴", 930, 932),
    ("五代·应顺", 933, 933), ("五代·清泰", 934, 935),
    ("五代·天福", 936, 941), ("五代·开运", 942, 946),
    ("五代·乾祐", 947, 950),
    ("五代·广顺", 951, 953), ("五代·显德", 954, 959),
    # 宋 (960-1279)
    ("宋·建隆", 960, 962), ("宋·乾德", 963, 967), ("宋·开宝", 968, 975),
    ("宋·太平兴国", 976, 983), ("宋·雍熙", 984, 986), ("宋·端拱", 987, 988),
    ("宋·淳化", 989, 993), ("宋·至道", 994, 997),
    ("宋·咸平", 998, 1003), ("宋·景德", 1004, 1007), ("宋·大中祥符", 1008, 1016),
    ("宋·天禧", 1017, 1021), ("宋·乾兴", 1022, 1022),
    ("宋·天圣", 1023, 1031), ("宋·明道", 1032, 1033), ("宋·景祐", 1034, 1037),
    ("宋·宝元", 1038, 1039), ("宋·康定", 1040, 1040), ("宋·庆历", 1041, 1048),
    ("宋·皇祐", 1049, 1053), ("宋·至和", 1054, 1055), ("宋·嘉祐", 1056, 1063),
    ("宋·治平", 1064, 1067), ("宋·熙宁", 1068, 1077), ("宋·元丰", 1078, 1085),
    ("宋·元祐", 1086, 1093), ("宋·绍圣", 1094, 1097), ("宋·元符", 1098, 1100),
    ("宋·建中靖国", 1101, 1101), ("宋·崇宁", 1102, 1106),
    ("宋·大观", 1107, 1110), ("宋·政和", 1111, 1117), ("宋·重和", 1118, 1118),
    ("宋·宣和", 1119, 1125),
    ("宋·靖康", 1126, 1127),
    ("宋·建炎", 1127, 1130), ("宋·绍兴", 1131, 1162),
    ("宋·隆兴", 1163, 1164), ("宋·乾道", 1165, 1173), ("宋·淳熙", 1174, 1189),
    ("宋·绍熙", 1190, 1194), ("宋·庆元", 1195, 1200), ("宋·嘉泰", 1201, 1204),
    ("宋·开禧", 1205, 1207), ("宋·嘉定", 1208, 1224),
    ("宋·宝庆", 1225, 1227), ("宋·绍定", 1228, 1233), ("宋·端平", 1234, 1236),
    ("宋·嘉熙", 1237, 1240), ("宋·淳祐", 1241, 1252), ("宋·宝祐", 1253, 1258),
    ("宋·开庆", 1259, 1259), ("宋·景定", 1260, 1264),
    ("宋·咸淳", 1265, 1274), ("宋·德祐", 1275, 1276),
    ("宋·景炎", 1276, 1278), ("宋·祥兴", 1278, 1279),
    # 元 (1271-1368)
    ("元·中统", 1260, 1263), ("元·至元", 1264, 1294),
    ("元·元贞", 1295, 1296), ("元·大德", 1297, 1307),
    ("元·至大", 1308, 1311), ("元·皇庆", 1312, 1313), ("元·延祐", 1314, 1320),
    ("元·至治", 1321, 1323), ("元·泰定", 1324, 1327), ("元·致和", 1328, 1328),
    ("元·天顺", 1328, 1328), ("元·天历", 1329, 1329), ("元·至顺", 1330, 1332),
    ("元·元统", 1333, 1334), ("元·至元", 1335, 1340), ("元·至正", 1341, 1368),
    # 明 (1368-1644)
    ("明·洪武", 1368, 1398), ("明·建文", 1399, 1402), ("明·永乐", 1403, 1424),
    ("明·洪熙", 1425, 1425), ("明·宣德", 1426, 1435), ("明·正统", 1436, 1449),
    ("明·景泰", 1450, 1456), ("明·天顺", 1457, 1464), ("明·成化", 1465, 1487),
    ("明·弘治", 1488, 1505), ("明·正德", 1506, 1521), ("明·嘉靖", 1522, 1566),
    ("明·隆庆", 1567, 1572), ("明·万历", 1573, 1620), ("明·泰昌", 1620, 1620),
    ("明·天启", 1621, 1627), ("明·崇祯", 1628, 1644),
    # 清 (1644-1912)
    ("清·顺治", 1644, 1661), ("清·康熙", 1662, 1722), ("清·雍正", 1723, 1735),
    ("清·乾隆", 1736, 1795), ("清·嘉庆", 1796, 1820), ("清·道光", 1821, 1850),
    ("清·咸丰", 1851, 1861), ("清·同治", 1862, 1874), ("清·光绪", 1875, 1908),
    ("清·宣统", 1909, 1912),
]

DYNASTY_PERIODS = [
    ("夏", -2070, -1600), ("商", -1600, -1046), ("周", -1046, -221),
    ("秦", -221, -207), ("汉", -206, 220),
    ("三国·晋·南北朝", 220, 589),
    ("隋", 589, 618), ("唐", 618, 907), ("五代十国", 907, 960),
    ("宋", 960, 1279), ("元", 1271, 1368), ("明", 1368, 1644), ("清", 1644, 1912),
]


def load_dynasty_data(name):
    path = DATA_DIR / f'{name}.json'
    if not path.exists():
        print(f'  ❌ 未找到数据文件: {path}')
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


CSS = '''
    :root { --red: #8B0000; --gold: #B8860B; --gold-light: #DAA520; --cream: #FFF8DC; --parchment: #F5F0E1; --dark: #3C2415; --wood: #5C3A21; --border: #C4A97D; }
    body { font-family: "Noto Serif SC", "Source Han Serif SC", "SimSun", "STSong", serif; color: var(--dark); background: var(--cream); }
    .dynasty-header { background: linear-gradient(135deg, var(--red), #B22222, var(--red)); color: var(--gold-light); padding: 2rem 0; text-align: center; border-bottom: 4px solid var(--gold); position: relative; }
    .dynasty-header h1 { font-size: 3rem; font-weight: 700; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); letter-spacing: 0.5em; }
    .dynasty-header .period { font-size: 1.2rem; color: #FFD700; letter-spacing: 0.3em; }
    .dynasty-header .subtitle { font-size: 1rem; color: #FFE4B5; opacity: 0.9; }
    .nav-tabs { border-bottom: 2px solid var(--gold); justify-content: center; background: var(--parchment); padding-top: 0.5rem; }
    .nav-tabs .nav-link { color: var(--wood); border: 1px solid transparent; border-radius: 8px 8px 0 0; padding: 0.8rem 1.8rem; font-size: 1.1rem; transition: all 0.3s; cursor: pointer; }
    .nav-tabs .nav-link:hover { border-color: var(--border) var(--border) transparent; background: rgba(184,134,11,0.08); }
    .nav-tabs .nav-link.active { color: var(--red); background: var(--cream); border-color: var(--gold) var(--gold) var(--cream); font-weight: 700; }
    .tab-content { background: var(--cream); border: 1px solid var(--border); border-top: none; border-radius: 0 0 8px 8px; padding: 2rem; min-height: 500px; overflow: hidden; }
    .tab-pane { display: none; }
    .tab-pane.active { display: block; }
    .overview-card { background: linear-gradient(135deg, #FFFDF5, var(--cream)); border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem; margin-bottom: 2rem; }
    .overview-card .label { color: var(--red); font-weight: 600; min-width: 80px; }
    .rank-table { width: 100%; border-collapse: collapse; }
    .rank-table th { background: var(--red); color: var(--gold-light); padding: 12px 16px; font-weight: 600; text-align: center; border: 1px solid var(--red); }
    .rank-table td { padding: 10px 16px; border: 1px solid var(--border); text-align: center; vertical-align: middle; }
    .rank-table tr:nth-child(even) { background: rgba(184,134,11,0.05); }
    .rank-table tr:hover { background: rgba(139,0,0,0.06); }
    .rank-badge { display: inline-block; background: var(--red); color: var(--gold-light); padding: 2px 12px; border-radius: 4px; font-weight: 700; font-size: 0.9rem; }
    #salary-chart { width: 100%; height: 500px; }
    .info-card { background: #FFFDF5; border: 1px solid var(--border); border-radius: 8px; padding: 1rem; margin-bottom: 1rem; }
    .info-card .label { color: var(--red); font-weight: 600; }
    .note { color: #888; font-size: 0.85rem; }
    .back-link { color: var(--gold-light); text-decoration: none; position: absolute; left: 2rem; top: 50%; transform: translateY(-50%); }
    .back-link:hover { color: #FFD700; }

    /* ===== 树形组织架构图 ===== */
    .tree { text-align: center; padding: 20px 0; white-space: nowrap; }
    .tree ul { list-style: none; margin: 0; padding: 0; padding-top: 20px; position: relative; }
    .tree > ul { display: inline-block; text-align: center; white-space: normal; }
    .tree li { display: inline-block; vertical-align: top; text-align: center; padding: 20px 6px 0 6px; position: relative; white-space: nowrap; }
    .tree li::before, .tree li::after { content: ''; position: absolute; top: 0; right: 50%; border-top: 2px solid var(--gold); width: 50%; height: 20px; }
    .tree li::after { right: auto; left: 50%; border-left: 2px solid var(--gold); }
    .tree li:only-child::after, .tree li:only-child::before { display: none; }
    .tree li:only-child { padding-top: 0; }
    .tree li:first-child::before, .tree li:last-child::after { border: 0 none; }
    .tree li:last-child::before { border-right: 2px solid var(--gold); border-radius: 0 5px 0 0; }
    .tree li:first-child::after { border-radius: 5px 0 0 0; }
    .tree ul ul::before { content: ''; position: absolute; top: 0; left: 50%; border-left: 2px solid var(--gold); width: 0; height: 20px; }
    .tree .node { display: inline-block; border: 2px solid var(--gold); border-radius: 8px; padding: 0; text-decoration: none; position: relative; transition: all 0.3s; min-width: 80px; max-width: 180px; }
    .tree .node-group { border: 2px dashed var(--gold); background: rgba(184,134,11,0.08); min-width: 110px; max-width: 220px; overflow: hidden; }
    .tree .node-dept { border: 2px solid var(--gold); background: #FFFDF5; min-width: 110px; max-width: 200px; overflow: hidden; }
    .tree .node-group:hover, .tree .node-dept:hover { transform: translateY(-1px); box-shadow: 0 2px 8px rgba(184,134,11,0.25); }
    .tree .node .node-title { background: var(--red); color: var(--gold-light); padding: 6px 12px; border-radius: 6px 6px 0 0; font-weight: 700; font-size: 14px; }
    .tree .node-group .node-title { background: linear-gradient(135deg, var(--gold), #A07708); color: var(--cream); font-weight: 700; font-size: 14px; letter-spacing: 0.1em; padding: 8px 12px; }
    .tree .node-dept .node-title { background: linear-gradient(135deg, #C8951F, #8B6914); color: var(--cream); font-weight: 700; font-size: 14px; padding: 7px 12px; }
    .tree .node .node-sub { padding: 4px 8px; font-size: 11px; color: var(--wood); background: #FFFDF5; border-radius: 0 0 6px 6px; }
    .tree .node-group .node-sub { background: rgba(255,248,220,0.7); color: var(--gold); font-weight: 600; font-size: 11px; padding: 5px 10px 7px; border-top: 1px dashed rgba(184,134,11,0.4); }
    .tree .node-dept .node-sub { background: #FFF8E7; color: var(--wood); font-weight: 600; font-size: 11px; padding: 4px 10px 6px; border-top: 1px solid rgba(184,134,11,0.3); }
    .tree .node:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(139,0,0,0.2); }
    .tree .node .toggle { cursor: pointer; user-select: none; display: inline-block; margin-left: 4px; font-size: 12px; color: var(--gold-light); }
    .tree .node .toggle:hover { color: #FFD700; }
    .tree li.collapsed > ul { display: none; }
    .tree-legend { text-align: center; font-size: 0.85rem; color: var(--wood); margin-bottom: 1rem; }
    .tree-legend .legend-item { display: inline-block; width: 32px; height: 18px; vertical-align: middle; margin: 0 2px; }
    .tree-legend .legend-group { background: linear-gradient(180deg, var(--gold) 55%, rgba(255,248,220,0.7) 55%); border: 2px dashed var(--gold); border-radius: 4px; }
    .tree-legend .legend-dept { background: linear-gradient(180deg, #C8951F 55%, #FFF8E7 55%); border: 2px solid var(--gold); border-radius: 4px; }
    .tree-legend .legend-pos { background: linear-gradient(180deg, var(--red) 55%, #FFFDF5 55%); border: 2px solid var(--gold); border-radius: 4px; }

    /* ===== 官职信息弹窗 ===== */
    #pos-tooltip { display: none; position: fixed; z-index: 9999; background: #FFFDF5; border: 2px solid var(--gold); border-radius: 10px; padding: 0; max-width: 380px; min-width: 250px; box-shadow: 0 8px 30px rgba(0,0,0,0.2); }
    #pos-tooltip .tip-footer { padding: 8px 14px; text-align: center; border-top: 1px dashed var(--border); cursor: pointer; color: var(--gold); font-size: 0.8rem; transition: background 0.2s; }
    #pos-tooltip .tip-footer:hover { background: rgba(184,134,11,0.08); color: var(--red); text-decoration: underline; }
    #pos-tooltip .tip-header { background: var(--red); color: var(--gold-light); padding: 10px 14px; border-radius: 8px 8px 0 0; font-weight: 700; font-size: 1rem; display: flex; justify-content: space-between; align-items: center; }
    #pos-tooltip .tip-modern { display: inline-block; background: var(--gold); color: #FFF; font-size: 0.8rem; padding: 2px 10px; border-radius: 10px; font-weight: normal; }
    #pos-tooltip .tip-desc { padding: 10px 14px 6px; font-size: 0.88rem; color: var(--wood); border-bottom: 1px dashed var(--border); }
    #pos-tooltip .tip-evolution { padding: 8px 14px 12px; font-size: 0.82rem; }
    #pos-tooltip .tip-evolution .evo-row { display: flex; padding: 2px 0; }
    #pos-tooltip .tip-evolution .evo-dynasty { color: var(--red); font-weight: 600; min-width: 50px; flex-shrink: 0; }
    #pos-tooltip .tip-evolution .evo-desc { color: var(--dark); }
    #pos-tooltip .tip-none { padding: 14px; color: #999; font-size: 0.85rem; text-align: center; }
    .node[data-pos] { cursor: pointer; }
    .rank-table td[data-pos] { cursor: pointer; }
    .pos-tag { cursor: pointer; padding: 0 2px; border-radius: 3px; transition: all 0.15s; white-space: nowrap; }
    .pos-tag:hover { background: rgba(139,0,0,0.1); text-decoration: underline; text-decoration-color: var(--gold); text-underline-offset: 2px; }
    .node[data-pos]:hover .node-title { background: #B22222 !important; }

    .rank-cat-btn { background: var(--cream); color: var(--wood); border: 1px solid var(--border); padding: 6px 18px; font-size: 0.95rem; font-family: inherit; border-radius: 6px; cursor: pointer; transition: all 0.3s; }
    .rank-cat-btn:hover { border-color: var(--gold); background: rgba(184,134,11,0.1); }
    .rank-cat-btn.active { background: var(--red); color: var(--gold-light); border-color: var(--red); font-weight: 700; }

    .history-timeline { position: relative; padding: 0; }
    .history-timeline .era { margin-bottom: 2rem; border-left: 3px solid var(--gold); padding-left: 1.5rem; position: relative; }
    .history-timeline .era::before { content: ''; position: absolute; left: -7px; top: 4px; width: 11px; height: 11px; background: var(--red); border: 2px solid var(--gold); border-radius: 50%; }
    .history-timeline .era h4 { color: var(--red); font-weight: 700; margin-bottom: 0.3rem; }
    .history-timeline .era .period { color: var(--gold); font-size: 0.85rem; margin-bottom: 0.5rem; }
    .history-timeline .era p { margin-bottom: 0.3rem; font-size: 0.92rem; }
    .history-timeline .era .change { display: inline-block; background: rgba(139,0,0,0.08); color: var(--red); padding: 1px 8px; border-radius: 4px; font-size: 0.85rem; margin-top: 0.2rem; }

    @media (max-width: 768px) { .dynasty-header h1 { font-size: 2rem; } .tab-content { padding: 1rem; } .rank-table th, .rank-table td { padding: 6px 8px; font-size: 0.85rem; } }

    /* ===== 官职详情页 ===== */
    .pos-detail-card { background: linear-gradient(135deg, #FFFDF5, var(--cream)); border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem; }
    .pos-detail-card h2 { color: var(--red); font-weight: 700; margin-bottom: 0.3rem; }
    .pos-detail-card .modern-tag { display: inline-block; background: var(--gold); color: #FFF; font-size: 0.85rem; padding: 2px 10px; border-radius: 10px; font-weight: normal; }
    .pos-detail-card .desc { color: var(--wood); margin-top: 0.5rem; line-height: 1.7; }
    .pos-evo-table { width: 100%; max-width: 500px; }
    .pos-evo-table td { padding: 6px 12px; border: 1px solid var(--border); }
    .pos-evo-table td:first-child { font-weight: 700; color: var(--red); width: 60px; background: rgba(139,0,0,0.04); }
    .gantt-chart { background: #FFFDF5; border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem 1rem; overflow-x: auto; }
    .gantt-chart .gantt-title { font-weight: 700; color: var(--red); margin-bottom: 1rem; }
    .gantt-row { display: flex; align-items: center; margin-bottom: 2px; height: 26px; font-size: 0.85rem; }
    .gantt-row .gantt-label { font-size: 0.78rem; }
    .gantt-label { width: 72px; flex-shrink: 0; text-align: right; padding-right: 10px; font-size: 0.82rem; color: var(--wood); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .gantt-track { flex: 1; height: 100%; position: relative; min-height: 24px; background: rgba(184,134,11,0.04); border: 1px solid rgba(184,134,11,0.15); border-radius: 3px; }
    .gantt-bar { position: absolute; top: 0; height: 100%; min-width: 2px; border-radius: 3px; cursor: help; transition: opacity 0.2s; }
    .gantt-bar:hover { opacity: 0.8; }
    .gantt-bar.holder { background: #5B7DB1; border: 1px solid #3D5A80; }
    .gantt-bar.holder:nth-child(even) { background: #6B8EBA; }
    .gantt-axis { display: flex; margin-left: 72px; height: 20px; position: relative; font-size: 0.75rem; color: #999; }
    .gantt-axis .gantt-tick { position: absolute; transform: translateX(-50%); }'''


def generate_rank_tables_html(rank_tables):
    cats = ['文职京官', '文职外官', '武职京官', '武职外官']
    html = ''
    for cat in cats:
        items = rank_tables.get(cat, [])
        rows = ''
        for item in items:
            rows += f'''                <tr>
                    <td><span class="rank-badge">{item.get('rank', '')}</span></td>
                    <td style="text-align:left;">{item.get('titles', '')}</td>
                    <td>{item.get('notes', '-')}</td>
                </tr>
'''
        display = 'table-row-group' if cat == '文职京官' else 'none'
        html += f'''            <tbody id="rank-body-{cat}" style="display:{display}">
{rows}            </tbody>
'''
    return html


OUTER_SALARY_CONFIGS = {
    '清': ('养廉银（年）', 'yanglian', '外官俸禄（含养廉银）'),
    '隋': ('职田', 'yanglai', '外官俸禄（加职田）'),
    '唐': ('职田', 'yanglai', '外官俸禄（加职田）'),
    '宋': ('补贴', 'yanglai', '外官俸禄（含补贴）'),
    '元': ('职田', 'yanglai', '外官俸禄（加职田）'),
    '周': ('俸禄性质', 'yanglai', '外官俸禄（采邑/禄田）'),
    '三国': ('俸田', 'yanglai', '外官俸禄（加俸田）'),
    '晋': ('职田', 'yanglai', '外官俸禄（加职田）'),
    '南北朝': ('班禄/职田', 'yanglai', '外官俸禄（含班禄/职田）'),
    '五代十国': ('职田', 'yanglai', '外官俸禄（加职田）'),
}

INNER_SALARY_LABELS = {
    '元': '京官俸禄（俸钞）',
    '周': '京官俸禄（采邑/禄田）',
    '秦': '京官俸禄（禄秩）',
    '三国': '京官俸禄（曹魏禄石制）',
    '晋': '京官俸禄（禄米制）',
    '南北朝': '京官俸禄（梁制/魏制）',
    '五代十国': '京官俸禄（唐制禄米+月俸）',
}


def generate_outer_salary_rows(outer_salary, extra_col_config):
    rows = ''
    for item in outer_salary:
        extra_cell = ''
        if extra_col_config:
            extra_cell = f'<td>{item.get(extra_col_config[1], "")}</td>'
        rows += f'''            <tr>
                <td>{item.get('rank', '')}</td>
                <td>{item.get('base', '')}</td>
                {extra_cell}
                <td>{item.get('total', '')}</td>
                <td>{item.get('modern', '')}</td>
            </tr>
'''
    return rows



def generate_inner_salary_rows(inner_salary):
    rows = ''
    for item in inner_salary:
        rows += f'''            <tr>
                <td><span class="rank-badge">{item.get('rank', '')}</span></td>
                <td>{item.get('display', '')}</td>
                <td>{item.get('total', '-')}</td>
                <td>{item.get('modern', '-')}</td>
            </tr>
'''
    return rows


DRAG_SCRIPT = '''(function(){var c=document.querySelector('.gantt-chart');if(!c)return;var down=false,startX,scrollLeft;c.addEventListener('mousedown',function(e){down=true;startX=e.pageX-c.offsetLeft;scrollLeft=c.scrollLeft;c.style.cursor='grabbing';e.preventDefault()});document.addEventListener('mousemove',function(e){if(!down)return;var x=e.pageX-c.offsetLeft;c.scrollLeft=scrollLeft-(x-startX)});document.addEventListener('mouseup',function(){down=false;c.style.cursor='grab'})})();'''

def generate_unified_position_page(pos_name, entries):
    # 历官演变排序
    DYNASTY_SORT = {
        '商': -1600, '商周': -1600, '周': -1046, '秦': -221, '汉': -206,
        '三国': 220, '晋': 265, '南北朝': 420, '北齐': 550, '南朝': 420, '北朝': 470,
        '隋': 581, '隋唐': 581, '唐': 618, '五代': 907,
        '宋': 960, '元': 1271, '明': 1368, '清': 1644,
    }

    # 加载官职历史沿革表
    EQUIV_PATH = BASE_DIR / 'data' / 'equivalences.json'
    equivalences_db = {}
    if EQUIV_PATH.exists():
        with open(EQUIV_PATH, encoding='utf-8') as f:
            equivalences_db = json.load(f)

    # 查找当前官职所属的沿革组
    equiv_group = None
    for gid, grp in equivalences_db.items():
        if gid.startswith('_'):
            continue
        for m in grp.get('members', []):
            if m['pos'] == pos_name:
                equiv_group = (gid, grp)
                break
        if equiv_group:
            break

    evo_rows = ''
    moderns = []
    desc = ''
    all_holders = []
    seen_evo = {}

    dynasty_of_entry = {}
    for e in entries:
        dn = e.get('dynasty', '')
        if e.get('modern') and e['modern'] not in moderns:
            moderns.append(e['modern'])
        if not desc and e.get('desc'):
            desc = e['desc']
        evolution = e.get('evolution', {})
        for dy, evo_desc in evolution.items():
            if dy not in seen_evo:
                seen_evo[dy] = evo_desc
        for h in e.get('officeHolders', []):
            h_with_dynasty = dict(h)
            h_with_dynasty['_dynasty'] = dn
            h_with_dynasty['_pos_name'] = pos_name
            all_holders.append(h_with_dynasty)

    # 沿革组中其他成员的任职者也一并加载，统一展示"同一类官职"的任职者
    if equiv_group:
        _, grp = equiv_group
        for m in grp.get('members', []):
            if m['pos'] == pos_name:
                continue
            for dy in m['dynasties']:
                data_path = BASE_DIR / 'data' / f'{dy}.json'
                if not data_path.exists():
                    continue
                try:
                    with open(data_path, encoding='utf-8') as f:
                        d = json.load(f)
                except Exception:
                    continue
                pe = d.get('positionEvolution', {}).get(m['pos'], {})
                for h in pe.get('officeHolders', []):
                    h_with_dynasty = dict(h)
                    h_with_dynasty['_dynasty'] = dy
                    h_with_dynasty['_pos_name'] = m['pos']
                    all_holders.append(h_with_dynasty)

    # 拆分合并朝代键（如"隋唐"→"隋"+"唐"，"商周"→"商"+"周"）
    def _split_dynasty_key(k):
        if k in ('隋唐', '唐隋'):
            return ['隋', '唐']
        if k in ('商周', '周商'):
            return ['商', '周']
        if k in ('宋元', '元宋'):
            return ['宋', '元']
        if k in ('元明', '明元'):
            return ['元', '明']
        if k in ('明清', '清明'):
            return ['明', '清']
        if k == '南北朝':
            return ['南朝', '北朝']
        return [k]

    # 按时间顺序排列历官演变
    # 构建 朝代 → 官职名称 的映射
    # 优先使用当前 pos_name；若该朝代无此官职，但所属沿革组中有对应官职，则使用沿革组中的名称
    dynasty_pos_map = {}  # dynasty -> (pos_name, evo_desc, is_equivalent)
    own_dynasties = {e.get('dynasty') for e in entries}
    # 1) 当前官职在所有朝代的演变（拆分合并朝代键）
    for dy, evo_desc in seen_evo.items():
        for real_dy in _split_dynasty_key(dy):
            if real_dy in own_dynasties:
                dynasty_pos_map[real_dy] = (pos_name, evo_desc, False)
            else:
                equiv_name = pos_name
                if equiv_group:
                    for m in equiv_group[1].get('members', []):
                        if real_dy in m['dynasties']:
                            equiv_name = m['pos']
                            break
                dynasty_pos_map[real_dy] = (equiv_name, evo_desc, equiv_name != pos_name)
    # 2) 沿革组中其他成员
    if equiv_group:
        _, grp = equiv_group
        for m in grp.get('members', []):
            for dy in m['dynasties']:
                if dy in dynasty_pos_map:
                    continue
                equiv_desc = ''
                data_path = BASE_DIR / 'data' / f'{dy}.json'
                if data_path.exists():
                    try:
                        with open(data_path, encoding='utf-8') as f:
                            d = json.load(f)
                        equiv_desc = d.get('positionEvolution', {}).get(m['pos'], {}).get('evolution', {}).get(dy, '')
                    except Exception:
                        pass
                dynasty_pos_map[dy] = (m['pos'], equiv_desc, True)

    # 按朝代时间顺序输出
    sorted_rows = sorted(dynasty_pos_map.items(), key=lambda x: DYNASTY_SORT.get(x[0], 9999))
    # 检查朝代页面是否存在
    DYNASTY_PAGES = {'秦', '汉', '隋', '唐', '宋', '元', '明', '清', '周'}
    # 朝代链接样式（与官职名称等同官职链接保持一致）
    evo_link_style = 'color:var(--gold);text-decoration:underline dotted;'
    for dy, (dyn_pos_name, evo_desc, is_equiv) in sorted_rows:
        if is_equiv:
            cell_pos = f'<a href="{dyn_pos_name}.html" style="{evo_link_style}" title="查看{dyn_pos_name}详情">{dyn_pos_name} ↗</a>'
        else:
            cell_pos = f'<b style="color:var(--red);">{dyn_pos_name}</b>'
        # 朝代可点击 → 跳转朝代页（与官职名称链接样式一致）
        if dy in DYNASTY_PAGES:
            cell_dy = f'<a href="../{dy}/index.html" style="{evo_link_style}" title="查看{dy}朝详情">{dy} ↗</a>'
        else:
            cell_dy = f'<span style="color:var(--red);font-weight:700;">{dy}</span>'
        evo_cell = evo_desc or '（沿革组延续，见同名官职）'
        evo_rows += f'<tr><td>{cell_dy}</td><td>{cell_pos}</td><td>{evo_cell}</td></tr>'

    # 沿革组说明（仅当存在沿革组时显示）
    equiv_note_html = ''
    if equiv_group:
        _, grp = equiv_group
        name = grp.get('name', '')
        note = grp.get('note', '')
        # 列出沿革组内的所有成员
        member_chips = []
        for m in grp.get('members', []):
            chip_pos = m['pos']
            chip_dyns = '·'.join(m['dynasties'])
            member_chips.append(f'<a href="{chip_pos}.html" class="equiv-chip"><b>{chip_pos}</b><span class="equiv-dyns">{chip_dyns}</span></a>')
        equiv_note_html = f'''
    <div class="pos-detail-card equiv-card">
      <h2>📜 历代沿革 <span class="equiv-name">{name}</span></h2>
      <div class="equiv-desc">{note}</div>
      <div class="equiv-chips">{''.join(member_chips)}</div>
    </div>'''


    modern_display = ' / '.join(moderns) if moderns else ''
    has_holders = len(all_holders) > 0

    # === 统一时间轴：所有页面使用相同范围 -1046（西周）至 1912（清末） ===
    # 覆盖周/秦/汉/三国晋南北朝/隋/唐/五代十国/宋/元/明/清 12 个朝代 + 425 个年号
    min_y = -1046
    max_y = 1912
    y_range = max_y - min_y
    chart_width = max(900, y_range * 4)

    def gantt_left(y): return f'{(y - min_y) / y_range * 100:.2f}%'
    def gantt_w(sy, ey): return f'{(ey - sy + 1) / y_range * 100:.2f}%'

    # dynasty bands (skip 夏/商 — 起点为西周)
    dynasty_bands = []
    dynasty_colors = ['#8B0000', '#B8860B', '#5B7DB1', '#6B8EBA', '#8B6914', '#A0522D', '#CD853F', '#DAA520', '#8B4500']
    ci = 0
    for dn, ds, de in DYNASTY_PERIODS:
        if dn in ('夏', '商'):
            continue
        if de < min_y or ds > max_y:
            continue
        vs = max(ds, min_y)
        ve = min(de, max_y)
        dynasty_bands.append((dn, gantt_left(vs), gantt_w(vs, ve), dynasty_colors[ci % len(dynasty_colors)]))
        ci += 1

    timeline_html = ''
    if True:  # 始终显示统一时间轴（朝代/年号/时间轴行），即使无任职者

        dynasty_label_row = f'''          <div class="gantt-row" style="height:30px;margin-bottom:3px;">
            <div class="gantt-label" style="font-size:0.85rem;color:var(--dark);font-weight:700;background:#FFFDF5;">朝代</div>
            <div class="gantt-track" style="background:none;border:none;">'''
        for dn, l, w, clr in dynasty_bands:
            dynasty_label_row += f'<div class="gantt-bar" style="left:{l};width:{w};background:{clr};display:flex;align-items:center;justify-content:center;font-size:0.85rem;color:#FFF;font-weight:700;letter-spacing:0.15em;text-shadow:0 1px 2px rgba(0,0,0,0.3);">{dn}</div>'
        dynasty_label_row += '''            </div>
          </div>'''

        # emperor / era labels (年号) - 实线金框，hover 显示皇帝·年号
        # 年号制度始于汉武帝建元（公元前 140 年），此前无年号
        # 分裂时代（三国·晋·南北朝 220–589、五代十国 907–960）不显示年号
        # 缺失/分裂区段以淡灰带 + 居中文字标记，定位于对应年份区段
        ERA_SYSTEM_START = -140
        SPLIT_PERIODS = [(220, 589, '三国·晋·南北朝'), (907, 960, '五代十国')]
        emperor_label_row = ''
        for ne, es, ee in EMPEROR_ERAS:
            if ee < min_y or es > max_y:
                continue
            # skip eras whose center falls in a split period
            mid = (es + ee) // 2
            if any(s <= mid <= en for s, en, _ in SPLIT_PERIODS):
                continue
            l = gantt_left(es)
            w = gantt_w(es, ee)
            label = f'{ne}（{es}–{ee}）'
            emperor_label_row += f'<div class="gantt-bar era-bar" style="left:{l};width:{w};" data-tip="{label}"></div>'
        # 1) 年号制度未建立区段 (-1046 至 -140)
        if min_y < ERA_SYSTEM_START:
            vs = min_y
            ve = min(ERA_SYSTEM_START, max_y)
            l = gantt_left(vs)
            w = gantt_w(vs, ve)
            emperor_label_row += f'<div class="gantt-bar era-gap" style="left:{l};width:{w};" data-tip="此期间年号制度未建立（年号始于汉武帝建元，前 140 年）"><span>年号制度未建立</span></div>'
        # 2) 分裂时期区段
        for sp_start, sp_end, sp_name in SPLIT_PERIODS:
            if sp_end < min_y or sp_start > max_y:
                continue
            vs = max(sp_start, min_y)
            ve = min(sp_end, max_y)
            l = gantt_left(vs)
            w = gantt_w(vs, ve)
            emperor_label_row += f'<div class="gantt-bar era-gap" style="left:{l};width:{w};" data-tip="{sp_name}（{sp_start}–{sp_end}）分裂时期，年号繁多略"><span>分裂时期</span></div>'

        # year markers — 统一时间轴范围约 3000 年，步长 100 年
        step = 10 if y_range <= 100 else (50 if y_range <= 500 else (100 if y_range <= 1500 else 200))
        axis_ticks = []
        y = ((min_y + step - 1) // step) * step
        while y <= max_y:
            axis_ticks.append(y)
            y += step
        axis_html = ''
        for yr in axis_ticks:
            axis_html += f'<span class="gantt-tick" style="left:{gantt_left(yr)}">{yr}</span>'

        if len(all_holders) > 10:
            all_holders = all_holders[:10]

        all_holders.sort(key=lambda h: h['start'])

        holder_rows = ''
        if has_holders:
            holder_rows += '          <div class="gantt-row" style="height:22px;margin-top:6px;margin-bottom:4px;"><div class="gantt-label" style="font-size:0.85rem;color:var(--red);font-weight:700;background:#FFFDF5;border-top:1px dashed var(--border);padding-top:4px;">任职者</div><div class="gantt-track" style="background:none;border:none;border-top:1px dashed var(--border);"></div></div>\n'
            for h in all_holders:
                left = gantt_left(h['start'])
                w = gantt_w(h['start'], h['end'])
                label = h['name']
                dtag = h.get('_dynasty', '')
                ptag = h.get('_pos_name', pos_name)
                detail = h.get('detail', '')
                title = f'{label}（{h["start"]}–{h["end"]}）'
                if detail:
                    title += f'：{detail}'
                title += f' · {dtag}·{ptag}'
                # 当任职者属于沿革组中的他朝他名时，标签多显示一个"曾用名"提示
                pos_tag_html = ''
                if ptag != pos_name:
                    pos_tag_html = f' <span class="pos-equiv-tag" title="此条任职者来自沿革组同名官职『{ptag}』">{ptag}</span>'
                holder_rows += f'''            <div class="gantt-row has-holder" data-holder-name="{label}">
              <div class="gantt-label" title="点击定位到任职时间">{label} <span class="dynasty-tag">{dtag}</span>{pos_tag_html}</div>
              <div class="gantt-track" style="height:28px;align-self:center;">
                <div class="gantt-bar holder" style="left:{left};width:{w};" data-tip="{title}"></div>
              </div>
            </div>
 '''
        else:
            holder_rows = '          <div class="gantt-row" style="height:30px;margin-top:6px;"><div class="gantt-label" style="font-size:0.85rem;color:#999;">任职者</div><div class="gantt-track" style="background:none;border:none;color:#999;font-size:0.85rem;padding-left:8px;">本官职暂无任职者记录</div></div>\n'

        timeline_html = f'''
    <div class="pos-detail-card">
      <h2>⏳ 任职者时间轴 <span class="modern-tag">👇 横轴为时间</span></h2>
      <div class="gantt-chart">
        <div class="gantt-inner" style="width:{chart_width}px;">
          {dynasty_label_row}
          <div class="gantt-row" style="height:20px;margin-bottom:0;">
            <div class="gantt-label" style="font-size:0.82rem;color:var(--dark);font-weight:700;background:#FFFDF5;">年号</div>
            <div class="gantt-track" style="background:none;border:none;">{emperor_label_row}</div>
          </div>
          <div class="gantt-row" style="height:28px;margin-bottom:6px;">
            <div class="gantt-label" style="font-size:0.8rem;color:#999;">时间轴</div>
            <div class="gantt-track" style="background:none;border:none;overflow:visible;border-top:1px dashed var(--border);">
              <div class="gantt-axis">{axis_html}</div>
            </div>
          </div>
          {holder_rows}
        </div>
      </div>
    </div>
'''

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{pos_name} · 中国古代官职可视化</title>
  <link href="{CDN['bootstrap_css']}" rel="stylesheet">
  <style>
    :root {{ --red: #8B0000; --gold: #B8860B; --gold-light: #DAA520; --cream: #FFF8DC; --parchment: #F5F0E1; --dark: #3C2415; --wood: #5C3A21; --border: #C4A97D; }}
    body {{ font-family: "Noto Serif SC", "Source Han Serif SC", "SimSun", "STSong", serif; color: var(--dark); background: var(--cream); }}
    .pos-header {{ background: linear-gradient(135deg, var(--red), #B22222, var(--red)); color: var(--gold-light); padding: 2rem 0; text-align: center; border-bottom: 4px solid var(--gold); }}
    .pos-header h1 {{ font-size: 2.5rem; font-weight: 700; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); letter-spacing: 0.3em; margin-bottom: 0.2rem; }}
    .pos-header .back-link {{ color: var(--gold-light); text-decoration: none; position: absolute; left: 2rem; top: 50%; transform: translateY(-50%); font-size: 1rem; }}
    .pos-header .back-link:hover {{ color: #FFD700; }}
    .pos-header .breadcrumb {{ color: rgba(255,255,255,0.6); font-size: 0.85rem; }}
    .pos-header .breadcrumb a {{ color: var(--gold-light); text-decoration: none; }}
    .pos-header .breadcrumb a:hover {{ color: #FFD700; }}
    .pos-detail-card {{ background: linear-gradient(135deg, #FFFDF5, var(--cream)); border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem; }}
    .pos-detail-card h2 {{ color: var(--red); font-weight: 700; margin-bottom: 0.3rem; font-size: 1.3rem; }}
    .pos-detail-card .modern-tag {{ display: inline-block; background: var(--gold); color: #FFF; padding: 2px 10px; border-radius: 10px; font-size: 0.85rem; margin-left: 0.5rem; }}
    .pos-detail-card .desc {{ color: var(--wood); margin-top: 0.5rem; line-height: 1.7; }}
    .pos-evo-table {{ width: 100%; max-width: 720px; border-collapse: collapse; }}
    .pos-evo-table th {{ padding: 8px 14px; border: 1px solid var(--border); background: var(--red); color: var(--gold-light); font-weight: 700; text-align: center; letter-spacing: 0.1em; }}
    .pos-evo-table td {{ padding: 8px 14px; border: 1px solid var(--border); font-size: 0.9rem; }}
    .pos-evo-table td:nth-child(1) {{ font-weight: 700; color: var(--red); width: 70px; background: rgba(139,0,0,0.04); text-align: center; }}
    .pos-evo-table td:nth-child(2) {{ width: 140px; }}
    .pos-evo-table td:nth-child(3) {{ color: var(--wood); line-height: 1.6; }}
    .equiv-card {{ background: linear-gradient(135deg, #FFFDF5, #FAF1DD); border: 1px solid var(--gold); }}
    .equiv-card h2 {{ color: var(--red); }}
    .equiv-card .equiv-name {{ display: inline-block; background: var(--gold); color: #FFF; padding: 2px 12px; border-radius: 12px; font-size: 0.85rem; margin-left: 0.5rem; font-weight: normal; letter-spacing: 0.05em; }}
    .equiv-card .equiv-desc {{ color: var(--wood); margin: 0.6rem 0 0.8rem; line-height: 1.7; font-size: 0.92rem; padding: 0.6rem 0.9rem; background: rgba(184,134,11,0.06); border-left: 3px solid var(--gold); border-radius: 0 4px 4px 0; }}
    .equiv-card .equiv-chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 0.4rem; }}
    .equiv-card .equiv-chip {{ display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; background: #FFF; border: 1px solid var(--border); border-radius: 18px; text-decoration: none; color: var(--dark); font-size: 0.88rem; transition: all 0.15s; }}
    .equiv-card .equiv-chip:hover {{ background: var(--red); color: var(--gold-light); border-color: var(--red); transform: translateY(-1px); box-shadow: 0 2px 6px rgba(139,0,0,0.2); }}
    .equiv-card .equiv-chip b {{ font-weight: 700; }}
    .equiv-card .equiv-chip .equiv-dyns {{ color: var(--wood); font-size: 0.72rem; padding: 1px 5px; background: rgba(184,134,11,0.10); border-radius: 8px; }}
    .equiv-card .equiv-chip:hover .equiv-dyns {{ background: rgba(255,215,0,0.20); color: var(--gold-light); }}
    .gantt-chart {{ background: #FFFDF5; border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem 0; overflow-x: auto; cursor: grab; user-select: none; }}
    .gantt-chart:active {{ cursor: grabbing; }}
    .gantt-chart .gantt-title {{ font-weight: 700; color: var(--red); margin-bottom: 1rem; font-size: 1.1rem; }}
    .gantt-inner {{ padding: 0 1rem; margin-right: 60px; }}
    .gantt-row {{ display: flex; align-items: center; margin-bottom: 2px; height: 30px; font-size: 0.9rem; }}
    .gantt-row.has-holder {{ height: auto; min-height: 32px; align-items: stretch; padding: 3px 0; }}
    .gantt-row .gantt-label {{ font-size: 0.82rem; }}
    .gantt-label {{ width: 150px; flex-shrink: 0; text-align: right; padding-right: 8px; font-size: 0.85rem; color: var(--dark); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; position: sticky; left: 0; z-index: 2; background: #FFFDF5; }}
    .gantt-row.has-holder .gantt-label {{ width: 150px; white-space: normal; line-height: 1.3; padding-top: 4px; padding-bottom: 4px; text-overflow: clip; overflow: visible; display: flex; align-items: center; justify-content: flex-end; flex-wrap: wrap; gap: 3px; cursor: pointer; transition: color 0.15s, background 0.15s; border-radius: 4px; margin-right: 4px; }}
    .gantt-row.has-holder .gantt-label:hover {{ color: var(--red); background: rgba(184,134,11,0.10); }}
    .gantt-label .dynasty-tag {{ display: inline-block; background: var(--red); color: #FFD700; font-size: 0.7rem; padding: 0 4px; border-radius: 3px; margin-left: 3px; vertical-align: middle; }}
    .gantt-label .pos-equiv-tag {{ display: inline-block; background: var(--gold); color: #FFF; font-size: 0.65rem; padding: 0 5px; border-radius: 3px; margin-left: 2px; vertical-align: middle; font-weight: 600; }}
    .gantt-track {{ flex: 1; height: 100%; position: relative; min-height: 28px; background: rgba(184,134,11,0.04); border: 1px solid rgba(184,134,11,0.15); border-radius: 3px; }}
    .gantt-bar {{ position: absolute; top: 0; height: 100%; min-width: 2px; border-radius: 3px; cursor: help; transition: opacity 0.2s; }}
    .gantt-bar:hover {{ opacity: 0.75; }}
    .gantt-bar.holder-flash {{ animation: holderFlash 1.6s ease-out; }}
    @keyframes holderFlash {{ 0% {{ box-shadow: 0 0 0 0 rgba(91,125,177,0.7); }} 40% {{ box-shadow: 0 0 0 8px rgba(91,125,177,0.4); }} 100% {{ box-shadow: 0 0 0 0 rgba(91,125,177,0); }} }}
    #pos-tooltip {{ display: none; position: fixed; z-index: 9999; background: rgba(50,50,50,0.95); color: #FFF; border-radius: 6px; padding: 8px 14px; font-size: 0.88rem; box-shadow: 0 4px 16px rgba(0,0,0,0.3); max-width: 360px; line-height: 1.5; pointer-events: none; }}
    .gantt-bar.holder {{ background: #5B7DB1; border: 1px solid #3D5A80; }}
    .gantt-bar.era-bar {{ border: 1.5px solid var(--gold); background: transparent; border-radius: 2px; pointer-events: auto; }}
    .gantt-bar.era-bar:hover {{ background: rgba(184,134,11,0.12); }}
    .gantt-bar.era-gap {{ background: repeating-linear-gradient(45deg, rgba(180,180,180,0.10), rgba(180,180,180,0.10) 4px, rgba(180,180,180,0.04) 4px, rgba(180,180,180,0.04) 8px); border: none; display: flex; align-items: center; justify-content: center; font-size: 0.7rem; color: #888; font-style: italic; pointer-events: auto; overflow: hidden; white-space: nowrap; border-radius: 2px; }}
    .gantt-bar.era-gap:hover {{ background: repeating-linear-gradient(45deg, rgba(180,180,180,0.22), rgba(180,180,180,0.22) 4px, rgba(180,180,180,0.10) 4px, rgba(180,180,180,0.10) 8px); color: #555; }}
    .gantt-axis {{ width:100%; height: 24px; position: relative; font-size: 0.82rem; color: var(--dark); font-weight: 600; }}
    .gantt-axis .gantt-tick {{ position: absolute; transform: translateX(-50%); top:-4px; }}
    .gantt-empty {{ text-align: center; padding: 2rem; color: #999; font-size: 0.9rem; }}
    .section-title {{ color: var(--red); font-weight: 700; font-size: 1.1rem; margin-bottom: 0.8rem; padding-bottom: 0.3rem; border-bottom: 2px solid var(--gold); }}
    footer {{ background: var(--wood); color: var(--cream); text-align: center; padding: 1.5rem 0; margin-top: 3rem; }}
    footer p {{ margin: 0; opacity: 0.7; font-size: 0.85rem; }}
  </style>
</head>
<body>
  <div class="pos-header position-relative">
    <a href="../index.html" class="back-link">← 返回</a>
    <div class="breadcrumb"><a href="../index.html">官职首页</a> → 官职详情</div>
    <h1>{pos_name}</h1>
    <div style="color:#FFE4B5;font-size:1rem;">{modern_display}</div>
  </div>

  <div class="container mt-4">
    <div class="pos-detail-card">
      <h2>📖 官职介绍 <span class="modern-tag">≈ {modern_display}</span></h2>
      <div class="desc">{desc}</div>
    </div>

    <div class="pos-detail-card">
      <h2>🏛 历官演变</h2>
      <table class="pos-evo-table mt-2">
        <thead>
          <tr><th>朝代</th><th>官职名称</th><th>演变说明</th></tr>
        </thead>
        <tbody>
          {evo_rows}
        </tbody>
      </table>
    </div>
{equiv_note_html}
{timeline_html}
  </div>

  <footer>
    <div class="container">
      <p>数据来源：清史稿 · 百度百科 · 维基百科 · 各正史《职官志》</p>
    </div>
  </footer>
  <div id="pos-tooltip"></div>
  <script>{DRAG_SCRIPT}</script>
  <script>
  (function(){{
    // 初始滚动到"年号制度未建立"区段之后（对齐到朝代/年号/任职者标签右边界），
    // 让用户立即看到帝国时代（约公元前 200 年起）的内容，跳过商周空段。
    var chart = document.querySelector('.gantt-chart');
    if (chart) {{
      // 年号制度起点 -140 应位于标签列右边界（视口 x ≈ 150）
      // chart_width = {chart_width}, min_y = {min_y}, y_range = {y_range}
      // 年号制度起点在 gantt-inner 中的像素位置 = (-140 - {min_y}) / {y_range} * {chart_width}
      var yearEraStart = ({ERA_SYSTEM_START} - {min_y}) / {y_range} * {chart_width};
      // 标签列宽度 + 内边距 ≈ 166
      var targetScroll = Math.max(0, yearEraStart - 166);
      // 限制在合法范围内
      targetScroll = Math.min(targetScroll, chart.scrollWidth - chart.clientWidth);
      chart.scrollLeft = targetScroll;
    }}
  }})();
  </script>
  <script>
  (function(){{
    var tip = document.getElementById('pos-tooltip');
    function showTip(text, e){{
      tip.textContent = text;
      tip.style.display = 'block';
      var x = e.clientX + 14;
      var y = e.clientY + 14;
      if (x + 360 > window.innerWidth) x = e.clientX - 360;
      if (y + 100 > window.innerHeight) y = e.clientY - 50;
      tip.style.left = x + 'px';
      tip.style.top = y + 'px';
    }}
    function hideTip(){{ tip.style.display = 'none'; }}
    document.querySelectorAll('.gantt-bar[data-tip]').forEach(function(el){{
      var text = el.getAttribute('data-tip');
      el.addEventListener('mouseenter', function(e){{ showTip(text, e); }});
      el.addEventListener('mousemove', function(e){{
        var x = e.clientX + 14, y = e.clientY + 14;
        if (x + 360 > window.innerWidth) x = e.clientX - 360;
        if (y + 100 > window.innerHeight) y = e.clientY - 50;
        tip.style.left = x + 'px'; tip.style.top = y + 'px';
      }});
      el.addEventListener('mouseleave', hideTip);
    }});
    // 点击任职者姓名 → 滚动到对应数据条
    document.querySelectorAll('.gantt-row.has-holder').forEach(function(row){{
      var label = row.querySelector('.gantt-label');
      var bar = row.querySelector('.gantt-bar.holder');
      if (!label || !bar) return;
      label.addEventListener('click', function(e){{
        e.stopPropagation();
        var chart = document.querySelector('.gantt-chart');
        if (!chart) return;
        var barRect = bar.getBoundingClientRect();
        var chartRect = chart.getBoundingClientRect();
        var barCenterFromChartLeft = barRect.left + barRect.width / 2 - chartRect.left;
        var newScrollLeft = barCenterFromChartLeft + chart.scrollLeft - chart.clientWidth / 2;
        newScrollLeft = Math.max(0, Math.min(newScrollLeft, chart.scrollWidth - chart.clientWidth));
        chart.scrollTo({{ left: newScrollLeft, behavior: 'smooth' }});
        bar.classList.remove('holder-flash');
        void bar.offsetWidth;
        bar.classList.add('holder-flash');
      }});
    }});
  }})();
  </script>
</body>
</html>'''
    out_dir = DIST_DIR / 'positions'
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f'{pos_name}.html'
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'    📄 {pos_name}')
    return str(out_path)


def generate_all_unified_pages(all_data):
    for pos_name, entries in all_data.items():
        generate_unified_position_page(pos_name, entries)
    return len(all_data)


def _strip_rank_prefix(desc):
    """从描述中剥离品级/印绶前缀，只保留功能描述部分。"""
    import re
    # Match patterns like "金印紫绶，XXX", "银印青绶，XXX", "正一品，XXX", "从三品，XXX"
    m = re.match(r'^(?:[金银铜]印[紫青黑黄]绶|[正从][一二三四五六七八九]品[上下]?|[万中比二]千石|比二[千]?百石?|百石以下|千石以下|[二三]百石至[五][百]百石|[六]百石至[千]石|二百石至四百石|万石|中二千石|比二千石)，(.+)$', desc)
    if m:
        return m.group(1).strip()
    return desc


def enrich_org_with_ranks(org, rank_tables, evolution):
    """为组织架构树节点补充 title（简介）和 rank（品级），
       使秦/汉等缺少这些字段的朝代与其他朝代展示格式一致。"""
    # 构建 rank 查询表：职位名 → 品级
    rank_map = {}
    if isinstance(rank_tables, dict):
        for cat, entries in rank_tables.items():
            for entry in entries:
                rank = entry.get('rank', '')
                for t in entry.get('titles', '').replace('、', ',').split(','):
                    t = t.strip()
                    if t:
                        rank_map[t] = rank

    # 构建 title 查询表：从 positionEvolution 的 desc 中提取简短功能描述
    title_map = {}
    for pos_name, evo in evolution.items():
        d = evo.get('desc', '')
        if d:
            short = _strip_rank_prefix(d)
            title_map[pos_name] = short

    def walk(node):
        name = node.get('name', '')
        if not node.get('title') and name in title_map:
            node['title'] = title_map[name]
        if not node.get('rank') and name in rank_map:
            node['rank'] = rank_map[name]
        for child in node.get('children', []):
            walk(child)

    walk(org)


def generate_dynasty_page(data, name):
    dynasty = data.get('dynasty', name)
    period = data.get('period', '')
    capital = data.get('capital', '')
    overview = data.get('overview', {})
    org = data.get('organization', {})
    rank_tables = data.get('rankTables', {})
    salary_tables = data.get('salaryTables', {})
    evolution = data.get('positionEvolution', {})

    enrich_org_with_ranks(org, rank_tables, evolution)

    rank_system = overview.get('rankSystem', '')
    salary_system = overview.get('salarySystem', '')
    feature = overview.get('feature', '')
    feature_html = feature if feature else f'{rank_system} · {salary_system}'

    org_json = json.dumps(org, ensure_ascii=False)
    evolution_json = json.dumps(evolution, ensure_ascii=False)

    inner_salary = salary_tables.get('京官俸禄', [])
    outer_salary = salary_tables.get('外官俸禄', [])
    chart_labels = json.dumps([r.get('rank', '') for r in inner_salary], ensure_ascii=False)
    chart_silver = json.dumps([r.get('silver', 0) for r in inner_salary])
    chart_rice = json.dumps([r.get('rice', 0) for r in inner_salary])

    has_silver = any(r.get('silver', 0) for r in inner_salary)
    has_rice = any(r.get('rice', 0) for r in inner_salary)
    SALARY_CHART_CONFIGS = {
        '清': ('俸银（两/年）', '禄米（斛/年）', '俸银', '禄米', '两 / 斛'),
        '元': ('俸钞（贯/月）', None, '俸钞', None, '贯/月'),
        '晋': ('禄米（斛/年）', None, '禄米', None, '斛/年'),
        '南北朝': ('禄米/帛（年）', None, '禄米', None, '斛/匹'),
        '五代十国': ('禄米（斛/年）', None, '禄米', None, '斛/年'),
    }
    chart_cfg = SALARY_CHART_CONFIGS.get(dynasty)
    if chart_cfg:
        chart_legend_silver, chart_legend_rice, chart_name_silver, chart_name_rice, chart_yaxis = chart_cfg
        if not has_silver:
            chart_legend_silver = None
        if not has_rice:
            chart_legend_rice = None
    else:
        chart_legend_silver = '俸银（两/年）' if has_silver else None
        chart_legend_rice = '禄米（斛/年）' if has_rice else None
        chart_name_silver = '俸银' if has_silver else None
        chart_name_rice = '禄米' if has_rice else None
        chart_yaxis = '两 / 斛'
    chart_legend = json.dumps([l for l in [chart_legend_silver, chart_legend_rice] if l], ensure_ascii=False)

    chart_series_parts = []
    chart_tooltip_parts = []
    if chart_name_silver:
        chart_series_parts.append(f"{{ name: '{chart_legend_silver}', type: 'bar', data: silverData, itemStyle: {{ color: '#8B0000', borderRadius: [4,4,0,0] }}, barWidth: '20%' }}")
        chart_tooltip_parts.append(f"tip += '{chart_name_silver}：' + silverData[idx] + ' ';")
    if chart_name_rice:
        chart_series_parts.append(f"{{ name: '{chart_legend_rice}', type: 'bar', data: riceData,                 itemStyle: {{ color: '#DAA520', borderRadius: [4,4,0,0] }}, barWidth: '20%' }}")
        chart_tooltip_parts.append(f"tip += '{chart_name_rice}：' + riceData[idx] + ' ';")
    chart_series = ','.join(chart_series_parts)
    chart_tooltip_silver = chart_tooltip_parts[0] if len(chart_tooltip_parts) > 0 else ''
    chart_tooltip_rice = chart_tooltip_parts[1] if len(chart_tooltip_parts) > 1 else ''

    rank_tables_html = generate_rank_tables_html(rank_tables)
    outer_extra_config = OUTER_SALARY_CONFIGS.get(dynasty)
    outer_extra_header = f'<th>{outer_extra_config[0]}</th>' if outer_extra_config else ''
    outer_salary_rows = generate_outer_salary_rows(outer_salary, outer_extra_config)
    outer_salary_label = outer_extra_config[2] if outer_extra_config else '外官俸禄'
    inner_salary_label = INNER_SALARY_LABELS.get(dynasty, '京官俸禄（正俸 + 禄米）')
    inner_salary_rows = generate_inner_salary_rows(inner_salary)

    # 历朝差异
    history = data.get('dynastyHistory', [])
    if history:
        history_title = f'{dynasty}朝官制演变' if dynasty == '周' else f'{dynasty}朝各皇帝时期的官制差异'
        history_sub = ''
        if dynasty == '清':
            history_sub = '有清一代268年，官制历经多次重大变革，不同皇帝时期的机构设置与权力格局差异显著。'
        elif dynasty == '明':
            history_sub = '明朝276年，从废丞相到设内阁，官制经历了从洪武到崇祯的深刻演变。'
        elif dynasty == '唐':
            history_sub = '唐朝289年，三省六部制从完善到瓦解，官制随政局变迁经历了多次重大调整。'
        elif dynasty == '宋':
            history_sub = '宋朝319年，官制以"官、职、差遣"分离为特色，元丰改制及南宋时期各有重大变化。'
        elif dynasty == '汉':
            history_sub = '两汉四百余年，从三公九卿到尚书台专权，官制重心经历了从外朝到内朝的转移。'
        elif dynasty == '秦':
            history_sub = '秦朝虽仅存15年，但创立的中央集权官僚体系奠定了中国两千年官制基础。'
        elif dynasty == '隋':
            history_sub = '隋朝虽仅存37年，但创立的三省六部制和科举制度深刻影响了中国官制一千三百年。'
        elif dynasty == '元':
            history_sub = '元朝98年，蒙汉二元官制独具特色，行省制度的创立开创了省级行政区划的先河。'
        elif dynasty == '周':
            history_sub = '周朝八百年，从分封制到郡县制，三公六官制度奠定了中国官制的基本框架。'
        elif dynasty == '三国':
            history_sub = '三国六十年，魏蜀吴官制各具特色：曹魏创三省雏形与九品制，蜀汉以丞相总揽，孙吴都督制发达。'
        elif dynasty == '晋':
            history_sub = '晋朝一百五十五年，三省制正式确立，门阀政治鼎盛，八王分封与东晋侨州郡县制度独具特色。'
        elif dynasty == '南北朝':
            history_sub = '南北朝一百七十年，南朝沿袭三省制，北朝创九品三十级、三长制、府兵制，北周复古六官，南北制度最终在隋朝融合。'
        elif dynasty == '五代十国':
            history_sub = '五代五十三年间，枢密权重、三司掌财、使职差遣盛行，官制剧烈变革为宋代制度奠基。'
        history_html = '''<h3 style="color:var(--red);">''' + history_title + '''</h3>
        <p class="text-muted">''' + history_sub + '''</p>
        <div class="history-timeline">'''
        for era in history:
            history_html += '''          <div class="era">
            <h4>''' + era['era'] + '''</h4>
            <div class="period">''' + era['period'] + '''</div>
            <p>''' + era['desc'] + '''</p>
            <span class="change">▸ 标志：''' + era['change'] + '''</span>
          </div>
'''
        history_html += '        </div>'
    else:
        history_html = '<div style="text-align:center;padding:3rem;color:#999;">暂无历朝差异数据</div>'

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{dynasty}朝官职架构 · 中国古代官职可视化</title>
  <link href="{CDN['bootstrap_css']}" rel="stylesheet">
  <script src="{CDN['echarts']}"></script>
  <style>{CSS}</style>
</head>
<body>
  <header class="dynasty-header">
    <span class="back-link" style="cursor:pointer;" onclick="history.back()">← 返回</span>
    <div class="container">
      <h1>{dynasty} 朝 官 制</h1>
      <div class="period">{period} · 定都{capital}</div>
      <div class="subtitle">{feature_html}</div>
    </div>
  </header>

  <div class="container mt-4">
    <div class="overview-card">
      <div class="row">
        <div class="col-md-4 mb-2 mb-md-0"><span class="label">品级制度</span><br>{rank_system}</div>
        <div class="col-md-4 mb-2 mb-md-0"><span class="label">俸禄制度</span><br>{salary_system}</div>
        <div class="col-md-4"><span class="label">官制特色</span><br>{feature}</div>
      </div>
    </div>
  </div>

  <div class="container mb-5">
    <ul class="nav nav-tabs" id="mainTabs">
      <li class="nav-item"><button class="nav-link active" data-tab="org">🏛 组织架构</button></li>
      <li class="nav-item"><button class="nav-link" data-tab="rank">📜 官阶品级表</button></li>
      <li class="nav-item"><button class="nav-link" data-tab="salary">📊 俸禄对比</button></li>
      <li class="nav-item"><button class="nav-link" data-tab="history">📖 历朝差异</button></li>
    </ul>

    <div class="tab-content">
      <div class="tab-pane active" id="tab-org">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h3 style="color:var(--red);">{dynasty}朝中央政府组织架构</h3>
          <span class="note">🖱 可拖拽平移 · 点击 [＋/－] 展开/收起</span>
        </div>
        <div class="tree-legend"><span class="legend-item legend-group"></span> 金顶虚框 = 分组　·　<span class="legend-item legend-dept"></span> 金顶实框 = 部门　·　<span class="legend-item legend-pos"></span> 红顶 = 职位/品级</div>
        <div id="org-tree-container" class="tree" style="overflow-x:auto;overflow-y:hidden;padding:20px 0;min-height:500px;max-width:100%;">
          <div style="text-align:center;color:var(--wood);padding:4rem;">⏳ 加载组织架构图中...</div>
        </div>
      </div>

      <div class="tab-pane" id="tab-rank">
        <h3 style="color:var(--red);">{dynasty}朝品级官阶表</h3>
        <p class="text-muted">{rank_system}</p>
        <div class="mb-3 d-flex flex-wrap gap-2">
          <button class="btn btn-sm rank-cat-btn active" data-cat="文职京官">文职京官</button>
          <button class="btn btn-sm rank-cat-btn" data-cat="文职外官">文职外官</button>
          <button class="btn btn-sm rank-cat-btn" data-cat="武职京官">武职京官</button>
          <button class="btn btn-sm rank-cat-btn" data-cat="武职外官">武职外官</button>
        </div>
        <div class="table-responsive">
          <table class="rank-table">
            <thead><tr>
              <th style="width:12%">品级</th>
              <th style="width:60%">主要官职</th>
              <th style="width:28%">备注</th>
            </tr></thead>
{rank_tables_html}
          </table>
        </div>
      </div>

      <div class="tab-pane" id="tab-salary">
        <h3 style="color:var(--red);">{dynasty}朝俸禄对比</h3>
        <p class="text-muted">{salary_system}</p>
        <div id="salary-chart"></div>
        <div class="mt-4">
            <div class="info-card">
              <div class="label">📋 {inner_salary_label}</div>
              <div class="table-responsive mt-2">
                <table class="rank-table" id="inner-salary-table">
                  <thead><tr>
                    <th style="width:12%">品级</th>
                    <th style="width:38%">俸禄</th>
                    <th style="width:25%">合计（约）</th>
                    <th style="width:25%">折合人民币（约）</th>
                  </tr></thead>
                  <tbody>
{inner_salary_rows}
                  </tbody>
                </table>
              </div>
            </div>
        </div>
        <div class="mt-4">
          <div class="info-card">
            <div class="label">📋 {outer_salary_label}</div>
            <div class="table-responsive mt-2">
              <table class="rank-table" id="outer-salary-table">
                <thead><tr>
                  <th>官职（品级）</th>
                  <th>正俸（年）</th>
                  {outer_extra_header}
                  <th>合计（约）</th>
                  <th>折合人民币（约）</th>
                </tr></thead>
                <tbody>
{outer_salary_rows}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <div class="tab-pane" id="tab-history">
        {history_html}
      </div>
    </div>
  </div>

  <!-- ===== 官职信息弹窗 ===== -->
  <div id="pos-tooltip"></div>

  <footer style="background:var(--wood);color:var(--cream);text-align:center;padding:2rem 0;margin-top:3rem;">
    <div class="container">
      <p class="mb-1">数据来源：百度百科 · 维基百科 · 《{dynasty}史·职官志》</p>
      <p class="mb-0" style="opacity:0.7;font-size:0.85rem;">中国古代官职架构可视化项目 · 仅供参考</p>
    </div>
  </footer>

  <script src="{CDN['bootstrap_js']}"></script>
  <script>
  // ===== 组织架构数据 =====
  const ORG_DATA = {org_json};

  // ===== 历官演变数据 =====
  const POS_EVOLUTION = {evolution_json};

  // ===== 查找演变数据（智能匹配） =====
  // 优先匹配靠后的词（更具体），其次匹配更长的词
  function matchScore(name) {{
    if (POS_EVOLUTION[name]) return 10000;
    var best = -1;
    for (var key in POS_EVOLUTION) {{
      var idx = name.indexOf(key);
      if (idx !== -1) {{
        var endIdx = idx + key.length;
        var isAtEnd = (endIdx === name.length) ? 1000 : 0;
        var score = key.length * 100 + isAtEnd - idx * 2;
        if (score > best) best = score;
      }}
    }}
    return best;
  }}

  function findEvolution(name) {{
    if (!name) return null;
    if (POS_EVOLUTION[name]) return POS_EVOLUTION[name];
    var bestKey = '', bestScore = -1;
    for (var key in POS_EVOLUTION) {{
      var idx = name.indexOf(key);
      if (idx !== -1) {{
        var endIdx = idx + key.length;
        var isAtEnd = (endIdx === name.length) ? 1000 : 0;
        var score = key.length * 100 + isAtEnd - idx * 2;
        if (score > bestScore) {{ bestScore = score; bestKey = key; }}
      }}
    }}
    return bestKey ? POS_EVOLUTION[bestKey] : null;
  }}

  function extractPosName(text) {{
    if (!text) return '';
    text = text.trim();
    var parts = text.split(/[、，,\/]/);
    var bestPart = '', bestScore = -1;
    for (var i = 0; i < parts.length; i++) {{
      var p = parts[i].trim().split(/[（(]/)[0].trim();
      if (!p) continue;
      var score = matchScore(p);
      if (score > bestScore) {{ bestScore = score; bestPart = p; }}
      if (score >= 10000) break;
    }}
    return bestPart || text.split(/[（(]/)[0].trim();
  }}

  // ===== 标签切换 =====
  function switchTab(name) {{
    document.querySelectorAll('.tab-pane').forEach(function(el) {{ el.classList.remove('active'); }});
    document.querySelectorAll('.nav-link').forEach(function(el) {{ el.classList.remove('active'); }});
    document.getElementById('tab-' + name).classList.add('active');
    document.querySelector('.nav-link[data-tab="' + name + '"]').classList.add('active');
    if (name === 'salary') setTimeout(initSalaryChart, 200);
    if (name === 'org') setTimeout(initOrgTree, 200);
  }}

  // tab click handlers
  document.addEventListener('DOMContentLoaded', function() {{
    document.querySelectorAll('.nav-link[data-tab]').forEach(function(btn) {{
      btn.addEventListener('click', function() {{
        switchTab(this.getAttribute('data-tab'));
      }});
    }});
  }});

  // ===== 品级表分类切换 =====
  document.addEventListener('DOMContentLoaded', function() {{
    document.querySelectorAll('.rank-cat-btn').forEach(function(btn) {{
      btn.addEventListener('click', function() {{
        var cat = this.getAttribute('data-cat');
        document.querySelectorAll('.rank-cat-btn').forEach(function(b) {{ b.classList.remove('active'); }});
        this.classList.add('active');
        document.querySelectorAll('[id^="rank-body-"]').forEach(function(tbody) {{
          tbody.style.display = tbody.id === 'rank-body-' + cat ? 'table-row-group' : 'none';
        }});
      }});
    }});
  }});

  // ===== 渲染树形组织架构 =====
  function buildTreeHTML(node, depth) {{
    var hasChildren = node.children && node.children.length > 0;
    var title = node.name || '';
    var subtitle = node.title || node.rank || '';
    var isCollapsed = depth >= 3;
    var collapsed = isCollapsed ? ' collapsed' : '';
    var toggleBtn = hasChildren ? '<span class="toggle" onclick="toggleNode(event)">' + (isCollapsed ? ' [+]' : ' [−]') + '</span>' : '';
    var isGroup = node.type === 'group';
    // 部门判定：含子节点、不是分组、无品级无任职者、名称以常见机构后缀结尾
    var deptSuffixes = ['部','院','寺','府','监','省','台','阁','司','卫','营','库','局','署','处'];
    var specialDepts = ['内阁','军机处','中书门下','都统衙门'];
    var isDept = !isGroup && hasChildren && !node.rank && !node.officeHolders && (
      deptSuffixes.some(function(s) {{ return title.endsWith(s); }}) ||
      specialDepts.indexOf(title) >= 0
    );
    var html = '<li class="tree-item' + collapsed + '">';
    var posAttr = (isGroup || isDept) ? '' : ' data-pos="' + title + '"';
    var nodeClass = isGroup ? 'node node-group' : (isDept ? 'node node-dept' : 'node');
    html += '<div class="' + nodeClass + '"' + posAttr + '>';
    html += '<div class="node-title"' + (isGroup && hasChildren ? ' onclick="toggleNode(event)" style="cursor:pointer;"' : '') + '>' + title + toggleBtn + '</div>';
    if (subtitle) html += '<div class="node-sub">' + subtitle + '</div>';
    html += '</div>';
    if (hasChildren) {{
      html += '<ul>';
      for (var i = 0; i < node.children.length; i++) {{
        html += buildTreeHTML(node.children[i], depth + 1);
      }}
      html += '</ul>';
    }}
    html += '</li>';
    return html;
  }}

  function toggleNode(event) {{
    event.stopPropagation();
    var li = event.target.closest('.tree-item');
    if (li) {{
      li.classList.toggle('collapsed');
      var toggle = li.querySelector('.toggle');
      if (toggle) toggle.textContent = li.classList.contains('collapsed') ? ' [+]' : ' [−]';
    }}
  }}

  function expandAll(root) {{
    root.classList.remove('collapsed');
    root.querySelectorAll('.tree-item').forEach(function(el) {{ el.classList.remove('collapsed'); }});
    document.querySelectorAll('.toggle').forEach(function(el) {{ el.textContent = ' [−]'; }});
  }}

  function collapseAll(root) {{
    root.querySelectorAll('.tree-item').forEach(function(el) {{
      if (el.querySelectorAll('.tree-item').length > 0 && el !== root) {{
        el.classList.add('collapsed');
      }}
    }});
    document.querySelectorAll('.toggle').forEach(function(el) {{ el.textContent = ' [+]'; }});
  }}

  function initOrgTree() {{
    var container = document.getElementById('org-tree-container');
    if (!container || container.querySelector('ul')) return;
    var html = '<ul>' + buildTreeHTML(ORG_DATA, 0) + '</ul>';
    container.innerHTML = html;
    // 添加展开/收起按钮
    var btnBar = document.createElement('div');
    btnBar.style.cssText = 'text-align:center;margin-bottom:1rem;';
    btnBar.innerHTML = '<button class="btn btn-sm" style="background:var(--red);color:var(--gold-light);border:none;margin:0 4px;" onclick="expandAll(document.querySelector(\\'.tree > ul > li\\'))">展开全部</button>' +
      '<button class="btn btn-sm" style="background:var(--wood);color:var(--cream);border:none;margin:0 4px;" onclick="collapseAll(document.querySelector(\\'.tree > ul > li\\'))">收起全部</button>';
    container.parentNode.insertBefore(btnBar, container);
    // 绑定树节点的 tooltip 事件
    container.querySelectorAll('.node[data-pos]').forEach(function(el) {{
      el.addEventListener('mouseenter', onPosMouseEnter);
      el.addEventListener('mousemove', onPosMouseMove);
      el.addEventListener('mouseleave', onPosMouseLeave);
      el.style.cursor = 'pointer';
      el.addEventListener('click', function(e) {{
        var p = this.getAttribute('data-pos');
        if (p && findEvolution(p)) window.location.href = '../positions/' + encodeURIComponent(p) + '.html';
      }});
    }});
  }}

  // ===== 官职信息弹窗 =====
  function onPosMouseEnter(e) {{
    var el = this;
    var pos = el.getAttribute('data-pos');
    var displayName = el.classList.contains('pos-tag') ? el.textContent.trim() : pos;
    var data = findEvolution(pos);
    var tip = document.getElementById('pos-tooltip');
    if (!data) {{
      tip.innerHTML = '<div class="tip-none">暂无「' + displayName + '」的历官演变数据</div>';
    }} else {{
      var html = '<div class="tip-header">' + displayName + ' <span class="tip-modern">≈ ' + data.modern + '</span></div>';
      if (data.desc) html += '<div class="tip-desc">' + data.desc + '</div>';
      if (data.evolution) {{
        html += '<div class="tip-evolution">';
        for (var dy in data.evolution) {{
          html += '<div class="evo-row"><span class="evo-dynasty">' + dy + '</span><span class="evo-desc">' + data.evolution[dy] + '</span></div>';
        }}
        html += '</div>';
      }}
      html += '<div class="tip-footer" onclick="event.stopPropagation();window.location.href=\\'../positions/' + encodeURIComponent(pos) + '.html\\';">📖 查看详情 →</div>';
      tip.innerHTML = html;
    }}
    tip.style.display = 'block';
  }}

  function onPosMouseMove(e) {{
    var tip = document.getElementById('pos-tooltip');
    var x = e.clientX + 16;
    var y = e.clientY + 10;
    if (x + 390 > window.innerWidth) x = e.clientX - 390;
    if (y + 300 > window.innerHeight) y = window.innerHeight - 310;
    if (x < 4) x = 4;
    if (y < 4) y = 4;
    tip.style.left = x + 'px';
    tip.style.top = y + 'px';
  }}

  function onPosMouseLeave(e) {{
    document.getElementById('pos-tooltip').style.display = 'none';
  }}

  // ===== 俸禄图表 =====
  var salaryChartInstance = null;

  function initSalaryChart() {{
    var chartDom = document.getElementById('salary-chart');
    if (!chartDom || salaryChartInstance) return;
    salaryChartInstance = echarts.init(chartDom);

    var labels = {chart_labels};
    var silverData = {chart_silver};
    var riceData = {chart_rice};

    salaryChartInstance.setOption({{
      tooltip: {{
        trigger: 'axis',
        axisPointer: {{ type: 'shadow' }},
        formatter: function(params) {{
          var d = params[0];
          var idx = d.dataIndex;
          var tip = '<strong>' + labels[idx] + '</strong><br/>';
          {chart_tooltip_silver}
          {chart_tooltip_rice}
          return tip;
        }}
      }},
      legend: {{ data: {chart_legend}, top: 10, textStyle: {{ fontFamily: 'serif', fontSize: 13 }} }},
      grid: {{ left: '3%', right: '4%', bottom: '3%', top: '18%', containLabel: true }},
      xAxis: {{ type: 'category', data: labels, axisLabel: {{ rotate: 45, fontSize: 11, fontFamily: 'serif' }} }},
      yAxis: {{ type: 'value', name: '{chart_yaxis}', nameTextStyle: {{ fontFamily: 'serif' }} }},
      series: [{chart_series}
      ]
    }});
    window.addEventListener('resize', function() {{ salaryChartInstance && salaryChartInstance.resize(); }});
  }}

  // ===== 拆分职位名为独立标签 =====
  function addPosListeners(el) {{
    el.addEventListener('mouseenter', onPosMouseEnter);
    el.addEventListener('mousemove', onPosMouseMove);
    el.addEventListener('mouseleave', onPosMouseLeave);
    el.style.cursor = 'pointer';
    el.addEventListener('click', function(e) {{
      var p = this.getAttribute('data-pos');
      if (p && findEvolution(p)) window.location.href = '../positions/' + encodeURIComponent(p) + '.html';
    }});
  }}

  function splitPositions(cell) {{
    var text = cell.textContent.trim();
    if (!text || cell.querySelector('.pos-tag')) return;
    var parts = text.split(/[、，]/);
    if (parts.length <= 1 && text.indexOf('（') === -1 && text.indexOf('(') === -1) {{
      cell.setAttribute('data-pos', extractPosName(text));
      addPosListeners(cell);
      return;
    }}
    var html = '';
    for (var i = 0; i < parts.length; i++) {{
      var p = parts[i].trim();
      if (!p) continue;
      if (i > 0) html += '、';
      html += '<span class="pos-tag" data-pos="' + extractPosName(p) + '">' + p + '</span>';
    }}
    if (html) {{
      cell.innerHTML = html;
      cell.querySelectorAll('.pos-tag').forEach(addPosListeners);
    }}
  }}

  // ===== 初始化 =====
  document.addEventListener('DOMContentLoaded', function() {{
    initOrgTree();
    // 拆分品级表第二列（主要官职）为独立标签
    document.querySelectorAll('#tab-rank .rank-table td:nth-child(2)').forEach(splitPositions);
    // 拆分外官俸禄表第一列为独立标签
    document.querySelectorAll('#outer-salary-table td:first-child').forEach(splitPositions);
  }});
  </script>
</body>
</html>
'''
    out_dir = DIST_DIR / dynasty
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / 'index.html'
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'  ✅ {dynasty} → {out_path}')
    return str(out_path)


def generate_index_page(dynasty_list, search_index):
    cards = ''
    for d in dynasty_list:
        name = d.get('dynasty', '')
        if not name:
            continue
        period = d.get('period', '')
        capital = d.get('capital', '')
        feature = d.get('overview', {}).get('feature', d.get('overview', {}).get('rankSystem', ''))
        summary = d.get('overview', {}).get('summary', '')
        if not summary:
            summary = f'{period} 定都{capital} · {feature}'
        initial = name[0] if name else '?'
        cards += f'''          <a href="{name}/index.html" class="col-lg-3 col-md-4 col-sm-6 mb-4 text-decoration-none">
            <div class="dynasty-card">
              <div class="card-icon">{initial}</div>
              <h3>{name}朝</h3>
              <div class="period">{period}</div>
              <div class="summary">{summary}</div>
              <div class="feature">{feature}</div>
            </div>
          </a>
'''

    search_json = json.dumps(search_index, ensure_ascii=False)

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>中国古代官职架构可视化</title>
  <link href="{CDN['bootstrap_css']}" rel="stylesheet">
  <style>
    :root {{ --red: #8B0000; --gold: #B8860B; --gold-light: #DAA520; --cream: #FFF8DC; --parchment: #F5F0E1; --dark: #3C2415; --wood: #5C3A21; --border: #C4A97D; }}
    body {{ font-family: "Noto Serif SC", "Source Han Serif SC", "SimSun", "STSong", serif; color: var(--dark); background: var(--cream); }}
    .hero {{ background: linear-gradient(135deg, var(--red), #B22222, var(--red)); color: var(--gold-light); text-align: center; padding: 3rem 2rem 2rem; border-bottom: 4px solid var(--gold); }}
    .hero h1 {{ font-size: 3.5rem; font-weight: 700; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); letter-spacing: 0.3em; }}
    .hero p {{ font-size: 1.2rem; color: #FFE4B5; margin-top: 0.5rem; }}
    .search-box {{ max-width: 520px; margin: 1.5rem auto 0; position: relative; }}
    .search-box input {{ width: 100%; padding: 12px 18px; font-size: 1rem; font-family: inherit; border: 2px solid var(--gold); border-radius: 8px; background: rgba(255,255,255,0.92); color: var(--dark); outline: none; transition: all 0.3s; }}
    .search-box input:focus {{ border-color: var(--red); box-shadow: 0 0 0 3px rgba(139,0,0,0.12); }}
    .search-box input::placeholder {{ color: #aaa; }}
    .search-results {{ display: none; position: absolute; top: 100%; left: 0; right: 0; background: #FFFDF5; border: 1px solid var(--border); border-top: none; border-radius: 0 0 8px 8px; max-height: 380px; overflow-y: auto; z-index: 1000; box-shadow: 0 6px 20px rgba(0,0,0,0.12); }}
    .search-results.show {{ display: block; }}
    .search-item {{ display: flex; align-items: center; padding: 10px 14px; cursor: pointer; border-bottom: 1px solid rgba(196,169,125,0.3); text-decoration: none; color: var(--dark); transition: background 0.15s; }}
    .search-item:last-child {{ border-bottom: none; }}
    .search-item:hover {{ background: rgba(139,0,0,0.06); }}
    .search-item .si-name {{ font-weight: 700; color: var(--red); min-width: 80px; flex-shrink: 0; }}
    .search-item .si-dynasty {{ font-size: 0.8rem; color: var(--gold); margin: 0 10px; flex-shrink: 0; }}
    .search-item .si-modern {{ font-size: 0.82rem; color: var(--wood); opacity: 0.7; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .search-item .si-link {{ margin-left: auto; font-size: 0.75rem; color: var(--gold); flex-shrink: 0; }}
    .search-empty {{ text-align: center; padding: 2rem; color: #999; font-size: 0.9rem; }}
    .clear-search {{ position: absolute; right: 10px; top: 50%; transform: translateY(-50%); background: none; border: none; color: #aaa; font-size: 1.2rem; cursor: pointer; padding: 4px 8px; display: none; }}
    .clear-search:hover {{ color: var(--red); }}
    .dynasty-card {{ background: linear-gradient(135deg, #FFFDF5, var(--cream)); border: 2px solid var(--border); border-radius: 12px; padding: 2rem 1.5rem; text-align: center; transition: all 0.3s; height: 100%; cursor: pointer; }}
    .dynasty-card:hover {{ transform: translateY(-6px); border-color: var(--gold); box-shadow: 0 8px 24px rgba(139,0,0,0.15); }}
    .dynasty-card .card-icon {{ width: 60px; height: 60px; line-height: 60px; background: var(--red); color: var(--gold-light); font-size: 1.8rem; font-weight: 700; border-radius: 50%; margin: 0 auto 1rem; }}
    .dynasty-card h3 {{ color: var(--red); font-size: 1.5rem; font-weight: 700; }}
    .dynasty-card .period {{ color: var(--gold); font-size: 0.9rem; margin-bottom: 0.5rem; }}
    .dynasty-card .summary {{ color: var(--wood); font-size: 0.85rem; margin-bottom: 0.5rem; opacity: 0.8; }}
    .dynasty-card .feature {{ display: inline-block; background: rgba(139,0,0,0.1); color: var(--red); padding: 2px 10px; border-radius: 10px; font-size: 0.8rem; }}
    .section-title {{ color: var(--red); text-align: center; padding: 2rem 0 1rem; font-weight: 700; }}
    @media (max-width: 768px) {{ .hero h1 {{ font-size: 2rem; }} .hero {{ padding: 2rem 1rem; }} }}
  </style>
</head>
<body>
  <div class="hero">
    <h1>中 国 古 代 官 职 架 构</h1>
    <p>历朝官制 · 品级俸禄 · 组织架构</p>
    <div class="search-box">
      <input type="text" id="searchInput" placeholder="🔍 搜索官职名称，如 尚书、丞相、节度使…" autocomplete="off">
      <button class="clear-search" id="clearSearch">✕</button>
      <div class="search-results" id="searchResults"></div>
    </div>
  </div>
  <div class="container py-4">
    <h2 class="section-title">— 选择朝代 —</h2>
    <div class="row g-4 justify-content-center">
{cards}
    </div>
  </div>
  <footer style="background:var(--wood);color:var(--cream);text-align:center;padding:2rem 0;margin-top:3rem;">
    <div class="container">
      <p class="mb-1">数据来源：各正史《职官志》· 百度百科 · 维基百科</p>
      <p class="mb-0" style="opacity:0.7;font-size:0.85rem;">中国古代官职架构可视化项目</p>
    </div>
  </footer>
  <script>
  var SEARCH_INDEX = {search_json};
  var input = document.getElementById('searchInput');
  var results = document.getElementById('searchResults');
  var clearBtn = document.getElementById('clearSearch');
  var selectedIdx = -1;

  function renderItems(items) {{
    if (items.length === 0) {{
      return '<div class="search-empty">未找到匹配的官职</div>';
    }}
    var html = '';
    for (var i = 0; i < items.length; i++) {{
      var item = items[i];
      var link = 'positions/' + encodeURIComponent(item.n) + '.html';
      html += '<a class="search-item" href="' + link + '" data-idx="' + i + '">' +
        '<span class="si-name">' + item.n + '</span>' +
        '<span class="si-dynasty">' + item.d + '朝</span>' +
        '<span class="si-modern">≈ ' + item.m + '</span>' +
        '<span class="si-link">→</span>' +
        '</a>';
    }}
    return html;
  }}

  function doSearch(query) {{
    if (!query) {{
      results.classList.remove('show');
      clearBtn.style.display = 'none';
      return;
    }}
    clearBtn.style.display = 'block';
    var q = query.toLowerCase();
    var matched = [];
    var SEARCH_LIMIT = 30;
    for (var i = 0; i < SEARCH_INDEX.length && matched.length < SEARCH_LIMIT; i++) {{
      if (SEARCH_INDEX[i].n.toLowerCase().indexOf(q) !== -1) {{
        matched.push(SEARCH_INDEX[i]);
      }}
    }}
    results.innerHTML = renderItems(matched);
    results.classList.add('show');
    selectedIdx = -1;
  }}

  input.addEventListener('input', function() {{ doSearch(this.value); }});

  input.addEventListener('keydown', function(e) {{
    var items = results.querySelectorAll('.search-item');
    if (e.key === 'ArrowDown') {{
      e.preventDefault();
      selectedIdx = Math.min(selectedIdx + 1, items.length - 1);
      items.forEach(function(el, i) {{ el.style.background = i === selectedIdx ? 'rgba(139,0,0,0.1)' : ''; }});
      if (selectedIdx >= 0) items[selectedIdx].scrollIntoView({{ block: 'nearest' }});
    }} else if (e.key === 'ArrowUp') {{
      e.preventDefault();
      selectedIdx = Math.max(selectedIdx - 1, -1);
      items.forEach(function(el, i) {{ el.style.background = i === selectedIdx ? 'rgba(139,0,0,0.1)' : ''; }});
    }} else if (e.key === 'Enter' && selectedIdx >= 0 && items[selectedIdx]) {{
      window.location.href = items[selectedIdx].href;
    }} else if (e.key === 'Escape') {{
      results.classList.remove('show');
      input.blur();
    }}
  }});

  input.addEventListener('focus', function() {{ if (this.value) doSearch(this.value); }});

  document.addEventListener('click', function(e) {{
    if (!e.target.closest('.search-box')) results.classList.remove('show');
  }});

  clearBtn.addEventListener('click', function() {{
    input.value = '';
    results.classList.remove('show');
    clearBtn.style.display = 'none';
    input.focus();
  }});
  </script>
</body>
</html>
'''
    out_path = DIST_DIR / 'index.html'
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'  ✅ 首页 → {out_path}')


def main():
    if len(sys.argv) > 1:
        names = sys.argv[1:]
    else:
        names = sorted([p.stem for p in DATA_DIR.glob('*.json') if p.stem != 'dynasties'])

    print(f'📦 开始生成 {len(names)} 个朝代的页面...')
    all_data = []
    pos_data = {}
    for name in names:
        data = load_dynasty_data(name)
        if data is None:
            continue
        all_data.append(data)
        generate_dynasty_page(data, name)
        evo = data.get('positionEvolution', {})
        for pos_name, pos_entry in evo.items():
            if pos_name not in pos_data:
                pos_data[pos_name] = []
            pos_data[pos_name].append({
                'dynasty': data.get('dynasty', name),
                'modern': pos_entry.get('modern', ''),
                'desc': pos_entry.get('desc', ''),
                'evolution': pos_entry.get('evolution', {}),
                'officeHolders': pos_entry.get('officeHolders', []),
            })

    generate_all_unified_pages(pos_data)
    print(f'  🏛️ 生成 {len(pos_data)} 个跨朝官职详情页')

    # Build search index across all dynasties
    search_index = []
    for d in all_data:
        dynasty = d.get('dynasty', '')
        evo = d.get('positionEvolution', {})
        for pos_name, evo_item in evo.items():
            search_index.append({
                'n': pos_name,
                'd': dynasty,
                'm': evo_item.get('modern', ''),
                'h': bool(evo_item.get('officeHolders')),
            })

    # Sort chronologically by period start year
    def period_start(period):
        import re
        m = re.search(r'(前)?(\d+)', period or '')
        if not m:
            return 9999
        n = int(m.group(2))
        return -n if m.group(1) else n

    all_data.sort(key=lambda d: period_start(d.get('period', '')))

    generate_index_page(all_data, search_index)
    print(f'\n🎉 完成！双击 dist/index.html 查看效果')


if __name__ == '__main__':
    main()
