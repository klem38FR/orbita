import bpy, bmesh, math, os
from mathutils import Vector
PI = math.pi
if bpy.context.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c]

MATS = {}
def M(name, h, em=0, metal=.15, rough=.55, alpha=1.0):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None:
        nt.nodes.clear(); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(b.outputs[0], out.inputs[0])
    c = lin(h)
    b.inputs['Base Color'].default_value = (c[0], c[1], c[2], 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if em:
        b.inputs['Emission Color'].default_value = (c[0], c[1], c[2], 1)
        b.inputs['Emission Strength'].default_value = em
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception:
            try: m.blend_method = 'BLEND'
            except Exception: pass
    MATS[name] = m

M('steel', '#66707a', metal=.6, rough=.35); M('dark', '#30373d', metal=.3, rough=.6); M('light', '#dfe5e8', metal=.2, rough=.35)
M('orange', '#e07a2e', rough=.45); M('ferrite', '#ec8a45', rough=.85); M('crystal', '#45d7ea', em=1.6, rough=.1)
M('deut', '#97e872', em=2.2, rough=.2); M('yellow', '#ffc23a', rough=.4); M('panel', '#1d4a9c', metal=.8, rough=.2)
M('red', '#ff4d4d', em=2.5); M('glass', '#8fe9f7', em=.5, rough=.05, alpha=.42); M('core', '#ffd34d', em=5)
M('blue', '#5aa8ff', em=3.5); M('cyan', '#45d7ea', em=2.5); M('hull', '#eef2f4', metal=.3, rough=.3)
M('purple', '#c98cff', em=3); M('engine', '#7fdcff', em=5); M('green', '#7fd96a', em=.6); M('tank', '#2d3b34', metal=.5, rough=.35)
M('rust', '#7a4026', rough=.8); M('stripe', '#ff6a3d', rough=.4)

def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

def fin(o, mat, bev=0):
    o.data.materials.clear(); o.data.materials.append(MATS[mat])
    if bev:
        act(o); md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 1; md.limit_method = 'ANGLE'
        bpy.ops.object.modifier_apply(modifier=md.name)
    return o

def box(mat, sx, sy, sz, x=0, y=0, z=0, rx=0, ry=0, rz=0, bev=.012, c=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z if c else z+sz/2), rotation=(rx, ry, rz))
    o = bpy.context.active_object; o.scale = (sx, sy, sz); act(o)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return fin(o, mat, bev)

def cyl(mat, r, h, x=0, y=0, z=0, n=16, rx=0, ry=0, rz=0, r2=None, c=False):
    loc = (x, y, z if c else z+h/2)
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=h, location=loc, rotation=(rx, ry, rz))
    else: bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r2, depth=h, location=loc, rotation=(rx, ry, rz))
    return fin(bpy.context.active_object, mat)

def sph(mat, r, x=0, y=0, z=0, seg=16, ring=8, sx=1, sy=1, sz=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=r, location=(x, y, z))
    o = bpy.context.active_object; o.scale = (sx, sy, sz); act(o)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return fin(o, mat)

def ico(mat, r, x=0, y=0, z=0, sx=1, sy=1, sz=1, sub=1, rz=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(x, y, z), rotation=(0, 0, rz))
    o = bpy.context.active_object; o.scale = (sx, sy, sz); act(o)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return fin(o, mat)

def hemi(mat, r, x=0, y=0, z=0, seg=24, ring=12, sz=1):
    o = sph(mat, r, x, y, z, seg, ring, 1, 1, sz)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
    bm.to_mesh(o.data); bm.free(); return o

def tor(mat, R, r, x=0, y=0, z=0, rx=0, ry=0, rz=0, n=28, m=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=n, minor_segments=m, location=(x, y, z), rotation=(rx, ry, rz))
    return fin(bpy.context.active_object, mat)

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; o.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

