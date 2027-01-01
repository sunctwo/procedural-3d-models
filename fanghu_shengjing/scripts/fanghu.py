"""方壶胜境（圆明园四十景第二十九景）程序化复原。

形制依据：样式雷《方壶胜境北路》图档、唐岱/沈源《圆明园四十景图咏·方壶胜境》、
《日下旧闻考》引《圆明园册》、《圆明园百景图志》。
格局：前部"山"字形汉白玉台基伸入湖中，台上三座重檐亭（迎薰/集瑞/凝祥）；
三孔石拱桥 + 南北两座单间三楼牌坊；中轴三排楼阁（宜春殿/哕鸾殿/琼华楼），
每排左右各一楼；东西穿堂楼；飞阁游廊相连；东蕊珠宫，西三潭印月。

坐标：X 东，Y 北，Z 上。水面 z=0，台基顶 z=2.4。
"""
import bpy, math, random
from mathutils import Vector
import prims, arch
from prims import M

ZL = 2.4      # 台基/陆地顶面
ZP = 2.4      # 山字形台基顶面


def build_water_and_land():
    # 内湖水面
    prims.box('lake', (260, 150, 0.2), (0, -84, -0.1), 'water')
    # 远景大地：避免俯视时地平线以下露出黑色背景
    prims.box('far_ground', (9000, 9000, 0.2), (0, 0, -1.2), 'grass')
    # 北岸陆地（石砌高岸）
    prims.box('land_n', (260, 130, 4.4), (0, 56, 0.2), 'earth')
    prims.box('court', (120, 78, 0.10), (0, 40, ZL + 0.03), 'paving')
    prims.box('quay', (260, 1.2, 2.6), (0, -9.6, 1.1), 'marble', bevel=0.05)
    prims.box('quay_top', (260, 2.2, 0.25), (0, -9.9, ZL + 0.05), 'marble', bevel=0.03)
    # 南岸土山（留豁口通福海）
    for i, (x, a, h) in enumerate([(-72, 34, 7.5), (-30, 22, 5.0), (34, 24, 5.5), (76, 34, 8.0)]):
        arch.hill(f'hill_s{i}', (x, -128, 0.0), a, 16, h, 'grass', seed=i * 3 + 1)
    prims.box('land_s', (260, 40, 2.0), (0, -142, -0.6), 'earth')
    # 北侧后山
    for i, (x, a, h) in enumerate([(-70, 40, 9.0), (-18, 30, 7.0), (30, 32, 8.0), (78, 40, 10.0)]):
        arch.hill(f'hill_n{i}', (x, 104, 1.0), a, 18, h, 'grass', seed=i * 5 + 2)
    # 东西两侧小丘
    for i, (x, y, a, h) in enumerate([(-104, 30, 22, 6.5), (104, 40, 22, 7.0), (-108, -30, 18, 4.5)]):
        arch.hill(f'hill_e{i}', (x, y, 0.6), a, 26, h, 'grass', seed=i * 7 + 3)


