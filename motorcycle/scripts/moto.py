"""程序化摩托车（cafe racer 风格）—— 全部由代码生成，无外部素材。

坐标：X 向前，Y 向左，Z 向上，单位米。原点在两轴中点地面。
关键尺寸：轴距 1.40 / 前轮 R0.315 / 后轮 R0.325 / 座高 0.80 / 油箱顶 1.02
"""
import math
from mathutils import Vector
from prims import (M, cyl, tube, disc_at, box, sphere, lathe, pipe, blob, spring)

# ---- 关键节点 -------------------------------------------------------------
XF, ZF = 0.70, 0.315          # 前轴
XR, ZR = -0.70, 0.325         # 后轴
RF, RR = 0.315, 0.325         # 前/后轮外半径
TY_F, TY_R = 0.058, 0.075     # 前/后胎半宽
HEAD_T = (0.38, 0.0, 1.00)    # 转向头上端
HEAD_B = (0.46, 0.0, 0.84)    # 转向头下端
PIVOT = (-0.15, 0.0, 0.36)    # 摇臂枢轴
SEAT_F = (-0.15, 0.0, 0.76)   # 座垫前端 / 车架节点
CRADLE_B = (-0.15, 0.0, 0.25)  # 摇篮底后
CRADLE_F = (0.32, 0.0, 0.27)  # 摇篮底前
SUB_R = (-0.76, 0.0, 0.83)    # 副车架尾端


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---- 车轮 ----------------------------------------------------------------
def wheel(tag, x, z, R, hw, y=0.0):
    bead = R - 0.100
    tyre = [(bead, -hw * 0.78), (bead + 0.028, -hw), (R - 0.030, -hw * 0.98),
            (R - 0.007, -hw * 0.68), (R, 0.0),
            (R - 0.007, hw * 0.68), (R - 0.030, hw * 0.98),
            (bead + 0.028, hw), (bead, hw * 0.78)]
    lathe(f'{tag}_tyre', tyre, (x, y, z), 'rubber', seg=96)
    rim = [(bead + 0.004, -hw * 0.82), (bead - 0.016, -hw * 0.74),
           (bead - 0.026, -hw * 0.40), (bead - 0.030, 0.0),
           (bead - 0.026, hw * 0.40), (bead - 0.016, hw * 0.74),
           (bead + 0.004, hw * 0.82)]
    lathe(f'{tag}_rim', rim, (x, y, z), 'chrome', seg=96)
    hub_r = 0.048
    cyl(f'{tag}_hub', hub_r, hw * 1.5, (x, y, z), 'Y', 'alu', seg=32)
    cyl(f'{tag}_axle', 0.016, hw * 2.6, (x, y, z), 'Y', 'steel', seg=20)
    # 辐条：交替左右倾斜，交叉编法
    n = 24
    for i in range(n):
        a = 2 * math.pi * i / n
        side = hw * 0.55 if i % 2 == 0 else -hw * 0.55
        a2 = a + (0.22 if i % 4 < 2 else -0.22)
        p1 = (x + hub_r * math.cos(a), y + side, z + hub_r * math.sin(a))
        p2 = (x + (bead - 0.028) * math.cos(a2), y + side * 0.12, z + (bead - 0.028) * math.sin(a2))
        tube(f'{tag}_spk{i}', p1, p2, 0.0048, 'chrome', seg=8)
    # 刹车盘
    for s in (-1, 1):
        dy = s * (hw + 0.012)
        disc = [(0.098, -0.003), (0.158, -0.003), (0.158, 0.003), (0.098, 0.003)]
        lathe(f'{tag}_disc{s}', disc, (x, y + dy, z), 'alu', seg=64)
        for k in range(8):
            a = 2 * math.pi * k / 8
            cyl(f'{tag}_dbolt{s}{k}', 0.007, 0.010,
                (x + 0.078 * math.cos(a), y + dy, z + 0.078 * math.sin(a)), 'Y', 'steel', seg=10)