def pivot(o, p):
    bpy.context.scene.cursor.location = p; act(o)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); bpy.context.scene.cursor.location = (0, 0, 0)

def place(o, x=0, y=0, z=0, rx=0, ry=0, rz=0):
    o.rotation_euler = (rx, ry, rz); o.location = (x, y, z); return o

ROOTS = []
def model(name, static, parts=()):
    root = join(static, name)
    for objs, suf, pv in parts:
        ch = join(objs, name + '__' + suf); pivot(ch, pv); ch.parent = root
    ROOTS.append(root); return root

def crystal(mat, r, h, x, y, z, tilt, az):
    o = join([cyl(mat, r, h, n=6), cyl(mat, r, h*.45, z=h, n=6, r2=0.0)], 'tmpc')
    return place(o, x, y, z, tilt*math.cos(az), tilt*math.sin(az), az)

# ================= BÂTIMENTS =================
# Foreuse de ferrite
s = [cyl('dark', .46, .07, n=6), cyl('steel', .4, .03, z=.07, n=6)]
H = .78
for x, y in [(-.2, -.2), (.2, -.2), (-.2, .2), (.2, .2)]:
    s.append(box('orange', .05, .05, H, x, y, .1, rx=(.1 if y > 0 else -.1), ry=(-.1 if x > 0 else .1)))
for z in (.32, .58):
    for (x, y, sx, sy) in [(0, -.19, .36, .03), (0, .19, .36, .03), (-.19, 0, .03, .36), (.19, 0, .03, .36)]:
        k = 1 - (z-.1)/H*.45
        s.append(box('orange', sx*k if sx > .1 else sx, sy*k if sy > .1 else sy, .03, x*k, y*k, z, bev=0))
s.append(box('orange', .26, .26, .05, z=.1+H-.04))
s.append(cyl('steel', .06, .06, z=.1+H+.01, n=8, rx=PI/2, c=False))
s.append(box('light', .2, .17, .17, .27, -.27, .1)); s.append(box('glass', .12, .01, .06, .27, -.36, .17, bev=0))
for (x, y, r) in [(-.27, .25, .09), (-.2, .32, .07), (-.33, .33, .06)]:
    s.append(ico('ferrite', r, x, y, .1+r*.5, rz=x*5))
s.append(box('dark', .07, .3, .04, -.27, .08, .1, rx=-.25))
drill = [cyl('steel', .05, .72, z=.1, n=8)] + [tor('light', .065, .014, z=.15+i*.16) for i in range(4)]
model('mine_f', s, [(drill, 'spin', (0, 0, 0))])

# Mine de cristal
s = [cyl('dark', .46, .07, n=6), cyl('steel', .3, .05, z=.07, n=6)]
for i, (r, h, tilt, az, d) in enumerate([(.07, .42, 0, 0, 0), (.055, .3, .35, .3, .14), (.05, .26, .4, 2.2, .15), (.06, .34, .3, 4.1, .13), (.04, .2, .55, 5.4, .2), (.045, .22, .5, 1.2, .2)]):
    s.append(crystal('crystal', r, h, d*math.cos(az), d*math.sin(az), .1, tilt, az))
s.append(box('steel', .08, .08, .38, .33, -.25, .07)); s.append(box('steel', .3, .05, .05, .22, -.2, .43, rz=.6))
s.append(cyl('yellow', .04, .08, .1, -.05, .36, n=8))
for (x, y) in [(-.32, .2), (.3, .27)]:
    s.append(crystal('crystal', .03, .1, x, y, .07, .3, x*3))
model('mine_c', s)

# Synthétiseur de deutérium
s = [box('dark', .92, .92, .07)]
for (x, y, h) in [(-.2, -.18, .46), (.2, -.18, .4), (0, .2, .52)]:
    s += [cyl('tank', .14, h, x, y, .07, n=16), hemi('deut', .14, x, y, .07+h, sz=.8), tor('steel', .145, .014, x, y, .07+h*.35), tor('steel', .145, .014, x, y, .07+h*.75)]
