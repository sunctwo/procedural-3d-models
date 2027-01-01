"""中国古建筑程序化构件库：举折屋面、重檐、攒尖、斗拱层、栏杆、游廊、石拱桥、牌坊、石塔。

约定：X 向东，Y 向北，Z 向上，单位米。屋面用"高度场"参数化，
z(t) = h * t**curve  → 檐口平缓、近脊陡峻，即"举折"。
"""
import bpy, bmesh, math
from mathutils import Vector
import prims
from prims import M, finish, COL


# ---------------------------------------------------------------- 材质
def mat_tile(name, color, rough=0.22, bands='X', scale=9.0):
    """琉璃瓦：基础色 + 波纹凹凸模拟瓦垄。bands 指定瓦垄垂直方向。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 0.35
    b.inputs['Coat Roughness'].default_value = 0.08
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'
    wv.bands_direction = bands
    wv.wave_profile = 'SIN'
    wv.inputs['Scale'].default_value = scale
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.85
    bp.inputs['Distance'].default_value = 0.06
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    M[name] = m
    return m


def mat_water(name='water'):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.035, 0.075, 0.070, 1)
    b.inputs['Roughness'].default_value = 0.035
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['IOR'].default_value = 1.333
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.55
    nz.inputs['Detail'].default_value = 4.0
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.045
    bp.inputs['Distance'].default_value = 0.10
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    M[name] = m
    return m


def build_materials():
    # 琉璃瓦：X/Y 两向，供前后坡与两山坡分别使用
    for nm, col in (('yellow', (0.62, 0.34, 0.025)), ('green', (0.035, 0.20, 0.10)),
                    ('blue', (0.03, 0.09, 0.34)), ('purple', (0.20, 0.045, 0.30)),
                    ('grey', (0.22, 0.23, 0.25))):
        mat_tile(f'tile_{nm}_x', col, bands='X')
        mat_tile(f'tile_{nm}_y', col, bands='Y')
    prims.mat('rim_yellow', (0.70, 0.42, 0.05), rough=0.22, coat=0.4)
    prims.mat('rim_green', (0.04, 0.24, 0.12), rough=0.22, coat=0.4)
    prims.mat('rim_blue', (0.035, 0.11, 0.40), rough=0.22, coat=0.4)
    prims.mat('rim_purple', (0.24, 0.06, 0.34), rough=0.22, coat=0.4)
    prims.mat('ridge', (0.24, 0.26, 0.28), rough=0.42)
    prims.mat('marble', (0.58, 0.57, 0.54), rough=0.44)
    prims.mat('stone', (0.46, 0.45, 0.43), rough=0.65)
    prims.mat('stone_dark', (0.42, 0.41, 0.39), rough=0.70)
    prims.mat('vermilion', (0.29, 0.032, 0.022), rough=0.38, coat=0.20)
    prims.mat('vermilion_dk', (0.22, 0.025, 0.016), rough=0.44)
    prims.mat('beam_blue', (0.05, 0.16, 0.36), rough=0.36, coat=0.3)
    prims.mat('beam_green', (0.06, 0.28, 0.19), rough=0.36, coat=0.3)
    prims.mat('gold', (0.85, 0.62, 0.16), metallic=1.0, rough=0.24)
    prims.mat('lattice', (0.40, 0.05, 0.035), rough=0.40)
    prims.mat('paper', (0.34, 0.31, 0.25), rough=0.80)
    prims.mat('bronze', (0.36, 0.26, 0.13), metallic=1.0, rough=0.36)
    prims.mat('earth', (0.13, 0.11, 0.08), rough=0.90)
    prims.mat('paving', (0.26, 0.25, 0.23), rough=0.72)
    prims.mat('grass', (0.14, 0.22, 0.10), rough=0.88)
    prims.mat('pine', (0.045, 0.115, 0.060), rough=0.80)
    prims.mat('trunk', (0.13, 0.085, 0.055), rough=0.85)
    prims.mat('sand', (0.46, 0.42, 0.34), rough=0.85)
    mat_water()


# ---------------------------------------------------------------- 屋面
def _ring(ax, by, m):
    """矩形环上的点（逆时针），每边 m 段，共 4m 个。"""
    pts = []
    for i in range(m):
        pts.append((ax - 2 * ax * i / m, -by))
    for i in range(m):
        pts.append((-ax, -by + 2 * by * i / m))
    for i in range(m):
        pts.append((-ax + 2 * ax * i / m, by))
    for i in range(m):
        pts.append((ax, by - 2 * by * i / m))
    return pts


def roof(name, a0, b0, a1, b1, h, loc=(0, 0, 0), m=8, n=12, curve=1.55, lift=0.30,
         tile='yellow', z0=0.0, cap=True):
    """坡屋面：外圈矩形 (a0,b0) 收到内圈矩形 (a1,b1)，总高 h。
    lift 为翼角起翘量；tile 为琉璃瓦色名。返回对象。"""
    bm = bmesh.new()
    rings = []
    for k in range(n + 1):
        t = k / n
        ax = a0 + (a1 - a0) * t
        by = b0 + (b1 - b0) * t
        z = z0 + h * (t ** curve)
        ring = []
        for (x, y) in _ring(ax, by, m):
            c = (abs(x) / max(ax, 1e-6)) * (abs(y) / max(by, 1e-6))
            zz = z + lift * (c ** 2) * ((1 - t) ** 2)
            ring.append(bm.verts.new((x + loc[0], y + loc[1], zz + loc[2])))
        rings.append(ring)
    cnt = 4 * m
    for k in range(n):
        r1, r2 = rings[k], rings[k + 1]
        for i in range(cnt):
            j = (i + 1) % cnt
            bm.faces.new((r1[i], r1[j], r2[j], r2[i]))
    if cap and (a1 > 0.02 and b1 > 0.02):
        bm.faces.new(rings[-1])
    ob = finish(name, bm, None, sharp=50)
    me = ob.data
    me.materials.append(M[f'tile_{tile}_x'])
    me.materials.append(M[f'tile_{tile}_y'])
    bm2 = bmesh.new()
    bm2.from_mesh(me)
    bm2.normal_update()
    for f in bm2.faces:
        f.material_index = 0 if abs(f.normal.y) >= abs(f.normal.x) else 1
    bm2.to_mesh(me)
    bm2.free()
    for p in me.polygons:
        p.use_smooth = True
    return ob


def ridge_line(name, p1, p2, w=0.22, hgt=0.30, mat='ridge'):
    """屋脊：沿两点生成一条带状脊。"""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= hgt
        v.co.z *= d.length
    ob = finish(name, bm, mat, smooth=False)
    ob.location = (p1 + p2) / 2
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return ob


def ridge_curve(name, pts, w=0.20, hgt=0.24, mat='ridge'):
    """沿折线的屋脊（垂脊/戗脊），分段生成。"""
    for i in range(len(pts) - 1):
        ridge_line(f'{name}_{i}', pts[i], pts[i + 1], w, hgt, mat)


def wenshou(name, loc, size=0.6, mat='ridge'):
    """正脊吻兽：简化为收分的方块 + 翘尾。"""
    prims.box(f'{name}_b', (size * 0.42, size * 0.9, size * 0.85), loc, mat, bevel=0.05)
    prims.box(f'{name}_t', (size * 0.30, size * 0.55, size * 0.55),
              (loc[0], loc[1], loc[2] + size * 0.55), mat, bevel=0.04)


def xieshan(name, a, b, h, loc=(0, 0, 0), tile='yellow', trim='rim_green',
            curve=1.55, lift=0.30, m=8, n=12, ridge_ratio=0.52, hip_h=0.42):
    """歇山顶：下部四坡（庑殿段）+ 上部两坡（悬山段）+ 两端山花。
    a = 半面阔（x 向），b = 半进深（y 向），h = 屋顶总高。"""
    a_r = a * ridge_ratio          # 上段悬山的半宽（山花位置）
    b_r = b * 0.42                 # 上段起点进深
    h1 = h * hip_h
    roof(f'{name}_hip', a, b, a_r, b_r, h1, loc, m, n, curve, lift, tile)
    roof(f'{name}_top', a_r, b_r, a_r, 0.0, h - h1, loc, m, 6, 1.35, 0.0, tile, z0=h1)
    z = loc[2]
    # 山花板
    for s in (-1, 1):
        bm = bmesh.new()
        x = loc[0] + s * a_r
        v1 = bm.verts.new((x, loc[1] - b_r, z + h1))
        v2 = bm.verts.new((x, loc[1] + b_r, z + h1))
        v3 = bm.verts.new((x, loc[1], z + h))
        bm.faces.new((v1, v2, v3) if s > 0 else (v2, v1, v3))
        finish(f'{name}_shan{s}', bm, 'vermilion_dk', smooth=False)
        # 博风板
        ridge_curve(f'{name}_bofeng{s}', [(x, loc[1] - b_r, z + h1), (x, loc[1], z + h),
                                          (x, loc[1] + b_r, z + h1)], 0.10, 0.22, trim)
    # 正脊 + 吻兽
    ridge_line(f'{name}_ridge', (loc[0] - a_r, loc[1], z + h + 0.10),
               (loc[0] + a_r, loc[1], z + h + 0.10), 0.26, 0.34)
    wenshou(f'{name}_ws_l', (loc[0] - a_r + 0.15, loc[1], z + h + 0.25), 0.75)
    wenshou(f'{name}_ws_r', (loc[0] + a_r - 0.15, loc[1], z + h + 0.25), 0.75)
    # 垂脊（沿上段两坡边缘）
    for s in (-1, 1):
        for sy in (-1, 1):
            ridge_curve(f'{name}_chui{s}{sy}',
                        [(loc[0] + s * a_r, loc[1], z + h), (loc[0] + s * a_r, loc[1] + sy * b_r, z + h1)],
                        0.20, 0.26)
    # 戗脊（沿下段四坡的角线）
    for sx in (-1, 1):
        for sy in (-1, 1):
            ridge_curve(f'{name}_qiang{sx}{sy}',
                        [(loc[0] + sx * a_r, loc[1] + sy * b_r, z + h1 + 0.05),
                         (loc[0] + sx * a, loc[1] + sy * b, z + 0.05 + lift * 0.9)], 0.20, 0.26)
    return h


def zanjian(name, a, b, h, loc=(0, 0, 0), tile='yellow', curve=1.7, lift=0.32, m=6, n=12,
            baoding=True, finial=1.1):
    """攒尖顶：四坡收于一点 + 宝顶。"""
    roof(f'{name}_roof', a, b, 0.0, 0.0, h, loc, m, n, curve, lift, tile)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ridge_curve(f'{name}_qiang{sx}{sy}',
                        [(loc[0], loc[1], loc[2] + h), (loc[0] + sx * a, loc[1] + sy * b, loc[2] + lift * 0.9)],
                        0.18, 0.24)
    if baoding:
        prof = [(0.0001, 0.0), (0.42 * finial, 0.0), (0.48 * finial, 0.18 * finial),
                (0.30 * finial, 0.40 * finial), (0.40 * finial, 0.62 * finial),
                (0.26 * finial, 0.86 * finial), (0.12 * finial, 1.00 * finial),
                (0.18 * finial, 1.14 * finial), (0.0001, 1.42 * finial)]
        prims.lathe(f'{name}_baoding', prof, (loc[0], loc[1], loc[2] + h - 0.05), 'gold',
                    seg=24, axis='Z', closed=False)
    return h


def wudian(name, a, b, h, loc=(0, 0, 0), tile='yellow', curve=1.5, lift=0.32, m=8, n=12, ridge_ratio=0.55):
    """庑殿顶：四坡，正脊长 2*(a - b*(1-ridge_ratio))。"""
    a_r = a - b * (1 - ridge_ratio)
    roof(f'{name}_roof', a, b, a_r, 0.0, h, loc, m, n, curve, lift, tile)
    z = loc[2]
    ridge_line(f'{name}_ridge', (loc[0] - a_r, loc[1], z + h + 0.10), (loc[0] + a_r, loc[1], z + h + 0.10), 0.28, 0.36)
    wenshou(f'{name}_ws_l', (loc[0] - a_r + 0.15, loc[1], z + h + 0.25), 0.8)
    wenshou(f'{name}_ws_r', (loc[0] + a_r - 0.15, loc[1], z + h + 0.25), 0.8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ridge_curve(f'{name}_chui{sx}{sy}',
                        [(loc[0] + sx * a_r, loc[1], z + h + 0.05),
                         (loc[0] + sx * a, loc[1] + sy * b, z + 0.05 + lift * 0.9)], 0.22, 0.28)
    return h


# ---------------------------------------------------------------- 台基 / 柱 / 额枋
def platform(name, w, d, h, loc=(0, 0, 0), mat='marble', steps=0, step_dir='S', margin=0.0):
    """台基：w 为东西宽，d 为南北深，loc 为台基底面中心。"""
    prims.box(name, (w + margin, d + margin, h), (loc[0], loc[1], loc[2] + h / 2), mat, bevel=0.04)
    if steps > 0:
        sw = min(w * 0.42, 7.0)
        run = 0.30
        rise = h / (steps + 1)
        for i in range(steps):
            hh = h - rise * (i + 1)
            if hh <= 0.02:
                break
            off = run * (i + 1) + 0.15
            if step_dir in ('S', 'N'):
                sgn = -1 if step_dir == 'S' else 1
                prims.box(f'{name}_st{i}', (sw, run, hh),
                          (loc[0], loc[1] + sgn * (d / 2 + off - run / 2), loc[2] + hh / 2), mat, bevel=0.02)
            else:
                sgn = 1 if step_dir == 'E' else -1
                prims.box(f'{name}_st{i}', (run, min(d * 0.42, 6.0), hh),
                          (loc[0] + sgn * (w / 2 + off - run / 2), loc[1], loc[2] + hh / 2), mat, bevel=0.02)


def column(name, x, y, z0, h, r=0.24, mat='vermilion', base=True, seg=14):
    prims.cyl(name, r, h, (x, y, z0 + h / 2), 'Z', mat, seg=seg)
    if base:
        prims.cyl(f'{name}_base', r * 1.55, 0.12, (x, y, z0 + 0.06), 'Z', 'marble', seg=seg)


def columns(name, w, d, nx, ny, z0, h, r=0.24, mat='vermilion', center=(0, 0), edge_only=True):
    """柱网：nx×ny 根，w×d 为柱网外廓。edge_only=True 时只生成外圈柱。"""
    cx, cy = center
    for i in range(nx + 1):
        for j in range(ny + 1):
            if edge_only and not (i in (0, nx) or j in (0, ny)):
                continue
            x = cx - w / 2 + w * i / nx
            y = cy - d / 2 + d * j / ny
            column(f'{name}_c{i}{j}', x, y, z0, h, r, mat)


def beam_ring(name, w, d, z, hgt=0.55, th=0.30, mat='beam_blue', center=(0, 0), inset=0.0):
    """额枋：绕柱网外廓一圈的水平梁。"""
    cx, cy = center
    w2, d2 = w - inset, d - inset
    prims.box(f'{name}_s', (w2 + th, th, hgt), (cx, cy - d2 / 2, z + hgt / 2), mat, bevel=0.02)
    prims.box(f'{name}_n', (w2 + th, th, hgt), (cx, cy + d2 / 2, z + hgt / 2), mat, bevel=0.02)
    prims.box(f'{name}_w', (th, d2 + th, hgt), (cx - w2 / 2, cy, z + hgt / 2), mat, bevel=0.02)
    prims.box(f'{name}_e', (th, d2 + th, hgt), (cx + w2 / 2, cy, z + hgt / 2), mat, bevel=0.02)


def dougong(name, w, d, z, hgt=0.55, center=(0, 0), step=0.9, mat='beam_green'):
    """斗拱层：简化为出挑的檐下枋带 + 坐斗方块阵列。"""
    cx, cy = center
    beam_ring(f'{name}_ring', w, d, z, hgt * 0.55, 0.34, mat, center)
    nx = max(2, int(w / step))
    ny = max(2, int(d / step))
    for i in range(nx + 1):
        for sy in (-1, 1):
            x = cx - w / 2 + w * i / nx
            prims.box(f'{name}_d{i}{sy}', (0.26, 0.44, hgt * 0.75),
                      (x, cy + sy * d / 2, z + hgt * 0.45), 'vermilion_dk', bevel=0.02)
    for j in range(1, ny):
        for sx in (-1, 1):
            y = cy - d / 2 + d * j / ny
            prims.box(f'{name}_e{j}{sx}', (0.44, 0.26, hgt * 0.75),
                      (cx + sx * w / 2, y, z + hgt * 0.45), 'vermilion_dk', bevel=0.02)
    # 挑檐枋
    beam_ring(f'{name}_out', w + 0.9, d + 0.9, z + hgt * 0.62, hgt * 0.38, 0.24, 'vermilion', center)


def wall(name, w, d, z0, h, center=(0, 0), mat='vermilion', lattice=True, doors=3):
    """墙体 + 门窗：四面围合，檐面（南北）开门窗，两山（东西）做槛墙。"""
    cx, cy = center
    th = 0.26
    prims.box(f'{name}_s', (w, th, h), (cx, cy - d / 2, z0 + h / 2), mat, bevel=0.01)
    prims.box(f'{name}_n', (w, th, h), (cx, cy + d / 2, z0 + h / 2), mat, bevel=0.01)
    prims.box(f'{name}_w', (th, d, h), (cx - w / 2, cy, z0 + h / 2), mat, bevel=0.01)
    prims.box(f'{name}_e', (th, d, h), (cx + w / 2, cy, z0 + h / 2), mat, bevel=0.01)
    if lattice:
        n = max(1, doors)
        bw = w / n
        for i in range(n):
            x = cx - w / 2 + bw * (i + 0.5)
            for sy in (-1, 1):
                # 门窗板：浅色窗心 + 棂条
                prims.box(f'{name}_pw{i}{sy}', (bw * 0.80, 0.06, h * 0.66),
                          (x, cy + sy * (d / 2 + th / 2 + 0.01), z0 + h * 0.50), 'paper', bevel=0.0)
                prims.box(f'{name}_pl{i}{sy}', (bw * 0.84, 0.08, 0.14),
                          (x, cy + sy * (d / 2 + th / 2 + 0.03), z0 + h * 0.84), 'lattice', bevel=0.0)
                prims.box(f'{name}_pb{i}{sy}', (bw * 0.84, 0.10, h * 0.16),
                          (x, cy + sy * (d / 2 + th / 2 + 0.03), z0 + h * 0.08), 'lattice', bevel=0.0)
                for k in range(9):
                    xx = x - bw * 0.37 + bw * 0.74 * k / 8
                    prims.box(f'{name}_pv{i}{sy}{k}', (0.045, 0.10, h * 0.66),
                              (xx, cy + sy * (d / 2 + th / 2 + 0.03), z0 + h * 0.50), 'lattice', bevel=0.0)
                for k in range(4):
                    zz = z0 + h * (0.26 + 0.16 * k)
                    prims.box(f'{name}_ph{i}{sy}{k}', (bw * 0.80, 0.10, 0.045),
                              (x, cy + sy * (d / 2 + th / 2 + 0.03), zz), 'lattice', bevel=0.0)


def plaque(name, loc, w=1.9, hgt=0.75, face='S'):
    """匾额：蓝底金边，贴在檐下。"""
    th = 0.10
    if face in ('S', 'N'):
        prims.box(f'{name}_f', (w, th, hgt), loc, 'beam_blue', bevel=0.01)
        prims.box(f'{name}_g', (w * 0.92, th + 0.03, hgt * 0.80), loc, 'gold', bevel=0.01)
    else:
        prims.box(f'{name}_f', (th, w, hgt), loc, 'beam_blue', bevel=0.01)
        prims.box(f'{name}_g', (th + 0.03, w * 0.92, hgt * 0.80), loc, 'gold', bevel=0.01)


# ---------------------------------------------------------------- 栏杆
def balustrade(name, pts, h=1.05, post_every=1.5, mat='marble', closed=False):
    """白石栏杆：望柱 + 栏板 + 寻杖。pts 为折线顶点（z 为地面标高）。"""
    pts = [Vector(p) for p in pts]
    if closed:
        pts = pts + [pts[0]]
    for i in range(len(pts) - 1):
        p1, p2 = pts[i], pts[i + 1]
        seg = p2 - p1
        L = seg.length
        if L < 0.05:
            continue
        n = max(1, int(round(L / post_every)))
        for k in range(n + 1):
            p = p1 + seg * (k / n)
            if k == n and i < len(pts) - 2:
                continue
            prims.box(f'{name}_post{i}_{k}', (0.20, 0.20, h * 1.20), (p.x, p.y, p.z + h * 0.60), mat, bevel=0.02)
            prims.sphere(f'{name}_cap{i}_{k}', 0.115, (p.x, p.y, p.z + h * 1.24), mat, scale=(1, 1, 1.25), seg=12)
        mid = (p1 + p2) / 2
        ang = math.atan2(seg.y, seg.x)
        prims.box(f'{name}_rail{i}', (L, 0.14, 0.12), (mid.x, mid.y, mid.z + h * 0.92), mat,
                  bevel=0.02, rot=(0, 0, ang))
        prims.box(f'{name}_panel{i}', (L, 0.10, h * 0.60), (mid.x, mid.y, mid.z + h * 0.40), mat,
                  bevel=0.01, rot=(0, 0, ang))
        prims.box(f'{name}_base{i}', (L, 0.20, 0.14), (mid.x, mid.y, mid.z + 0.07), mat,
                  bevel=0.02, rot=(0, 0, ang))


def rail_rect(name, w, d, z, center=(0, 0), h=1.05, mat='marble', gap=None):
    """矩形一圈栏杆。gap = {'S': (x0, x1)} 之类开口。"""
    cx, cy = center
    corners = [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2),
               (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]
    g = gap or {}
    edges = [('S', corners[0], corners[1]), ('E', corners[1], corners[2]),
             ('N', corners[2], corners[3]), ('W', corners[3], corners[0])]
    for nm, a, b in edges:
        if nm in g:
            x0, x1 = g[nm]
            segs = []
            if nm in ('S', 'N'):
                segs = [(a[0], x0), (x1, b[0])]
            else:
                segs = [(a[1], x0), (x1, b[1])]
            for j, (s0, s1) in enumerate(segs):
                if abs(s1 - s0) < 0.3:
                    continue
                if nm in ('S', 'N'):
                    balustrade(f'{name}_{nm}{j}', [(s0, a[1], z), (s1, a[1], z)], h, mat=mat)
                else:
                    balustrade(f'{name}_{nm}{j}', [(a[0], s0, z), (a[0], s1, z)], h, mat=mat)
        else:
            balustrade(f'{name}_{nm}', [(a[0], a[1], z), (b[0], b[1], z)], h, mat=mat)


# ---------------------------------------------------------------- 建筑组合
def hall(name, w, d, center, z0, kind='xieshan', tile='yellow', trim='rim_green',
         base_h=1.0, col_h=4.2, eave=1.6, roof_h=None, double_eave=True,
         col_nx=4, col_ny=2, lift=0.30, plaque_name=None, steps='S', rails=True,
         upper_h=3.4, waist=1.35, tier_in=1.3):
    """殿/楼：台基 + 柱网 + 墙 + 额枋斗拱 + 重檐或单檐屋顶。
    double_eave=True 生成重檐（下檐腰檐 + 上檐）。"""
    cx, cy = center
    # 台基
    platform(f'{name}_base', w + 2 * eave + 2.4, d + 2 * eave + 2.4, base_h, (cx, cy, z0), 'marble',
             steps=5 if steps else 0, step_dir=steps or 'S')
    z1 = z0 + base_h
    # 一层
    columns(f'{name}_l1', w, d, col_nx, col_ny, z1, col_h, 0.26, center=(cx, cy))
    wall(f'{name}_w1', w - 0.5, d - 0.5, z1, col_h - 0.5, (cx, cy), doors=col_nx - 1)
    beam_ring(f'{name}_b1', w, d, z1 + col_h - 0.55, 0.55, 0.30, center=(cx, cy))
    dougong(f'{name}_dg1', w + 0.5, d + 0.5, z1 + col_h, 0.60, center=(cx, cy))
    z2 = z1 + col_h + 0.60
    if rails:
        rail_rect(f'{name}_rail', w + 2 * eave + 1.6, d + 2 * eave + 1.6, z1, (cx, cy),
                  gap={steps: (cx - 3.6, cx + 3.6)} if steps else None)
    if double_eave:
        # 腰檐
        a = w / 2 + eave
        b = d / 2 + eave
        roof(f'{name}_waist', a, b, a - tier_in, b - tier_in, waist, (cx, cy, z2), 8, 5, 1.25, lift * 0.8,
             tile, cap=False)
        beam_ring(f'{name}_eave_lip', 2 * a - 0.10, 2 * b - 0.10, z2 - 0.14, 0.22, 0.16, trim, (cx, cy))
        beam_ring(f'{name}_eave_drip', 2 * a + 0.04, 2 * b + 0.04, z2 - 0.30, 0.16, 0.10, 'vermilion_dk', (cx, cy))
        beam_ring(f'{name}_wb', w - 2 * tier_in + 0.6, d - 2 * tier_in + 0.6, z2 + waist - 0.15, 0.30, 0.30,
                  'vermilion', (cx, cy))
        z3 = z2 + waist
        wu, du = w - 2 * tier_in, d - 2 * tier_in
        # 二层
        columns(f'{name}_l2', wu, du, col_nx, max(1, col_ny - 1), z3, upper_h, 0.23, center=(cx, cy))
        wall(f'{name}_w2', wu - 0.4, du - 0.4, z3, upper_h - 0.45, (cx, cy), doors=col_nx - 1)
        beam_ring(f'{name}_b2', wu, du, z3 + upper_h - 0.50, 0.50, 0.28, center=(cx, cy))
        dougong(f'{name}_dg2', wu + 0.5, du + 0.5, z3 + upper_h, 0.60, center=(cx, cy))
        zr = z3 + upper_h + 0.60
        a2, b2 = wu / 2 + eave * 0.9, du / 2 + eave * 0.9
        h = roof_h or (b2 * 0.86)
    else:
        zr = z2
        a2, b2 = w / 2 + eave, d / 2 + eave
        h = roof_h or (b2 * 0.86)
    if kind == 'xieshan':
        xieshan(f'{name}_roof', a2, b2, h, (cx, cy, zr), tile, trim, lift=lift)
    elif kind == 'wudian':
        wudian(f'{name}_roof', a2, b2, h, (cx, cy, zr), tile, lift=lift)
    else:
        zanjian(f'{name}_roof', a2, b2, h, (cx, cy, zr), tile, lift=lift)
    if plaque_name:
        plaque(f'{name}_plq', (cx, cy - (d / 2 + (tier_in if double_eave else 0) + 0.55), zr - 0.45), 2.2, 0.85)
    return zr + h


def pavilion(name, size, center, z0, tile='yellow', base_h=2.2, col_h=3.8, double=True,
             lift=0.34, kind='square', trim='rim_blue', plaque_name=None):
    """亭：size 为底层柱网边长。double=True 为重檐。"""
    cx, cy = center
    w = size
    platform(f'{name}_base', w + 4.0, w + 4.0, base_h, (cx, cy, z0), 'marble')
    z1 = z0 + base_h
    columns(f'{name}_c', w, w, 2, 2, z1, col_h, 0.25, center=(cx, cy))
    beam_ring(f'{name}_b', w, w, z1 + col_h - 0.50, 0.50, 0.28, center=(cx, cy))
    dougong(f'{name}_dg', w + 0.5, w + 0.5, z1 + col_h, 0.55, center=(cx, cy))
    z2 = z1 + col_h + 0.55
    if double:
        a = w / 2 + 1.5
        roof(f'{name}_waist', a, a, a - 1.0, a - 1.0, 1.0, (cx, cy, z2), 6, 5, 1.2, lift * 0.8, tile, cap=False)
        z3 = z2 + 1.0
        w2 = w - 2.0
        columns(f'{name}_c2', w2, w2, 2, 2, z3, 1.9, 0.20, center=(cx, cy))
        beam_ring(f'{name}_b2', w2, w2, z3 + 1.9 - 0.40, 0.40, 0.24, 'vermilion', (cx, cy))
        dougong(f'{name}_dg2', w2 + 0.4, w2 + 0.4, z3 + 1.9, 0.45, center=(cx, cy))
        zr = z3 + 1.9 + 0.45
        a2 = w2 / 2 + 1.35
        zanjian(f'{name}_roof', a2, a2, a2 * 1.05, (cx, cy, zr), tile, lift=lift)
        top = zr + a2 * 1.05
    else:
        a = w / 2 + 1.5
        zanjian(f'{name}_roof', a, a, a * 1.05, (cx, cy, z2), tile, lift=lift)
        top = z2 + a * 1.05
    if plaque_name:
        plaque(f'{name}_plq', (cx, cy - w / 2 - 0.75, z2 + 0.05), 1.8, 0.70)
    return top


def gallery(name, pts, z, w=2.6, col_h=3.0, tile='grey', roof_h=1.15, post_every=3.2, mat='vermilion'):
    """游廊：沿折线，柱 + 额枋 + 卷棚（两坡）顶。"""
    pts = [Vector(p) for p in pts]
    for i in range(len(pts) - 1):
        p1, p2 = pts[i], pts[i + 1]
        seg = p2 - p1
        L = seg.length
        if L < 0.5:
            continue
        d = seg.normalized()
        nrm = Vector((-d.y, d.x, 0))
        n = max(1, int(round(L / post_every)))
        for k in range(n + 1):
            c = p1 + seg * (k / n)
            for s in (-1, 1):
                q = c + nrm * (s * w / 2)
                column(f'{name}_c{i}_{k}_{s}', q.x, q.y, z, col_h, 0.16, mat, base=False, seg=10)
        mid = (p1 + p2) / 2
        ang = math.atan2(seg.y, seg.x)
        prims.box(f'{name}_bm{i}', (L + 0.3, w + 0.5, 0.34), (mid.x, mid.y, z + col_h + 0.17), 'beam_blue',
                  bevel=0.02, rot=(0, 0, ang))
        # 卷棚顶：两坡 + 圆润脊
        for s in (-1, 1):
            bm = bmesh.new()
            steps = 6
            rows = []
            for j in range(steps + 1):
                t = j / steps
                off = (w / 2 + 0.55) * (1 - t)
                zz = roof_h * (t ** 1.2)
                row = []
                for e in (-0.55, 0.55):
                    p = mid + nrm * (s * off) + d * e
                    row.append(bm.verts.new((p.x, p.y, z + col_h + 0.34 + zz)))
                rows.append(row)
            for j in range(steps):
                bm.faces.new((rows[j][0], rows[j][1], rows[j + 1][1], rows[j + 1][0]))
            ob = finish(f'{name}_rf{i}_{s}', bm, f'tile_{tile}_y', sharp=60)
        ridge_line(f'{name}_rg{i}', (p1.x, p1.y, z + col_h + 0.34 + roof_h + 0.05),
                   (p2.x, p2.y, z + col_h + 0.34 + roof_h + 0.05), 0.30, 0.16)


def arch_bridge(name, p1, p2, z, width=3.6, rise=1.6, holes=3, mat='marble', rails=True):
    """石拱桥：沿 p1→p2 方向，桥面起拱，桥身开拱洞。"""
    p1, p2 = Vector((p1[0], p1[1], z)), Vector((p2[0], p2[1], z))
    seg = p2 - p1
    L = seg.length
    d = seg.normalized()
    ang = math.atan2(d.y, d.x)
    # 桥身：沿长度分 40 段，顶部按弧线抬升
    n = 40
    bm = bmesh.new()
    top_l, top_r, bot_l, bot_r = [], [], [], []
    for k in range(n + 1):
        t = k / n
        c = p1 + seg * t
        hump = rise * math.sin(math.pi * t) ** 0.85
        zt = z + 0.9 + hump
        for lst, s, zz in ((top_l, 1, zt), (top_r, -1, zt), (bot_l, 1, z - 1.2), (bot_r, -1, z - 1.2)):
            q = c + Vector((-d.y, d.x, 0)) * (s * width / 2)
            lst.append(bm.verts.new((q.x, q.y, zz)))
    for k in range(n):
        bm.faces.new((top_l[k], top_l[k + 1], top_r[k + 1], top_r[k]))
        bm.faces.new((bot_l[k], bot_r[k], bot_r[k + 1], bot_l[k + 1]))
        bm.faces.new((top_l[k], bot_l[k], bot_l[k + 1], top_l[k + 1]))
        bm.faces.new((top_r[k], top_r[k + 1], bot_r[k + 1], bot_r[k]))
    bm.faces.new((top_l[0], top_r[0], bot_r[0], bot_l[0]))
    bm.faces.new((top_l[n], bot_l[n], bot_r[n], top_r[n]))
    ob = finish(name, bm, mat, sharp=40)
    # 桥墩（拱洞之间的实体）
    for j in range(holes + 1):
        t = (j + 0.0) / holes if j > 0 else 0.0
        t = min(max(t, 0.0), 1.0)
        if j == 0:
            t = 0.0
        if j == holes:
            t = 1.0
        c = p1 + seg * t
        prims.box(f'{name}_pier{j}', (L / holes * 0.28, width + 0.2, 1.6),
                  (c.x, c.y, z - 0.35), mat, bevel=0.03, rot=(0, 0, ang))
    if rails:
        for s in (-1, 1):
            pts = []
            for k in range(n + 1):
                t = k / n
                c = p1 + seg * t
                q = c + Vector((-d.y, d.x, 0)) * (s * (width / 2 - 0.15))
                pts.append((q.x, q.y, z + 0.9 + rise * math.sin(math.pi * t) ** 0.85))
            balustrade(f'{name}_rail{s}', pts, 0.95, post_every=1.8, mat=mat)
    return z + 0.9 + rise


def paifang(name, loc, w=7.0, hgt=7.5, mat='marble', tile='yellow'):
    """单间三楼牌坊：两柱一间，中楼最高、两侧边楼较低。"""
    cx, cy, z = loc
    for s in (-1, 1):
        x = cx + s * w / 2
        prims.box(f'{name}_col{s}', (0.52, 0.52, hgt * 0.80), (x, cy, z + hgt * 0.40), mat, bevel=0.04)
        prims.box(f'{name}_drum{s}', (0.95, 1.30, 0.75), (x, cy, z + 0.375), mat, bevel=0.06)
        # 边楼
        ox = cx + s * (w / 2 + w * 0.20)
        prims.box(f'{name}_sb{s}', (w * 0.52, 0.40, 0.36), (ox, cy, z + hgt * 0.58), mat, bevel=0.03)
        prims.box(f'{name}_sl{s}', (w * 0.48, 0.32, 0.30), (ox, cy, z + hgt * 0.64), 'beam_blue', bevel=0.02)
        xieshan(f'{name}_rf{s}', w * 0.30, 0.95, 0.85, (ox, cy, z + hgt * 0.64 + 0.28),
                tile, 'rim_blue', lift=0.18, m=5, n=7)
    prims.box(f'{name}_bm', (w * 1.06, 0.46, 0.56), (cx, cy, z + hgt * 0.60), mat, bevel=0.03)
    prims.box(f'{name}_bl', (w * 1.06, 0.40, 0.40), (cx, cy, z + hgt * 0.44), mat, bevel=0.03)
    plaque(f'{name}_plq', (cx, cy - 0.27, z + hgt * 0.52), w * 0.40, 0.62)
    prims.box(f'{name}_tl', (w * 0.80, 0.34, 0.32), (cx, cy, z + hgt * 0.72), 'beam_blue', bevel=0.02)
    xieshan(f'{name}_rf0', w * 0.56, 1.05, 1.05, (cx, cy, z + hgt * 0.72 + 0.30), tile, 'rim_blue',
            lift=0.22, m=5, n=8)


def stone_pagoda(name, loc, h=3.2, mat='stone'):
    """三潭印月葫芦形石塔。"""
    x, y, z = loc
    prof = [(0.0001, 0.0), (0.42, 0.0), (0.46, 0.10), (0.30, 0.26), (0.22, 0.50),
            (0.52, 0.72), (0.58, 1.00), (0.44, 1.28), (0.18, 1.48), (0.36, 1.66),
            (0.40, 1.90), (0.26, 2.12), (0.12, 2.30), (0.20, 2.44), (0.10, 2.62),
            (0.0001, 2.95)]
    s = h / 2.95
    prof = [(r * s, zz * s) for r, zz in prof]
    prims.lathe(name, prof, (x, y, z), mat, seg=20, axis='Z', closed=False)
    prims.sphere(f'{name}_ball', 0.16 * s, (x, y, z + 3.02 * s), mat, seg=12)


def tree(name, loc, h=9.0, r=2.4, kind='pine'):
    x, y, z = loc
    prims.cyl(f'{name}_tr', r * 0.09, h * 0.45, (x, y, z + h * 0.225), 'Z', 'trunk', seg=8)
    if kind == 'pine':
        for i in range(4):
            t = i / 3
            rr = r * (1.0 - 0.62 * t)
            zz = z + h * (0.36 + 0.17 * i)
            prims.lathe(f'{name}_lv{i}', [(0.0001, h * 0.20), (rr, 0.0)], (x, y, zz), 'pine',
                        seg=12, axis='Z', closed=False)
    else:
        prims.sphere(f'{name}_cr', r, (x, y, z + h * 0.68), 'pine', scale=(1, 1, 0.95), seg=14)


def hill(name, loc, a, b, h, mat='grass', seed=0, n=14):
    """土山：椭圆高斯山丘，带一点起伏。"""
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            u = -1 + 2 * i / n
            v = -1 + 2 * j / n
            g = math.exp(-(u * u + v * v) * 2.1)
            wob = 0.10 * math.sin(u * 5.1 + seed) * math.cos(v * 4.3 + seed * 1.7)
            z = h * max(0.0, g * (1 + wob))
            row.append(bm.verts.new((loc[0] + u * a, loc[1] + v * b, loc[2] + z)))
        rows.append(row)
    for i in range(n):
        for j in range(n):
            bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    return finish(name, bm, mat, sharp=180)