# ---- 车架 ----------------------------------------------------------------
def frame():
    ht, hb = Vector(HEAD_T), Vector(HEAD_B)
    tube('head_tube', hb, ht, 0.034, 'steel', seg=24)
    tube('backbone', ht, Vector(SEAT_F), 0.024, 'steel', seg=20)
    tube('downtube', hb, Vector(CRADLE_F), 0.020, 'steel', seg=20)
    tube('cradle', Vector(CRADLE_F), Vector(CRADLE_B), 0.020, 'steel', seg=20)
    tube('seattube', Vector(CRADLE_B), Vector(SEAT_F), 0.022, 'steel', seg=20)
    tube('gusset', hb + Vector((-0.02, 0, -0.02)), ht + Vector((-0.10, 0, -0.04)), 0.014, 'steel')
    for s in (-1, 1):
        y = s * 0.115
        top_f = (SEAT_F[0], y, SEAT_F[2])
        top_r = (SUB_R[0], y, SUB_R[2])
        mid = (-0.52, y, 0.60)
        tube(f'sub_top{s}', top_f, top_r, 0.015, 'steel')
        tube(f'sub_low{s}', (SEAT_F[0], y, 0.52), mid, 0.013, 'steel')
        tube(f'sub_up{s}', mid, top_r, 0.013, 'steel')
        tube(f'sub_tie{s}', (-0.40, y, 0.79), mid, 0.011, 'steel')
        # 摇臂
        pv = (PIVOT[0], s * 0.125, PIVOT[2])
        ax = (XR, s * 0.125, ZR)
        tube(f'swing{s}', pv, ax, 0.024, 'alu_dark')
        tube(f'swing_br{s}', (PIVOT[0] - 0.06, s * 0.125, PIVOT[2] + 0.03),
             (XR + 0.14, s * 0.125, ZR + 0.05), 0.012, 'alu_dark')
        # 后减震
        s_bot = (-0.63, s * 0.155, ZR + 0.02)
        s_top = (-0.53, s * 0.150, 0.74)
        tube(f'shock_body{s}', s_bot, s_top, 0.019, 'alu_dark')
        mid_v = Vector(s_bot).lerp(Vector(s_top), 0.18)
        top_v = Vector(s_bot).lerp(Vector(s_top), 0.86)
        spring(f'shock_spring{s}', mid_v, top_v, 0.030, 0.0065, 8.5, 'paint')
        cyl(f'shock_eye_t{s}', 0.016, 0.03, s_top, 'Y', 'steel', seg=14)
        cyl(f'shock_eye_b{s}', 0.016, 0.03, s_bot, 'Y', 'steel', seg=14)
    tube('swing_cross', (PIVOT[0], -0.125, PIVOT[2]), (PIVOT[0], 0.125, PIVOT[2]), 0.026, 'steel')
    tube('sub_cross', (SUB_R[0] + 0.03, -0.115, SUB_R[2]), (SUB_R[0] + 0.03, 0.115, SUB_R[2]), 0.012, 'steel')


