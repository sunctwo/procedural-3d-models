"""程序化摩托车建模：bpy 基础体库（圆柱 / 管 / 旋转体 / 曲线 / 超椭球体）。"""
import bpy, bmesh, math
from mathutils import Vector

M = {}   # 材质表
COL = None  # 目标集合


def init_scene():
    global COL
    bpy.ops.wm.read_factory_settings(use_empty=True)
    COL = bpy.context.scene.collection
    return bpy.context.scene


# ---------------------------------------------------------------- 材质
def mat(name, color, metallic=0.0, rough=0.5, emission=None, emis=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1.0)
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough
    if emission is not None:
        b.inputs['Emission Color'].default_value = (*emission, 1.0)
        b.inputs['Emission Strength'].default_value = emis
    if coat > 0:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.04
    M[name] = m
    return m


def build_materials():
    mat('paint', (0.50, 0.015, 0.02), metallic=0.55, rough=0.22, coat=1.0)
    mat('stripe', (0.92, 0.88, 0.80), metallic=0.2, rough=0.25, coat=1.0)
    mat('chrome', (0.86, 0.87, 0.90), metallic=1.0, rough=0.11)
    mat('steel', (0.035, 0.035, 0.04), metallic=0.85, rough=0.38)
    mat('alu', (0.70, 0.70, 0.73), metallic=1.0, rough=0.30)
    mat('alu_dark', (0.30, 0.30, 0.32), metallic=1.0, rough=0.42)
    mat('rubber', (0.018, 0.018, 0.02), rough=0.82)
    mat('leather', (0.22, 0.085, 0.03), rough=0.52)
    mat('black', (0.03, 0.03, 0.03), rough=0.45)
    mat('glass', (1.0, 0.95, 0.82), rough=0.1, emission=(1.0, 0.92, 0.72), emis=4.0)
    mat('tail', (0.9, 0.05, 0.03), rough=0.2, emission=(1.0, 0.05, 0.02), emis=3.0)
    mat('amber', (0.9, 0.45, 0.05), rough=0.2, emission=(1.0, 0.5, 0.05), emis=2.0)
    mat('floor', (0.11, 0.115, 0.125), rough=0.32)


# ---------------------------------------------------------------- 收尾
def finish(name, bm, m=None, smooth=True, sharp=35):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    if m is not None:
        me.materials.append(M[m] if isinstance(m, str) else m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=math.radians(sharp))
        except Exception:
            pass
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    return ob


def orient(ob, direction):
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = Vector(direction).to_track_quat('Z', 'Y')
    return ob


# ---------------------------------------------------------------- 基本体
def cyl(name, r, depth, loc, axis='Z', m=None, seg=40, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r, radius2=(r if r2 is None else r2), depth=depth)
    ob = finish(name, bm, m)
    ob.location = loc
    if axis == 'Y':
        ob.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == 'X':
        ob.rotation_euler = (0, math.pi / 2, 0)
    return ob


def tube(name, p1, p2, r, m=None, seg=20, r2=None):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg,
                          radius1=r, radius2=(r if r2 is None else r2), depth=d.length)
    ob = finish(name, bm, m)
    ob.location = (p1 + p2) / 2
    orient(ob, d)
    return ob


def disc_at(name, p0, d, t, r, m=None, thick=0.005, seg=40):
    """沿方向 d、从 p0 起偏移 t 处放一个薄圆盘（用于散热片）。"""
    d = Vector(d).normalized()
    c = Vector(p0) + d * t
    return tube(name, c - d * thick / 2, c + d * thick / 2, r, m, seg=seg)


def box(name, size, loc, m=None, bevel=0.0, rot=None, direction=None, bseg=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel,
                        segments=bseg, affect='EDGES', profile=0.5)
    ob = finish(name, bm, m, sharp=42)
    ob.location = loc
    if direction is not None:
        orient(ob, direction)
    elif rot is not None:
        ob.rotation_euler = rot
    return ob


def sphere(name, r, loc, m=None, scale=(1, 1, 1), seg=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    ob = finish(name, bm, m, sharp=180)
    ob.location = loc
    ob.scale = scale
    return ob


def lathe(name, profile, loc, m=None, seg=64, axis='Y', arc=2 * math.pi, a0=0.0,
          closed=True, sharp=40):
    """把 (半径, 轴向) 剖面绕轴旋转成体。axis='Y' 时角度 0 指向 +X、90° 指向 +Z。"""
    bm = bmesh.new()
    full = abs(arc - 2 * math.pi) < 1e-6
    n = seg if full else seg + 1
    rings = []
    for (pr, pz) in profile:
        ring = []
        for i in range(n):
            a = a0 + arc * i / seg
            ring.append(bm.verts.new((pr * math.cos(a), pr * math.sin(a), pz)))
        rings.append(ring)
    k = len(rings)
    kk = k if closed else k - 1
    for j in range(kk):
        r1, r2 = rings[j], rings[(j + 1) % k]
        for i in range(n if full else n - 1):
            bm.faces.new((r1[i], r1[(i + 1) % n], r2[(i + 1) % n], r2[i]))
    if not full and closed:
        bm.faces.new([rings[j][0] for j in range(k)])
        bm.faces.new([rings[j][n - 1] for j in range(k)][::-1])
    ob = finish(name, bm, m, sharp=sharp)
    ob.location = loc
    if axis == 'Y':
        ob.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == 'X':
        ob.rotation_euler = (0, math.pi / 2, 0)
    return ob


def pipe(name, pts, r, m=None, res=12, bres=8):
    """沿贝塞尔曲线生成圆管（排气管、车把、走线）。"""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = bres
    cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = sp.bezier_points[i]
        bp.co = Vector(p)
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    if m is not None:
        cu.materials.append(M[m] if isinstance(m, str) else m)
    ob = bpy.data.objects.new(name, cu)
    COL.objects.link(ob)
    return ob


def blob(name, fn, loc, m=None, cuts=8, n=2.4, sharp=180):
    """立方体细分后映射到超椭球，再交给 fn(u,v,w) 变形（油箱、座垫）。"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        x, y, z = v.co
        x2, y2, z2 = x * x, y * y, z * z
        sx = x * math.sqrt(max(0.0, 1 - y2 / 2 - z2 / 2 + y2 * z2 / 3))
        sy = y * math.sqrt(max(0.0, 1 - z2 / 2 - x2 / 2 + z2 * x2 / 3))
        sz = z * math.sqrt(max(0.0, 1 - x2 / 2 - y2 / 2 + x2 * y2 / 3))
        d = (abs(sx) ** n + abs(sy) ** n + abs(sz) ** n) ** (1.0 / n)
        if d > 1e-9:
            sx, sy, sz = sx / d, sy / d, sz / d
        v.co = Vector(fn(sx, sy, sz))
    ob = finish(name, bm, m, sharp=sharp)
    ob.location = loc
    return ob


def spring(name, p1, p2, r_coil, r_wire, turns, m=None, seg_per_turn=20):
    """螺旋弹簧：沿 p1→p2 的螺旋线。"""
    p1, p2 = Vector(p1), Vector(p2)
    axis = p2 - p1
    L = axis.length
    d = axis.normalized()
    ref = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    w = d.cross(u).normalized()
    pts = []
    n = int(turns * seg_per_turn)
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * turns * t
        pts.append(p1 + d * (L * t) + (u * math.cos(a) + w * math.sin(a)) * r_coil)
    return pipe(name, pts, r_wire, m, res=3, bres=4)
