import bpy, math, os
from mathutils import Vector
sc = bpy.context.scene
OUT = r'C:\Users\klem3\Documents\Orbita'
os.makedirs(os.path.join(OUT, 'icons'), exist_ok=True)
for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT')]: bpy.data.objects.remove(o, do_unlink=True)
cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
for n, e, rot, col in [('sun', 3.5, (0.8, 0.2, -0.6), (1, .96, .9)), ('fill', 1.2, (1.0, -0.3, 2.4), (.6, .85, 1)), ('back', 1.5, (-0.9, 0, 0.6), (.5, .9, 1))]:
    ld = bpy.data.lights.new(n, 'SUN'); ld.energy = e; ld.color = col; lo = bpy.data.objects.new(n, ld); lo.rotation_euler = rot; sc.collection.objects.link(lo)
w = sc.world or bpy.data.worlds.new('w'); sc.world = w
try:
    w.use_nodes = True; bg = w.node_tree.nodes.get('Background')
    if bg: bg.inputs[0].default_value = (0.02, 0.04, 0.05, 1)
except Exception: pass
try: sc.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: sc.render.engine = 'BLENDER_EEVEE'
try: sc.view_settings.view_transform = 'AgX'
except Exception: pass
roots = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent is None]
names = [o.name for o in roots]
def fam(o): return [o] + list(o.children_recursive)
done = []
for r in roots:
    for o in roots:
        for x in fam(o): x.hide_render = (o is not r)
    pts = [x.matrix_world @ Vector(c) for x in fam(r) for c in x.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (mn+mx)/2; size = (mx-mn).length
    d = Vector((1, -1, .95)).normalized()
    cam.location = ctr + d*10; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cd.ortho_scale = size*1.05
    sc.render.resolution_x = 256; sc.render.resolution_y = 256; sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = os.path.join(OUT, 'icons', r.name + '.png')
    bpy.ops.render.render(write_still=True); done.append(r.name)
# grande image du satellite
r = bpy.data.objects['satellite']
for o in roots:
    for x in fam(o): x.hide_render = (o is not r)
d = Vector((1, -1.4, .8)).normalized(); cam.location = r.location + d*10; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cd.ortho_scale = 1.3
sc.render.resolution_x = 1200; sc.render.resolution_y = 800; sc.render.film_transparent = False
sc.render.filepath = os.path.join(OUT, 'satellite_solaire.png'); bpy.ops.render.render(write_still=True)
for o in roots:
    for x in fam(o): x.hide_render = False
saved = {}
for o in roots: saved[o.name] = tuple(o.location); o.location = (0, 0, 0)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type == 'MESH': o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'orbita_models.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False)
for o in roots: o.location = saved[o.name]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'orbita_models.blend'))
result = {'icons': done}