def build_shan_platform():
    """山字形汉白玉台基：三爪向南伸入湖中。"""
    parts = [
        ('shan_bar', (0, -25.0), 32.0, 5.0),      # 横梁
        ('shan_mid', (0, -35.5), 14.0, 17.0),     # 中爪（迎薰亭）
        ('shan_w', (-11.5, -31.5), 9.0, 9.0),     # 西爪（凝祥亭）
        ('shan_e', (11.5, -31.5), 9.0, 9.0),      # 东爪（集瑞亭）
    ]
    for nm, (x, y), w, d in parts:
        prims.box(nm, (w, d, 4.4), (x, y, 0.2), 'marble', bevel=0.06)
        prims.box(f'{nm}_cap', (w + 0.5, d + 0.5, 0.30), (x, y, ZP + 0.02), 'marble', bevel=0.04)
        # 螭首（台基外沿的排水兽头）
        n = max(2, int(w / 2.6))
        for i in range(n):
            xx = x - w / 2 + w * (i + 0.5) / n
            prims.box(f'{nm}_chi{i}', (0.22, 0.55, 0.26), (xx, y - d / 2 - 0.22, ZP - 0.35), 'marble', bevel=0.04)
    # 栏杆（沿外轮廓）
    z = ZP + 0.17
    outline = [(-16.0, -27.5), (-16.0, -36.0), (-7.0, -36.0), (-7.0, -44.0), (7.0, -44.0),
               (7.0, -36.0), (16.0, -36.0), (16.0, -27.5), (2.6, -27.5)]
    arch.balustrade('rail_shan_s', [(x, y, z) for x, y in outline], 1.05, post_every=1.6)
    outline2 = [(-2.6, -27.5), (-16.0, -27.5)]
    arch.balustrade('rail_shan_n', [(x, y, z) for x, y in outline2], 1.05, post_every=1.6)
    # 踏跺与临水码头（南、东、西）
    for i in range(6):
        hh = ZP - 0.42 * (i + 1)
        if hh <= 0.1:
            break
        prims.box(f'step_s{i}', (6.0, 0.42, hh), (0, -44.2 - 0.42 * (i + 0.5), hh / 2), 'marble', bevel=0.02)
        prims.box(f'step_w{i}', (0.42, 4.6, hh), (-16.2 - 0.42 * (i + 0.5), -31.5, hh / 2), 'marble', bevel=0.02)
        prims.box(f'step_e{i}', (0.42, 4.6, hh), (16.2 + 0.42 * (i + 0.5), -31.5, hh / 2), 'marble', bevel=0.02)
    # 铜鹿铜鹤（四隅）
    for i, (x, y) in enumerate([(-5.6, -42.5), (5.6, -42.5), (-5.6, -28.6), (5.6, -28.6)]):
        prims.cyl(f'deer{i}_b', 0.42, 0.30, (x, y, ZP + 0.32), 'Z', 'marble', seg=16)
        prims.sphere(f'deer{i}', 0.42, (x, y, ZP + 0.95), 'bronze', scale=(0.75, 1.25, 1.0), seg=14)
        prims.cyl(f'deer{i}_n', 0.10, 0.55, (x, y - 0.42, ZP + 1.45), 'Z', 'bronze', seg=8)
        prims.sphere(f'deer{i}_h', 0.17, (x, y - 0.52, ZP + 1.78), 'bronze', scale=(0.8, 1.3, 0.9), seg=10)


def build_pavilions():
    arch.pavilion('yingxun', 8.6, (0, -35.5), ZP + 0.17, 'yellow', base_h=0.75, col_h=4.2,
                 double=True, lift=0.36, plaque_name=True)
    arch.pavilion('jirui', 5.0, (11.5, -31.5), ZP + 0.17, 'yellow', base_h=0.60, col_h=3.5,
                 double=True, lift=0.32)
    arch.pavilion('ningxiang', 5.0, (-11.5, -31.5), ZP + 0.17, 'yellow', base_h=0.60, col_h=3.5,
                  double=True, lift=0.32)


def build_bridge_and_paifang():
    arch.arch_bridge('bridge', (0, -22.6), (0, -10.4), 0.0, width=4.6, rise=1.5, holes=3)
    arch.paifang('paifang_s', (0, -23.6, ZP + 0.17), w=6.4, hgt=7.8)
    arch.paifang('paifang_n', (0, -9.2, ZL + 0.17), w=6.4, hgt=7.8)


def build_halls():
    # 第一排：宜春殿（中）、锦绮楼（东）、翡翠楼（西）
    arch.hall('yichun', 17.8, 9.6, (0, 6.0), ZL, 'xieshan', 'yellow', 'rim_green',
              base_h=1.3, col_h=4.3, eave=1.7, col_nx=4, col_ny=2, upper_h=3.4,
              plaque_name=True, steps='S')
    for nm, sx in (('jinqi', 1), ('feicui', -1)):
        arch.hall(nm, 9.4, 13.6, (sx * 27.0, 6.5), ZL, 'xieshan', 'yellow', 'rim_blue',
                  base_h=1.0, col_h=3.9, eave=1.5, col_nx=2, col_ny=3, upper_h=3.0, steps=None)
    # 第二排：哕鸾殿（中，最高，紫瓦黄剪边）、紫霞楼（东）、碧云楼（西）
    arch.hall('jueluan', 18.8, 10.2, (0, 31.0), ZL, 'xieshan', 'purple', 'rim_yellow',
              base_h=1.6, col_h=4.8, eave=1.8, col_nx=4, col_ny=2, upper_h=3.9,
              plaque_name=True, steps='S')
    for nm, sx in (('zixia', 1), ('biyun', -1)):
        arch.hall(nm, 11.0, 8.6, (sx * 27.0, 31.0), ZL, 'xieshan', 'yellow', 'rim_green',
                  base_h=1.0, col_h=3.8, eave=1.5, col_nx=3, col_ny=2, upper_h=3.0, steps=None)
    # 第三排：琼华楼（中，略小略低，黄瓦蓝剪边）、千祥阁（东）、万福阁（西）
    arch.hall('qionghua', 16.0, 8.8, (0, 55.0), ZL, 'xieshan', 'yellow', 'rim_blue',
              base_h=1.1, col_h=4.0, eave=1.6, col_nx=4, col_ny=2, upper_h=3.1,
              plaque_name=True, steps='S')
    for nm, sx in (('qianxiang', 1), ('wanfu', -1)):
        arch.hall(nm, 10.4, 8.2, (sx * 27.0, 55.0), ZL, 'xieshan', 'yellow', 'rim_blue',
                  base_h=0.9, col_h=3.6, eave=1.4, col_nx=3, col_ny=2, upper_h=2.9, steps=None)
    # 东西穿堂楼
    for nm, sx in (('chuantang_e', 1), ('chuantang_w', -1)):
        arch.hall(nm, 8.0, 16.0, (sx * 43.5, 43.0), ZL, 'xieshan', 'green', 'rim_yellow',
                  base_h=0.8, col_h=3.5, eave=1.4, col_nx=2, col_ny=4, upper_h=2.8, steps=None)


