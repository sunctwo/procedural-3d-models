"""主入口：建模 + 场景 + 多机位渲染。
用法: blender -b --python render.py -- --views front,side,rear,top --res 1600 900 --samples 128 --out DIR
"""
import bpy, sys, os, argparse, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import prims, moto, stage

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--views', default='front')
ap.add_argument('--res', nargs=2, type=int, default=[1600, 900])
ap.add_argument('--samples', type=int, default=128)
ap.add_argument('--out', default=os.path.join(HERE, 'out'))
ap.add_argument('--blend', default='')
ap.add_argument('--prefix', default='moto')
ap.add_argument('--glb', default='')
args = ap.parse_args(argv)
os.makedirs(args.out, exist_ok=True)

t0 = time.time()
scene = prims.init_scene()
prims.build_materials()
n = moto.build_motorcycle()
stage.setup_stage(scene)
stage.setup_render(scene, tuple(args.res), args.samples)
print(f'[build] objects={n}  elapsed={time.time()-t0:.1f}s')

# 机位：中心点约 (0, 0, 0.60)，整车长约 2.2m
VIEWS = {
    'front': ((3.35, -2.95, 1.40), (0.00, 0.0, 0.58), 55),
    'side': ((0.00, -4.60, 0.82), (0.00, 0.0, 0.60), 62),
    'rear': ((-3.40, -2.75, 1.45), (-0.05, 0.0, 0.58), 55),
    'top': ((0.00, -0.01, 5.60), (0.00, 0.0, 0.50), 70),
    'front2': ((3.20, 1.60, 1.05), (0.05, 0.0, 0.62), 58),
    'low': ((2.30, -1.90, 0.42), (0.10, 0.0, 0.58), 45),
    'detail': ((0.95, -1.55, 0.95), (0.12, 0.0, 0.55), 60),
    'detail_r': ((-1.20, -1.50, 0.95), (-0.45, 0.0, 0.58), 60),
}
# 正交工程图机位
ORTHO = {
    'o_side': ((0.0, -6.0, 0.62), (0.0, 0.0, 0.62), 2.45, None),
    'o_front': ((6.0, 0.0, 0.62), (0.0, 0.0, 0.62), 1.60, None),
    'o_top': ((0.0, 0.0, 6.0), None, 2.45, (0, 0, 0)),
    'o_rear': ((-6.0, 0.0, 0.62), (0.0, 0.0, 0.62), 1.60, None),
}

cams = {}
for v in args.views.split(','):
    v = v.strip()
    if not v:
        continue
    if v in ORTHO:
        loc, tgt, scale, rot = ORTHO[v]
        cams[v] = stage.add_camera(scene, f'cam_{v}', loc, tgt, ortho=scale, rot=rot)
    else:
        loc, tgt, lens = VIEWS[v]
        cams[v] = stage.add_camera(scene, f'cam_{v}', loc, tgt, lens)

if args.blend:
    bpy.ops.wm.save_as_mainfile(filepath=args.blend)
    print(f'[save] {args.blend}')
if args.glb:
    try:
        bpy.ops.export_scene.gltf(filepath=args.glb, export_format='GLB',
                                  export_apply=True, export_yup=True)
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