# ---- 前叉与前部 ----------------------------------------------------------
def front_end():
    ht = Vector(HEAD_T)
    axis = (Vector((XF, 0, ZF)) - ht).normalized()
    for s in (-1, 1):
        y = s * 0.098
        top = ht + Vector((0, y, 0))
        bot = Vector((XF, y, ZF))
        split = top.lerp(bot, 0.56)
        tube(f'fork_st{s}', top, split, 0.021, 'chrome', seg=20)
        tube(f'fork_sl{s}', split, bot, 0.030, 'black', seg=20)
        cyl(f'fork_cap{s}', 0.026, 0.016, top + Vector((0, 0, 0.008)), 'Z', 'alu', seg=18)
        tube(f'fork_dust{s}', split - axis * 0.03, split + axis * 0.01, 0.033, 'rubber', seg=20)
        # 刹车卡钳
        box(f'caliper{s}', (0.075, 0.045, 0.060),
            (XF - 0.095, s * (TY_F + 0.028), ZF + 0.105), 'alu_dark', bevel=0.008,
            rot=(0, math.radians(-38), 0))
    # 上下联板
    for nm, t in (('upper', 0.0), ('lower', 0.14)):
        c = ht.lerp(Vector((XF, 0, ZF)), t)
        box(f'clamp_{nm}', (0.075, 0.27, 0.028), c + Vector((0.0, 0, 0)), 'alu_dark',
            bevel=0.008, direction=axis)
    # 前挡泥板
    fender = [(RF + 0.018, -TY_F * 1.15), (RF + 0.026, -TY_F * 0.9),
              (RF + 0.026, TY_F * 0.9), (RF + 0.018, TY_F * 1.15)]
    lathe('fender_f', fender, (XF, 0, ZF), 'paint', seg=40,
          arc=math.radians(92), a0=math.radians(48), closed=True)
    for s in (-1, 1):
        tube(f'fender_stay{s}', (XF, s * (TY_F + 0.005), ZF),
             (XF - 0.05, s * (TY_F + 0.012), ZF + RF + 0.02), 0.006, 'steel')
    # 大灯
    hl = Vector((0.555, 0.0, 0.945))
    bucket = [(0.0001, -0.105), (0.035, -0.100), (0.068, -0.070), (0.084, -0.025),
              (0.090, 0.012), (0.094, 0.020), (0.086, 0.020)]
    lathe('headlamp_bucket', bucket, hl, 'chrome', seg=64, axis='X', closed=False)
    cyl('headlamp_rim', 0.094, 0.022, hl + Vector((0.012, 0, 0)), 'X', 'chrome', seg=64)
    lens = [(0.0001, 0.024), (0.050, 0.020), (0.080, 0.012), (0.086, 0.004)]
    lathe('headlamp_lens', lens, hl, 'glass', seg=64, axis='X', closed=False)
    tube('headlamp_mount', (0.50, 0, 0.90), (0.52, 0, 0.93), 0.014, 'steel')
    for s in (-1, 1):
        cyl(f'inst{s}', 0.038, 0.030, (0.475, s * 0.048, 1.045), 'Z', 'chrome', seg=28)
        cyl(f'inst_face{s}', 0.033, 0.004, (0.475, s * 0.048, 1.062), 'Z', 'black', seg=28)
        sphere(f'turn_f{s}', 0.022, (0.50, s * 0.185, 0.90), 'amber', scale=(1.0, 1.0, 1.0))
        tube(f'turn_f_st{s}', (0.50, s * 0.098, 0.90), (0.50, s * 0.170, 0.90), 0.006, 'black')