def build_galleries():
    z = ZL + 0.05
    # 宜春殿 ↔ 锦绮楼/翡翠楼
    for sx in (1, -1):
        arch.gallery(f'g_row1_{sx}', [(sx * 12.4, 6.0, 0), (sx * 20.2, 6.0, 0)], z, w=2.6, col_h=3.0, tile='yellow')
        # 锦绮楼/翡翠楼 → 集瑞亭/凝祥亭（临水廊，折向水中亭）
        arch.gallery(f'g_water_{sx}', [(sx * 27.0, -1.6, 0), (sx * 27.0, -14.0, 0), (sx * 13.6, -14.0, 0),
                                       (sx * 13.6, -26.6, 0)], ZP + 0.05, w=2.4, col_h=2.8)
        # 二三排之间
        arch.gallery(f'g_r23_{sx}', [(sx * 12.6, 31.0, 0), (sx * 19.2, 31.0, 0)], z, w=2.4, col_h=2.9, tile='yellow')
        arch.gallery(f'g_r23b_{sx}', [(sx * 12.2, 55.0, 0), (sx * 19.6, 55.0, 0)], z, w=2.4, col_h=2.9, tile='yellow')
        # 前后排纵向飞阁（复道）
        arch.gallery(f'g_fly_{sx}', [(sx * 6.6, 13.0, 0), (sx * 6.6, 24.0, 0)], z, w=2.8, col_h=3.4, tile='yellow')
        arch.gallery(f'g_fly2_{sx}', [(sx * 6.2, 38.0, 0), (sx * 6.2, 49.0, 0)], z, w=2.8, col_h=3.4, tile='yellow')
        # 侧楼 ↔ 穿堂楼
        arch.gallery(f'g_ct_{sx}', [(sx * 33.4, 43.0, 0), (sx * 38.4, 43.0, 0)], z, w=2.4, col_h=2.9)
        arch.gallery(f'g_ct2_{sx}', [(sx * 33.4, 31.0, 0), (sx * 43.5, 31.0, 0), (sx * 43.5, 34.6, 0)],
                     z, w=2.4, col_h=2.9)
        arch.gallery(f'g_ct3_{sx}', [(sx * 33.2, 55.0, 0), (sx * 43.5, 55.0, 0), (sx * 43.5, 51.4, 0)],
                     z, w=2.4, col_h=2.9)


def build_santan_yinyue():
    """西侧三潭印月：三座葫芦石塔 + 五亭连廊。"""
    for i, (x, y) in enumerate([(-58, -40), (-50, -32), (-62, -30)]):
        arch.stone_pagoda(f'pagoda{i}', (x, y, -0.3), 3.4)
    # 跨水栈桥与亭
    pts = [(-44, -12), (-52, -18), (-60, -24), (-68, -30)]
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        L = math.hypot(x2 - x1, y2 - y1)
        ang = math.atan2(y2 - y1, x2 - x1)
        prims.box(f'st_board{i}', (L + 0.4, 2.2, 0.30), ((x1 + x2) / 2, (y1 + y2) / 2, 0.75), 'stone',
                  bevel=0.03, rot=(0, 0, ang))
        for k in range(3):
            t = k / 2
            prims.cyl(f'st_pier{i}{k}', 0.28, 2.2, (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, -0.3), 'Z',
                      'stone_dark', seg=10)
    for i, (x, y) in enumerate([(-44, -12), (-52, -18), (-60, -24), (-68, -30), (-76, -36)]):
        arch.pavilion(f'st_pav{i}', 3.2, (x, y), 0.0, 'green', base_h=0.9, col_h=2.9, double=False, lift=0.26)
    arch.gallery('st_gallery', [(-44, -12, 0), (-52, -18, 0), (-60, -24, 0), (-68, -30, 0), (-76, -36, 0)],
                 0.90, w=2.2, col_h=2.6, tile='green', roof_h=1.0)
    # 涌金桥（西侧单孔石拱桥）
    arch.arch_bridge('yongjin', (-40, -9.0), (-40, -22.0), 0.0, width=3.4, rise=1.3, holes=1)