s.append(cyl('steel', .022, .42, 0, -.18, .3, n=8, ry=PI/2, c=True))
s.append(cyl('steel', .022, .45, -.1, .02, .25, n=8, rx=PI/2, rz=.5, c=True))
s.append(box('steel', .16, .12, .12, .3, .3, .07)); s.append(box('deut', .05, .01, .03, .3, .24, .13, bev=0))
model('mine_d', s)

# Champ solaire
s = [box('dark', .94, .94, .05)]
for i in range(3):
    for j in range(2):
        x, y = (i-1)*.29, (j-.5)*.42
        s.append(cyl('steel', .02, .16, x, y, .05, n=6))
        s.append(box('panel', .26, .34, .02, x, y, .21, rx=-.45, c=True))
        s.append(box('light', .27, .02, .025, x, y-.15, .14+.0, rx=-.45, c=True, bev=0))
s.append(box('light', .1, .1, .08, .38, .38, .05))
model('solar', s)

# Réacteur à fusion
s = [cyl('dark', .45, .1, n=8), cyl('steel', .34, .05, z=.1, n=8)]
for k in range(4):
    a = PI/4 + k*PI/2; x, y = math.cos(a)*.33, math.sin(a)*.33
    s += [box('steel', .07, .07, .62, x, y, .1, rz=a), box('orange', .09, .09, .05, x, y, .72, rz=a)]
s.append(sph('core', .13, z=.5, seg=20, ring=10)); s.append(cyl('steel', .05, .28, z=.15, n=8))
ring = [tor('steel', .29, .035, z=.5, n=32), tor('engine', .29, .012, z=.5, rx=0, n=32, m=6)]
for k in range(3):
    a = k*2*PI/3; ring.append(box('light', .04, .04, .08, math.cos(a)*.29, math.sin(a)*.29, .5, c=True, rz=a))
model('fusion', s, [(ring, 'spin', (0, 0, .5))])

# Silos
s = [box('dark', .92, .92, .06)]
for (x, y, h) in [(-.2, -.15, .52), (.2, -.15, .44), (0, .21, .6)]:
    s += [cyl('light', .15, h, x, y, .06, n=18), cyl('steel', .16, .12, x, y, .06+h, n=18, r2=.02), tor('stripe', .152, .014, x, y, .06+h*.3, n=24), tor('stripe', .152, .014, x, y, .06+h*.36, n=24)]
s.append(box('steel', .4, .05, .03, 0, -.15, .5, bev=0)); s.append(box('steel', .05, .3, .03, .1, .03, .55, rz=.5, bev=0))
model('silo', s)

# Usine d'assemblage
s = [box('dark', .92, .92, .05), box('light', .72, .5, .28, -.04, 0, .05)]
for i in range(3):
    s.append(cyl('orange', .13, .5, -.28+i*.24, 0, .33+.0, n=3, rx=PI/2, ry=PI/2+PI/6, c=True))
s.append(box('dark', .2, .02, .17, -.1, -.255, .05)); s.append(box('yellow', .2, .02, .02, -.1, -.26, .23, bev=0))
s += [cyl('steel', .06, .62, .34, .26, .05, n=10), tor('stripe', .065, .014, .34, .26, .55), tor('stripe', .065, .014, .34, .26, .6)]
s.append(box('steel', .14, .26, .14, .36, -.2, .05)); s.append(box('orange', .12, .12, .06, .1, .32, .05))
model('factory', s)