# ---- 发动机（V 型双缸，风冷）--------------------------------------------
def engine():
    box('crankcase', (0.44, 0.26, 0.27), (0.04, 0, 0.335), 'alu_dark', bevel=0.04, bseg=4)
    box('gearbox', (0.27, 0.235, 0.225), (-0.215, 0, 0.330), 'alu_dark', bevel=0.035, bseg=4)
    # 侧盖
    cyl('primary_cover', 0.125, 0.060, (-0.06, 0.150, 0.340), 'Y', 'alu', seg=48)
    cyl('primary_cap', 0.060, 0.070, (-0.06, 0.150, 0.340), 'Y', 'chrome', seg=32)
    cyl('clutch_cover', 0.100, 0.050, (-0.21, -0.135, 0.340), 'Y', 'alu', seg=48)
    cyl('clutch_cap', 0.045, 0.060, (-0.21, -0.135, 0.340), 'Y', 'chrome', seg=28)
    cyl('stator_cover', 0.075, 0.045, (0.13, -0.140, 0.330), 'Y', 'alu', seg=40)
    for k, (dx, dz) in enumerate([(0.0, 0.0), (0.075, 0.0), (0.038, 0.065), (-0.075, 0.0), (-0.038, -0.065)]):
        cyl(f'case_bolt{k}', 0.008, 0.008, (-0.06 + dx * 1.45, 0.181, 0.340 + dz * 1.45), 'Y', 'steel', seg=10)

    tilt = math.radians(26)
    for nm, base, sgn in (('front', Vector((0.115, 0, 0.445)), 1), ('rear', Vector((-0.035, 0, 0.445)), -1)):
        d = Vector((sgn * math.sin(tilt), 0, math.cos(tilt)))
        tube(f'cyl_{nm}', base, base + d * 0.165, 0.074, 'alu', seg=40)
        for i in range(9):
            disc_at(f'fin_{nm}{i}', base, d, 0.030 + i * 0.014, 0.096 + (0.006 if i % 2 else 0), 'alu', thick=0.0055)
        # 缸盖
        hb = base + d * 0.165
        box(f'head_{nm}', (0.165, 0.175, 0.060), hb + d * 0.030, 'alu', bevel=0.012, direction=d)
        for i in range(3):
            disc_at(f'hfin_{nm}{i}', hb, d, 0.012 + i * 0.020, 0.104, 'alu', thick=0.005)
        box(f'rocker_{nm}', (0.125, 0.140, 0.045), hb + d * 0.080, 'chrome', bevel=0.018, direction=d)
        for s in (-1, 1):
            cyl(f'plug_{nm}{s}', 0.011, 0.050,
                hb + d * 0.030 + Vector((s * 0.045, s * 0.0, 0)) + Vector((0, s * 0.095, 0)), 'Y', 'black', seg=12)
        # 排气口
        ex = hb + d * 0.020 + Vector((sgn * 0.085, -0.045, -0.005))
        cyl(f'ex_port_{nm}', 0.032, 0.030, ex, 'X', 'alu_dark', seg=20)

    # 化油器 / 空滤
    box('carb', (0.075, 0.14, 0.085), (0.04, 0, 0.585), 'alu', bevel=0.012)
    cyl('airfilter', 0.062, 0.085, (0.04, 0.135, 0.585), 'Y', 'black', seg=32)
    cyl('airfilter_c', 0.066, 0.012, (0.04, 0.180, 0.585), 'Y', 'chrome', seg=32)

    # 排气：前缸绕右侧向后，后缸汇入
    p_f = [(0.20, -0.045, 0.555), (0.33, -0.105, 0.50), (0.36, -0.150, 0.36),
           (0.22, -0.175, 0.255), (-0.10, -0.185, 0.235), (-0.42, -0.185, 0.270)]
    pipe('exhaust_f', p_f, 0.024, 'chrome', res=16)
    p_r = [(-0.10, -0.045, 0.555), (-0.22, -0.100, 0.50), (-0.30, -0.150, 0.38),
           (-0.40, -0.185, 0.285), (-0.42, -0.185, 0.270)]
    pipe('exhaust_r', p_r, 0.024, 'chrome', res=16)
    # 扩口消音器
    mega = [(0.0001, -0.250), (0.058, -0.250), (0.062, -0.240), (0.060, -0.215),
            (0.036, 0.000), (0.034, 0.012), (0.0001, 0.012)]
    ob = lathe('megaphone', mega, (-0.42, -0.185, 0.270), 'chrome', seg=48, axis='X', closed=False)
    ob.rotation_euler = (0, math.radians(90 + 9), 0)
    cyl('mega_in', 0.030, 0.030, (-0.415, -0.185, 0.269), 'X', 'steel', seg=20)
    tube('mega_hanger', (-0.62, -0.185, 0.31), (-0.60, -0.115, 0.60), 0.007, 'steel')


