import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prims, fanghu
prims.init_scene(); fanghu.build_all()
# 导出时剔除远景大地（9000m 平面会让包围盒失真）
for n in ('far_ground',):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
out = os.path.join(HERE, 'out', 'fanghu.glb')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True, export_yup=True)
print('[glb]', out, round(os.path.getsize(out)/1048576, 1), 'MB')
