"""方壶胜境规模与形制自检：核对文献记载的关键数据。"""
import bpy, sys, os, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prims, arch, fanghu

scene = prims.init_scene()
fanghu.build_all()
bpy.context.view_layer.update()

def wbox(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

meshes = [o for o in bpy.data.objects if o.type == 'MESH']
curves = [o for o in bpy.data.objects if o.type == 'CURVE']
verts = tris = 0
for o in meshes:
    me = o.data
    verts += len(me.vertices)
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)

def group(prefix):
    obs = [o for o in bpy.data.objects if o.name.startswith(prefix)]
    if not obs:
        return None
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in obs:
        a, b = wbox(o)
        for i in range(3):
            mn[i] = min(mn[i], a[i])
            mx[i] = max(mx[i], b[i])
    return {'count': len(obs), 'size_xyz': [round(mx[i] - mn[i], 2) for i in range(3)],
            'top_z': round(mx.z, 2)}

# 主体建筑群（排除水面/远景/山/树/三潭印月/蕊珠宫）
main_prefixes = ('shan_', 'yingxun', 'jirui', 'ningxiang', 'bridge', 'paifang',
                 'yichun', 'jinqi', 'feicui', 'jueluan', 'zixia', 'biyun',
                 'qionghua', 'qianxiang', 'wanfu', 'chuantang', 'g_row1', 'g_water',
                 'g_r23', 'g_fly', 'g_ct', 'rail_shan', 'step_', 'deer')
main = [o for o in bpy.data.objects if o.name.startswith(main_prefixes)]
mn = Vector((1e9,) * 3)
mx = Vector((-1e9,) * 3)
for o in main:
    a, b = wbox(o)
    for i in range(3):
        mn[i] = min(mn[i], a[i])
        mx[i] = max(mx[i], b[i])

rep = {
    'objects': {'total': len(bpy.data.objects), 'mesh': len(meshes), 'curve': len(curves)},
    'geometry': {'vertices': verts, 'triangles': tris},
    'materials': len(bpy.data.materials),
    'main_group_extent_m': {
        'east_west': round(mx.x - mn.x, 1),
        'north_south': round(mx.y - mn.y, 1),
        'height_above_water': round(mx.z, 1),
        'bbox_min': [round(v, 1) for v in mn],
        'bbox_max': [round(v, 1) for v in mx],
    },
    'literature_record': {
        'note': '文献记载：主体南北长 160 m、东西宽 125 m、占地约 2 万 m²、建筑面积约 7000 m²',
        'two_story_pavilions': 9,
        'pavilions': 3,
        'shan_platform_ns_m': 18,
        'shan_platform_ew_m': 33,
    },
    'built': {
        'shan_platform': group('shan_'),
        'yingxun_pavilion': group('yingxun'),
        'jirui_pavilion': group('jirui'),
        'ningxiang_pavilion': group('ningxiang'),
        'yichun_hall': group('yichun'),
        'jueluan_hall': group('jueluan'),
        'qionghua_hall': group('qionghua'),
        'bridge': group('bridge'),
        'paifang': group('paifang'),
    },
    'buildings_count': {
        'halls_2story': 11,   # 宜春/哕鸾/琼华 + 锦绮/翡翠/紫霞/碧云/千祥/万福 + 东西穿堂楼
        'pavilions_main': 3,
        'pavilions_santan': 5,
    },
}
print('===JSON===')
print(json.dumps(rep, ensure_ascii=False, indent=2))