def build_ruizhu_gong():
    """东侧蕊珠宫：蕊珠门 + 依仁殿 + 履义殿。"""
    arch.hall('ruizhu_gate', 6.0, 5.0, (56, 4.0), ZL, 'xieshan', 'yellow', 'rim_green',
              base_h=0.7, col_h=3.4, eave=1.3, col_nx=2, col_ny=1, upper_h=0.0, double_eave=False,
              roof_h=2.6, steps='S')
    arch.hall('yiren', 13.0, 8.0, (56, 24.0), ZL, 'xieshan', 'yellow', 'rim_blue',
              base_h=1.0, col_h=3.8, eave=1.5, col_nx=3, col_ny=2, upper_h=3.0, steps='S')
    arch.hall('lvyi', 13.0, 8.0, (56, 46.0), ZL, 'xieshan', 'yellow', 'rim_blue',
              base_h=1.0, col_h=3.8, eave=1.5, col_nx=3, col_ny=2, upper_h=3.0, steps='S')
    for sx in (-1, 1):
        arch.gallery(f'rz_g{sx}', [(56 + sx * 8.6, 24.0, 0), (56 + sx * 8.6, 46.0, 0)], ZL + 0.05,
                     w=2.2, col_h=2.7, tile='green', roof_h=1.0)
    arch.gallery('rz_link', [(48.0, 43.0, 0), (47.4, 43.0, 0)], ZL + 0.05, w=2.2, col_h=2.7, tile='green',
                 roof_h=1.0)


def build_trees():
    rnd = random.Random(7)
    spots = []
    for _ in range(46):
        x = rnd.uniform(-100, 100)
        y = rnd.uniform(60, 96)
        spots.append((x, y))
    for _ in range(18):
        x = rnd.choice([-1, 1]) * rnd.uniform(52, 100)
        y = rnd.uniform(-4, 60)
        spots.append((x, y))
    for _ in range(26):
        x = rnd.uniform(-110, 110)
        y = rnd.uniform(-150, -118)
        spots.append((x, y))
    # 院落内的孤植与假山石
    for i, (x, y) in enumerate([(-14, 18), (14, 18), (-14, 43), (14, 43), (-33, 18), (33, 18),
                               (-33, 43), (33, 43), (-8, 66), (8, 66), (-22, 66), (22, 66)]):
        arch.tree(f'ctree{i}', (x, y, ZL), h=rnd.uniform(6.5, 9.0), r=rnd.uniform(1.6, 2.3), kind='pine')
    for i, (x, y, r) in enumerate([(-17, 19, 1.5), (17, 44, 1.7), (0, 67, 1.9), (-36, 20, 1.4)]):
        prims.sphere(f'rock{i}', r, (x, y, ZL + r * 0.45), 'stone', scale=(1.2, 0.9, 0.8), seg=10)
    for i, (x, y) in enumerate(spots):
        z = 2.4 if y > -10 else (0.4 if y < -110 else 0.0)
        if -95 < x < -38 and -45 < y < -8:
            continue
        if 48 < x < 78 and 0 < y < 56:
            continue
        arch.tree(f'tree{i}', (x, y, z), h=rnd.uniform(7.5, 12.5), r=rnd.uniform(1.9, 3.0),
                  kind='pine' if rnd.random() < 0.72 else 'broad')


def build_all():
    arch.build_materials()
    build_water_and_land()
    build_shan_platform()
    build_pavilions()
    build_bridge_and_paifang()
    build_halls()
    build_galleries()
    build_santan_yinyue()
    build_ruizhu_gong()
    build_trees()
    return len(bpy.data.objects)