# ---- 油箱 / 座垫 / 尾部 --------------------------------------------------
def tank_and_seat():
    def tank(u, v, w):
        t = (u + 1) / 2
        L, W, H = 0.62, 0.325, 0.24
        wy = 0.50 + 0.50 * smooth(t * 1.15)
        hz = 0.70 + 0.30 * smooth(t * 1.1)
        z = w * H / 2 * hz if w > 0 else w * H / 2 * 0.30
        knee = 1.0 - 0.10 * math.exp(-((t - 0.35) / 0.22) ** 2) * (1 if w < 0.2 else 0)
        return (u * L / 2, v * W / 2 * wy * knee, z)

    blob('tank', tank, (0.160, 0, 0.940), 'paint', cuts=10, n=2.6)
    # 油箱饰条
    def stripe(u, v, w):
        t = (u + 1) / 2
        L, W, H = 0.62, 0.325, 0.24
        wy = 0.50 + 0.50 * smooth(t * 1.15)
        hz = 0.70 + 0.30 * smooth(t * 1.1)
        z = w * H / 2 * hz if w > 0 else w * H / 2 * 0.30
        return (u * L / 2, v * W / 2 * wy, z)

    for s in (-1, 1):
        pts = []
        for i in range(15):
            t = 0.10 + 0.80 * i / 14
            u = t * 2 - 1
            v = s * 0.985
            x, y, z = stripe(u, v, 0.06)
            pts.append((x + 0.160, y, z + 0.940))
        pipe(f'tank_stripe{s}', pts, 0.007, 'stripe', res=4, bres=4)
    cyl('tank_cap', 0.032, 0.014, (0.33, 0, 1.056), 'Z', 'chrome', seg=28)
    box('tank_badge', (0.11, 0.004, 0.030), (0.25, -0.163, 0.975), 'chrome', bevel=0.002)
    box('tank_badge2', (0.11, 0.004, 0.030), (0.25, 0.163, 0.975), 'chrome', bevel=0.002)

    def seat(u, v, w):
        t = (u + 1) / 2          # 0 尾端 → 1 前端
        L, W, H = 0.62, 0.315, 0.105
        wy = 0.66 + 0.34 * smooth(t * 1.25)
        hump = 1.0 + 1.25 * max(0.0, 1 - t * 2.6) ** 2
        z = w * H / 2 * hump if w > 0 else w * H / 2 * 0.45
        return (u * L / 2, v * W / 2 * wy, z)

    blob('seat', seat, (-0.460, 0, 0.828), 'leather', cuts=10, n=2.7)
    box('seat_base', (0.58, 0.24, 0.030), (-0.460, 0, 0.778), 'black', bevel=0.008)
    # 尾部驼峰整流罩
    def cowl(u, v, w):
        t = (u + 1) / 2
        L, W, H = 0.26, 0.30, 0.115
        wy = 0.55 + 0.45 * smooth(t * 1.2)
        z = w * H / 2 * (0.35 + 0.65 * smooth(t * 1.3)) if w > 0 else w * H / 2 * 0.2
        return (u * L / 2, v * W / 2 * wy, z)

    blob('cowl', cowl, (-0.785, 0, 0.850), 'paint', cuts=9, n=2.8)
    # 尾灯 / 后转向灯 / 牌照架
    cyl('tail_lamp', 0.030, 0.020, (-0.905, 0, 0.815), 'X', 'tail', seg=28)
    cyl('tail_ring', 0.035, 0.016, (-0.900, 0, 0.815), 'X', 'chrome', seg=28)
    for s in (-1, 1):
        sphere(f'turn_r{s}', 0.020, (-0.80, s * 0.165, 0.80), 'amber')
        tube(f'turn_r_st{s}', (-0.80, s * 0.115, 0.80), (-0.80, s * 0.150, 0.80), 0.006, 'black')
    tube('plate_arm', (-0.80, 0, 0.78), (-0.86, 0, 0.60), 0.008, 'steel')
    box('plate', (0.006, 0.18, 0.11), (-0.865, 0, 0.585), 'black', bevel=0.002, rot=(0, math.radians(-12), 0))
    # 尾部扶手环
    pipe('grab_rail', [(-0.60, -0.150, 0.865), (-0.79, -0.140, 0.905), (-0.945, 0.0, 0.915),
                        (-0.79, 0.140, 0.905), (-0.60, 0.150, 0.865)], 0.0085, 'chrome', res=14)
    # 后挡泥板
    fender = [(RR + 0.020, -TY_R * 1.05), (RR + 0.028, -TY_R * 0.85),
              (RR + 0.028, TY_R * 0.85), (RR + 0.020, TY_R * 1.05)]
    lathe('fender_r', fender, (XR, 0, ZR), 'black', seg=40,
          arc=math.radians(105), a0=math.radians(55), closed=True)


