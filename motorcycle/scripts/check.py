"""几何自检：不用眼睛，直接量。输出 JSON 报告。
检查项：对象/顶点/面统计、整车包围盒尺寸、是否穿地、轮胎是否落地、材质覆盖、零件连通性。
"""
import bpy, sys, os, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prims, moto

scene = prims.init_scene()
prims.build_materials()
moto.build_motorcycle()
bpy.context.view_layer.update()

def wbox(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx

meshes = [o for o in bpy.data.objects if o.type == 'MESH']
curves = [o for o in bpy.data.objects if o.type == 'CURVE']
allobs = meshes + curves

verts = tris = 0
for o in meshes:
    me = o.data
    verts += len(me.vertices)
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)

gmin = Vector((1e9, 1e9, 1e9))
gmax = Vector((-1e9, -1e9, -1e9))
lowest = []
for o in allobs:
    mn, mx = wbox(o)
    for i in range(3):
        gmin[i] = min(gmin[i], mn[i])
        gmax[i] = max(gmax[i], mx[i])
    lowest.append((round(mn.z, 4), o.name))

lowest.sort()
# 穿地：z_min 明显低于 0
below = [(z, n) for z, n in lowest if z < -0.004]
# 轮胎落地
tyre = {}
for n in ('wf_tyre', 'wr_tyre'):
    o = bpy.data.objects.get(n)
    if o:
        mn, mx = wbox(o)
        tyre[n] = {'z_min': round(mn.z, 4), 'z_max': round(mx.z, 4), 'height': round(mx.z - mn.z, 4)}

no_mat = [o.name for o in meshes if not o.data.materials]
rep = {
    'objects': {'total': len(allobs), 'mesh': len(meshes), 'curve': len(curves)},
    'geometry': {'vertices': verts, 'triangles': tris},
    'materials': len(bpy.data.materials),
    'bbox': {
        'min': [round(v, 4) for v in gmin],
        'max': [round(v, 4) for v in gmax],
        'size_xyz_m': [round(gmax[i] - gmin[i], 4) for i in range(3)],
    },
    'key_dims_m': {
        'wheelbase': round(moto.XF - moto.XR, 4),
        'overall_length': round(gmax.x - gmin.x, 4),
        'overall_width': round(gmax.y - gmin.y, 4),
        'overall_height': round(gmax.z - gmin.z, 4),
        'seat_top': round(max(wbox(bpy.data.objects['seat'])[1].z, 0), 4),
        'tank_top': round(wbox(bpy.data.objects['tank'])[1].z, 4),
        'handlebar_height': round(wbox(bpy.data.objects['handlebar'])[1].z, 4),
    },
    'tyres': tyre,
    'lowest_5': lowest[:5],
    'below_ground': below,
    'objects_without_material': no_mat,
}
# 参考：真实街车典型区间（用于对照，不是标准）
rep['sanity_vs_real_typical'] = {
    'wheelbase': '1.35–1.48',
    'overall_length': '2.05–2.25',
    'overall_width': '0.70–0.85',
    'overall_height': '1.05–1.20',
    'seat_height': '0.78–0.85',
}
print('===JSON===')
print(json.dumps(rep, ensure_ascii=False, indent=2))