# Laboratoire
s = [cyl('dark', .45, .1, n=12), cyl('light', .36, .08, z=.1, n=24), hemi('glass', .33, z=.18), cyl('cyan', .05, .3, z=.18, n=8), sph('cyan', .07, z=.5)]
s.append(cyl('steel', .015, .55, .32, .3, .1, n=6))
dish = [cyl('light', .03, .05, n=12, r2=.13, z=.0), cyl('steel', .01, .1, z=.04, n=6)]
dish = [place(join(dish, 'tmpd'), .3, -.3, .5, rx=.6)]
dishm = [cyl('steel', .02, .42, .3, -.3, .1, n=6)]
s += dishm
beacon = [sph('red', .035, .32, .3, .67)]
model('lab', s, [(dish, 'dish', (.3, -.3, .5)), (beacon, 'beacon', (.32, .3, .67))])

# Chantier spatial
s = [box('dark', .94, .94, .06), box('steel', .06, .8, .02, -.12, 0, .06, bev=0), box('steel', .06, .8, .02, .12, 0, .06, bev=0)]
for x in (-.39, .39):
    for y in (-.33, .33):
        s += [box('yellow', .06, .06, .72, x, y, .06), box('dark', .02, .02, .5, x, y, .2, rz=.78, bev=0)]
    s.append(box('yellow', .05, .72, .05, x, 0, .76))
s += [box('hull', .18, .5, .1, 0, -.05, .12), cyl('hull', .09, .18, 0, .29, .17, n=4, rx=-PI/2, r2=0, c=True), box('cyan', .19, .04, .02, 0, -.05, .22, bev=0), box('steel', .1, .14, .07, 0, -.12, .22)]
beam = [box('yellow', .82, .06, .05, 0, 0, .78), box('steel', .08, .08, .06, 0, 0, .72), cyl('steel', .008, .3, 0, 0, .42, n=6)]
model('yard', s, [(beam, 'beam', (0, 0, .78))])

# Tourelle laser
s = [cyl('steel', .27, .12, n=8), cyl('dark', .21, .06, z=.12, n=8)]
head = [box('light', .26, .28, .15, 0, 0, .18, bev=.03), box('dark', .2, .2, .03, 0, 0, .33, bev=.01), box('red', .08, .02, .03, 0, .145, .27, bev=0)]
for x in (-.06, .06):
    head += [cyl('steel', .025, .3, x, .26, .25, n=8, rx=-PI/2, c=True), cyl('red', .031, .04, x, .42, .25, n=8, rx=-PI/2, c=True)]
model('turret', s, [(head, 'head', (0, 0, .18))])

# Canon ionique
s = [cyl('dark', .24, .08, n=8), cyl('steel', .11, .3, z=.08, n=8, r2=.06)]
for k in range(3):
    a = k*2*PI/3; s.append(box('light', .05, .05, .42, math.cos(a)*.17, math.sin(a)*.17, .08, rx=-math.sin(a)*.25, ry=math.cos(a)*.25))
orb = [sph('blue', .14, z=.56, seg=20, ring=10)]
ringi = [tor('light', .24, .016, z=.56, n=32)]
model('ion', s, [(orb, 'orb', (0, 0, .56)), (ringi, 'ring', (0, 0, .56))])

# Bouclier planétaire
s = [cyl('dark', .38, .1, n=6), cyl('steel', .09, .38, z=.1, n=6, r2=.04), sph('cyan', .11, z=.55, seg=16)]
for k in range(3):
    a = k*2*PI/3; s.append(box('light', .03, .2, .3, math.cos(a)*.12, math.sin(a)*.12, .1, rz=a+PI/2))
s.append(tor('cyan', .2, .012, z=.55, rx=.4, n=28))
model('dome', s)

# ================= VAISSEAUX (nez vers +Y) =================
# Sonde
s = [ico('light', .11, sub=1), tor('purple', .15, .012, rx=PI/2), cyl('dark', .05, .06, 0, -.12, 0, n=8, rx=PI/2, c=True), cyl('purple', .035, .02, 0, -.16, 0, n=8, rx=PI/2, c=True)]
for k in range(3):
    a = k*2*PI/3; s.append(cyl('steel', .006, .18, math.cos(a)*.1, .05, math.sin(a)*.1, n=4, rx=-PI/2+.3, c=True))