# ---- 车把 / 脚踏 / 传动 --------------------------------------------------
def controls():
    hb = Vector((0.355, 0, 1.045))
    pts = [(hb.x - 0.050, -0.345, hb.z + 0.005), (hb.x - 0.018, -0.215, hb.z + 0.020),
           (hb.x, 0.0, hb.z), (hb.x - 0.018, 0.215, hb.z + 0.020),
           (hb.x - 0.050, 0.345, hb.z + 0.005)]
    pipe('handlebar', pts, 0.0125, 'chrome', res=14)
    for s in (-1, 1):
        g1 = Vector((hb.x - 0.042, s * 0.302, hb.z + 0.010))
        g2 = Vector((hb.x - 0.053, s * 0.395, hb.z + 0.004))
        tube(f'grip{s}', g1, g2, 0.0175, 'rubber', seg=20)
        tube(f'bar_end{s}', g2, g2 + (g2 - g1).normalized() * 0.018, 0.019, 'chrome', seg=20)
        lever_a = Vector((hb.x + 0.012, s * 0.290, hb.z + 0.012))
        lever_b = Vector((hb.x + 0.016, s * 0.400, hb.z + 0.000))
        tube(f'lever{s}', lever_a, lever_b, 0.006, 'alu', seg=10)
        box(f'lever_perch{s}', (0.035, 0.030, 0.028), (hb.x - 0.022, s * 0.288, hb.z + 0.012), 'black', bevel=0.005)
        # 后视镜
        m_base = Vector((hb.x - 0.028, s * 0.275, hb.z + 0.014))
        m_top = Vector((hb.x - 0.050, s * 0.320, hb.z + 0.175))
        tube(f'mirror_st{s}', m_base, m_top, 0.006, 'chrome', seg=10)
        sphere(f'mirror{s}', 0.050, m_top, 'chrome', scale=(0.30, 1.0, 0.80))
        # 升高码
        tube(f'riser{s}', (HEAD_T[0] - 0.010, s * 0.045, HEAD_T[2] + 0.010),
             (hb.x, s * 0.045, hb.z - 0.008), 0.012, 'alu_dark', seg=14)
        # 脚踏
        peg_c = Vector((-0.16, s * 0.165, 0.315))
        tube(f'peg_arm{s}', (-0.15, s * 0.110, 0.325), peg_c, 0.012, 'alu_dark', seg=12)
        tube(f'peg{s}', peg_c, peg_c + Vector((0, s * 0.095, 0)), 0.016, 'rubber', seg=16)
        # 后制动 / 换挡杆
        tube(f'shift{s}', (-0.02, s * 0.150, 0.335), (0.09, s * 0.175, 0.300), 0.007, 'alu', seg=10)
        tube(f'shift_tip{s}', (0.09, s * 0.175, 0.300), (0.09, s * 0.215, 0.300), 0.011, 'rubber', seg=12)
    # 刹车油管 / 离合线
    pipe('brake_line', [(0.345, 0.205, 1.055), (0.47, 0.125, 0.94), (0.56, 0.105, 0.62), (0.635, 0.088, 0.45)], 0.0042, 'black', res=14)
    pipe('clutch_cable', [(0.345, -0.205, 1.055), (0.44, -0.105, 0.92), (0.30, -0.05, 0.74), (0.08, 0.0, 0.615)], 0.0042, 'black', res=14)
    # 侧支架
    tube('sidestand', (-0.05, 0.130, 0.270), (-0.30, 0.150, 0.235), 0.010, 'steel', seg=12)
    box('sidestand_foot', (0.05, 0.012, 0.030), (-0.305, 0.152, 0.232), 'steel', bevel=0.002)
    # 链轮与链条（左侧）
    sp = [(0.030, -0.004), (0.098, -0.004), (0.104, 0.0), (0.098, 0.004), (0.030, 0.004)]
    lathe('sprocket_r', sp, (XR, 0.118, ZR), 'steel', seg=48)
    cyl('sprocket_f', 0.040, 0.008, (-0.13, 0.118, 0.345), 'Y', 'steel', seg=24)
    for sgn, dz in ((1, 0.098), (-1, -0.098)):
        tube(f'chain{sgn}', (-0.13, 0.118, 0.345 + sgn * 0.040), (XR, 0.118, ZR + dz), 0.008, 'steel', seg=10)
    # 后制动盘
    disc = [(0.070, -0.003), (0.135, -0.003), (0.135, 0.003), (0.070, 0.003)]
    lathe('disc_r', disc, (XR, -(TY_R + 0.012), ZR), 'alu', seg=48)
    box('caliper_r', (0.070, 0.042, 0.055), (XR + 0.085, -(TY_R + 0.028), ZR + 0.085),
        'alu_dark', bevel=0.008, rot=(0, math.radians(42), 0))


# ---- 总装 ----------------------------------------------------------------
def build_motorcycle():
    wheel('wf', XF, ZF, RF, TY_F)
    wheel('wr', XR, ZR, RR, TY_R)
    frame()
    front_end()
    engine()
    tank_and_seat()
    controls()
    return len([o for o in __import__('bpy').data.objects])
