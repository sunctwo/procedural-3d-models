"""场景搭建：地面、灯光、相机、渲染设置。"""
import bpy, math
from mathutils import Vector
import prims


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('-Z', 'Y')


def add_area(name, loc, target, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size = size[0]
    ld.size_y = size[1]
    ld.energy = energy
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    prims.COL.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    return ob


def setup_stage(scene, floor_z=0.0):
    # 地面
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, floor_z))
    fl = bpy.context.active_object
    fl.name = 'floor'
    fl.data.materials.append(prims.M['floor'])
    # 世界环境光
    w = bpy.data.worlds.new('world')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.30, 0.33, 0.38, 1)
    bg.inputs[1].default_value = 0.30
    scene.world = w
    # 灯
    add_area('key', (2.4, -3.0, 3.4), (0, 0, 0.6), (3.0, 3.0), 520, (1.0, 0.96, 0.90))
    add_area('fill', (-3.2, -2.2, 1.8), (0, 0, 0.6), (4.0, 3.0), 130, (0.86, 0.92, 1.0))
    add_area('rim', (-2.6, 3.0, 3.0), (0, 0, 0.7), (3.0, 2.0), 420, (1.0, 0.94, 0.86))
    add_area('top', (0.0, 0.0, 4.2), (0, 0, 0.5), (5.0, 5.0), 170)


def add_camera(scene, name, loc, target, lens=50, ortho=None, rot=None):
    cd = bpy.data.cameras.new(name)
    cd.sensor_width = 36
    if ortho is not None:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    ob = bpy.data.objects.new(name, cd)
    prims.COL.objects.link(ob)
    ob.location = loc
    if rot is not None:
        ob.rotation_euler = rot
    else:
        look_at(ob, target)
    return ob


def setup_render(scene, res=(1600, 900), samples=128):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 4
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.threads_mode = 'AUTO'
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
        scene.view_settings.exposure = -0.15
    except Exception:
        pass
    scene.render.film_transparent = False