s.append(cyl('light', .02, .04, 0, .12, 0, n=10, rx=-PI/2, r2=.07, c=True))
model('probe', s)

# Chasseur
s = [cyl('hull', .08, .62, 0, .02, 0, n=4, rx=-PI/2, r2=0, c=True), box('dark', .1, .22, .07, 0, -.2, 0, c=True)]
for sgn in (-1, 1):
    s += [box('light', .34, .14, .018, sgn*.18, -.12, 0, rz=sgn*.45, c=True), box('red', .03, .1, .03, sgn*.33, -.2, 0, c=True, bev=0), cyl('steel', .012, .16, sgn*.1, .02, -.02, n=6, rx=-PI/2, c=True)]
s += [sph('glass', .045, 0, .02, .045, sy=2.2), cyl('engine', .04, .03, 0, -.32, 0, n=8, rx=PI/2, c=True), box('light', .015, .1, .1, 0, -.24, .06, c=True)]
model('fighter', s)

# Cargo
s = [box('steel', .3, .66, .2, c=True), box('light', .24, .16, .14, 0, .4, .02, c=True), box('glass', .2, .02, .05, 0, .48, .06, c=True, bev=0)]
for (x, y) in [(-.2, .12), (.2, .12), (-.2, -.14), (.2, -.14)]:
    s.append(box('orange', .12, .22, .14, x, y, 0, c=True))
s.append(box('orange', .2, .4, .08, 0, 0, .14, c=True))
for x in (-.08, .08):
    s += [cyl('dark', .05, .08, x, -.36, 0, n=10, rx=PI/2, c=True), cyl('engine', .04, .02, x, -.41, 0, n=10, rx=PI/2, c=True)]
model('cargo', s)

# Croiseur
s = [box('hull', .3, .78, .15, 0, -.08, 0, c=True), cyl('hull', .21, .42, 0, .5, 0, n=4, rx=-PI/2, r2=.02, c=True)]
s += [box('light', .14, .22, .16, 0, -.25, .14, c=True), box('glass', .12, .02, .04, 0, -.14, .18, c=True, bev=0), box('cyan', .31, .03, .02, 0, .15, .08, c=True, bev=0), box('cyan', .31, .03, .02, 0, -.05, .08, c=True, bev=0)]
for y in (.22, .02):
    s += [cyl('steel', .05, .04, 0, y, .08, n=8), cyl('steel', .012, .14, -.02, y+.08, .1, n=6, rx=-PI/2, c=True), cyl('steel', .012, .14, .02, y+.08, .1, n=6, rx=-PI/2, c=True)]
for sgn in (-1, 1):
    s.append(box('steel', .12, .3, .04, sgn*.2, -.25, 0, c=True))
for x in (-.1, 0, .1):
    s += [cyl('dark', .045, .08, x, -.5, 0, n=10, rx=PI/2, c=True), cyl('engine', .036, .02, x, -.55, 0, n=10, rx=PI/2, c=True)]
model('cruiser', s)

# Recycleur
s = [box('steel', .34, .56, .2, c=True), box('yellow', .35, .05, .21, 0, .12, 0, c=True, bev=0), box('yellow', .35, .05, .21, 0, -.1, 0, c=True, bev=0), box('light', .16, .14, .12, 0, -.12, .14, c=True)]
for sgn in (-1, 1):
    s += [box('yellow', .05, .3, .05, sgn*.13, .38, 0, rz=-sgn*.35, c=True), box('steel', .04, .12, .05, sgn*.07, .55, 0, rz=sgn*.6, c=True)]
s.append(tor('steel', .1, .02, 0, .32, 0, rx=PI/2, n=16))
for x in (-.09, .09):
    s += [cyl('dark', .05, .08, x, -.32, 0, n=10, rx=PI/2, c=True), cyl('engine', .04, .02, x, -.37, 0, n=10, rx=PI/2, c=True)]
model('recycler', s)

