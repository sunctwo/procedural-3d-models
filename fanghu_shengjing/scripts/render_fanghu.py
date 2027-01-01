"""方壶胜境渲染入口。
用法: blender -b --python render_fanghu.py -- --views aerial,front --res 1600 900 --samples 96 --out DIR
"""
import bpy, sys, os, argparse, time, math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import prims, arch, fanghu, stage

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--views', default='aerial')
ap.add_argument('--res', nargs=2, type=int, default=[1600, 900])
ap.add_argument('--samples', type=int, default=96)
ap.add_argument('--out', default=os.path.join(HERE, 'out'))
ap.add_argument('--blend', default='')
ap.add_argument('--glb', default='')
ap.add_argument('--prefix', default='fanghu')
args = ap.parse_args(argv)
os.makedirs(args.out, exist_ok=True)

t0 = time.time()
scene = prims.init_scene()
n = fanghu.build_all()
print(f'[build] objects={n}  elapsed={time.time()-t0:.1f}s')

# ---- 天空：Nishita 物理天空，低角度晨光 ----
w = bpy.data.worlds.new('sky')
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes['Background']
sky = nt.nodes.new('ShaderNodeTexSky')
try:
    sky.sky_type = 'NISHITA'
    sky.sun_elevation = math.radians(22)
    sky.sun_rotation = math.radians(118)
    sky.sun_size = math.radians(1.6)
    sky.air_density = 1.4
    sky.dust_density = 2.2
    sky.ozone_density = 1.2
    sky.sun_intensity = 0.26
except Exception as e:
    print('[sky_fallback]', e)
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 0.50
scene.world = w

stage.setup_render(scene, tuple(args.res), args.samples)
try:
    scene.view_settings.exposure = -0.35
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

VIEWS = {
    # 东南高空鸟瞰：全景区
    'aerial': ((92, -96, 58), (0, 16, 4), 38),
    # 正面（自南向北）：三亭 + 桥 + 三排楼阁
    'front': ((0, -92, 14), (0, 10, 8), 42),
    # 西南低角度：迎薰亭与倒影
    'pavilion': ((-34, -62, 6.5), (0, -28, 6), 40),
    # 宜春殿近景
    'yichun': ((31, -23, 10.5), (0, 7, 8), 40),
    # 中轴纵深（自迎薰亭北望）
    'axis': ((0, -6.5, 7.5), (0, 32, 10.0), 32),
    # 后院三排楼阁
    'rear': ((-30, 82, 22), (0, 36, 8), 42),
    # 三潭印月
    'santan': ((-92, -58, 12), (-58, -24, 2), 45),
    # 蕊珠宫
    'ruizhu': ((90, -8, 14), (56, 26, 6), 45),
    # 顶视总图
    'plan': ((0, 5, 260), (0, 5.01, 0), 80),
    # 侧面（自东向西）
    'east': ((120, 20, 16), (0, 22, 8), 45),
}

cams = {}
for v in args.views.split(','):
    v = v.strip()
    if not v:
        continue
    loc, tgt, lens = VIEWS[v]
    if v == 'plan':
        cams[v] = stage.add_camera(scene, f'cam_{v}', loc, tgt, lens, ortho=330.0, rot=(0, 0, 0))
    else:
        cams[v] = stage.add_camera(scene, f'cam_{v}', loc, tgt, lens)

if args.blend:
    bpy.ops.wm.save_as_mainfile(filepath=args.blend)
    print(f'[save] {args.blend}')
if args.glb:
    try:
        bpy.ops.export_scene.gltf(filepath=args.glb, export_format='GLB', export_apply=True, export_yup=True)
        print(f'[save] {args.glb}')
    except Exception as e:
        print(f'[glb_failed] {e}')

for v, cam in cams.items():
    scene.camera = cam
    scene.render.filepath = os.path.join(args.out, f'{args.prefix}_{v}.png')
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'[render] {v} -> {scene.render.filepath}  {time.time()-t1:.1f}s')

print(f'[done] total={time.time()-t0:.1f}s')