# Vaisseau colonial
s = [cyl('light', .06, .9, n=10, rx=PI/2, c=True), tor('hull', .3, .06, rx=PI/2, n=32, m=10), tor('green', .3, .02, 0, 0, .065, rx=PI/2, n=32, m=6)]
for k in range(4):
    a = k*PI/2+PI/4; s.append(box('steel', .02, .02, .28, math.cos(a)*.15, 0, math.sin(a)*.15, ry=-a+PI/2, c=True, bev=0))
s += [hemi('glass', .12, 0, .45, 0, sz=1.0), sph('green', .08, 0, .45, 0), box('steel', .14, .2, .14, 0, -.32, 0, c=True), cyl('engine', .06, .03, 0, -.44, 0, n=12, rx=PI/2, c=True)]
s[-4].rotation_euler = (-PI/2, 0, 0)
model('colony', s)

# Cuirassé
s = [box('hull', .5, 1.2, .2, 0, -.05, 0, c=True), cyl('hull', .33, .5, 0, .78, 0, n=4, rx=-PI/2, r2=.02, c=True), box('light', .34, .8, .12, 0, -.15, .15, c=True), box('light', .18, .26, .16, 0, -.42, .3, c=True), box('glass', .16, .02, .04, 0, -.29, .34, c=True, bev=0)]
s += [box('red', .51, .04, .02, 0, .35, .08, c=True, bev=0), box('red', .51, .04, .02, 0, -.55, .08, c=True, bev=0)]
for y in (.25, .02, -.2):
    s += [cyl('steel', .06, .05, 0, y, .21, n=8)] + [cyl('steel', .014, .2, d, y+.12, .24, n=6, rx=-PI/2, c=True) for d in (-.025, .025)]
for sgn in (-1, 1):
    s += [box('steel', .16, .5, .06, sgn*.32, -.3, 0, c=True), cyl('steel', .05, .04, sgn*.2, .3, -.08, n=8)]
for x in (-.18, -.06, .06, .18):
    s += [cyl('dark', .055, .1, x, -.68, 0, n=10, rx=PI/2, c=True), cyl('engine', .045, .02, x, -.74, 0, n=10, rx=PI/2, c=True)]
model('battleship', s)

# Disposition pour l'aperçu
# Satellite solaire
s = [box('hull', .16, .16, .2, c=True, bev=.015), box('yellow', .17, .17, .05, c=True, bev=0), cyl('light', .02, .05, 0, 0, .12, n=12, r2=.08), cyl('steel', .006, .12, .03, 0, .16, n=4), sph('engine', .022, 0, 0, -.12)]
for sgn in (-1, 1):
    s += [cyl('steel', .012, .14, sgn*.15, 0, 0, n=6, ry=PI/2, c=True), box('panel', .36, .2, .012, sgn*.4, 0, 0, c=True, bev=0), box('light', .37, .012, .018, sgn*.4, .1, 0, c=True, bev=0), box('light', .37, .012, .018, sgn*.4, -.1, 0, c=True, bev=0)]
    for k in range(4):
        s.append(box('light', .012, .2, .018, sgn*(.22+k*.12), 0, 0, c=True, bev=0))
model('satellite', s)

B = ['mine_f', 'mine_c', 'mine_d', 'solar', 'fusion', 'silo', 'factory', 'lab', 'yard', 'turret', 'ion', 'dome']
S = ['probe', 'fighter', 'cargo', 'cruiser', 'recycler', 'colony', 'battleship', 'satellite']
for i, n in enumerate(B):
    bpy.data.objects[n].location = ((i % 6)*1.25 - 3.1, -(i//6)*1.3 + 1.6, 0)
for i, n in enumerate(S):
    bpy.data.objects[n].location = (i*0.95 - 3.3, -1.7, .35)
result = {'roots': [o.name for o in ROOTS], 'objects': len(bpy.data.objects), 'faces': sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')}
