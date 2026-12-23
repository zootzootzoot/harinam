"""Every piece of real metal on the page, rendered with Blender Cycles.

  blender -b -P art/render.py -- <scene> <outdir> [quality]

Scenes: kartal, earring, turn, case, box, lamp
Units: 1 Blender unit = 1 cm.
"""
import bpy, bmesh, sys, os
from math import pi, tau, sin, cos, sqrt, radians
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import motif

args = sys.argv[sys.argv.index('--') + 1:]
SCENE, OUT = args[0], args[1]
Q = float(args[2]) if len(args) > 2 else 1.0

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == kind
        S.cycles.device = 'GPU'
        break
    except Exception as e:
        print('device', kind, e)
S.cycles.samples = int(320 * Q)
S.cycles.use_denoising = True
S.cycles.max_bounces = 12
S.render.film_transparent = True
S.render.image_settings.file_format = 'PNG'
S.render.image_settings.color_mode = 'RGBA'
S.view_settings.view_transform = 'Khronos PBR Neutral'
S.view_settings.exposure = 0.25

PINK = (0.45, 0.012, 0.075)
BLUSH = (0.90, 0.52, 0.55)


# ---------- materials ----------
def mat(name, color, metallic=0.0, rough=0.5, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough
    for k, v in kw.items():
        b.inputs[k.replace('_', ' ')].default_value = v
    return m


def grain(m, scale=(900, 900, 30), strength=0.05, dist=0.002):
    """Fine brushed grain so the metal is not a computer mirror."""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 1.0
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = strength
    bu.inputs['Distance'].default_value = dist
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    nt.links.new(n.outputs['Fac'], bu.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def lathe_brass():
    """Spun brass: anisotropic, with uneven concentric tool marks."""
    m = mat('brass', (0.95, 0.60, 0.17), 1.0, 0.24, Anisotropic=0.72)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    N, L = nt.nodes.new, nt.links.new
    tan = N('ShaderNodeTangent'); tan.direction_type = 'RADIAL'; tan.axis = 'Z'
    L(tan.outputs['Tangent'], b.inputs['Tangent'])
    tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ')
    L(tc.outputs['Object'], sep.inputs[0])
    def math(op, a, c=None):
        k = N('ShaderNodeMath'); k.operation = op
        for i, v in enumerate((a, c)):
            if v is None: continue
            if isinstance(v, (int, float)): k.inputs[i].default_value = v
            else: L(v, k.inputs[i])
        return k.outputs[0]
    r = math('SQRT', math('ADD', math('MULTIPLY', sep.outputs[0], sep.outputs[0]),
                          math('MULTIPLY', sep.outputs[1], sep.outputs[1])))
    comb = N('ShaderNodeCombineXYZ'); L(r, comb.inputs[0])
    n1 = N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 26; n1.inputs['Detail'].default_value = 9
    L(comb.outputs[0], n1.inputs['Vector'])
    bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.42; bu.inputs['Distance'].default_value = 0.02
    L(n1.outputs['Fac'], bu.inputs['Height']); L(bu.outputs['Normal'], b.inputs['Normal'])
    # hand-worn patina: colour and roughness drift
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.1; n2.inputs['Detail'].default_value = 6
    L(tc.outputs['Object'], n2.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.68
    ramp.color_ramp.elements[0].color = (0.80, 0.43, 0.09, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.70, 0.24, 1)
    L(n2.outputs['Fac'], ramp.inputs[0]); L(ramp.outputs[0], b.inputs['Base Color'])
    rr = N('ShaderNodeMapRange')
    rr.inputs['To Min'].default_value, rr.inputs['To Max'].default_value = 0.34, 0.17
    L(n2.outputs['Fac'], rr.inputs['Value']); L(rr.outputs[0], b.inputs['Roughness'])
    return m


GOLD = grain(mat('gold', (1.0, 0.66, 0.19), 1.0, 0.17))
SATIN = grain(mat('satin', (0.62, 0.30, 0.06), 1.0, 0.42), strength=0.12)
BRUSHED = grain(mat('brushed', (1.0, 0.63, 0.17), 1.0, 0.27), (700, 700, 12), 0.10)
RESIN = mat('resin', (0.52, 0.012, 0.10), 0, 0.16, Coat_Weight=0.6)
DARK = mat('dark', (0.01, 0.004, 0.006), 0, 0.6)
SILICONE = mat('silicone', (0.72, 0.30, 0.30), 0, 0.45)


# ---------- helpers ----------
def add(mesh_or_curve, name, material, parent=None):
    o = bpy.data.objects.new(name, mesh_or_curve)
    S.collection.objects.link(o)
    if material: o.data.materials.append(material)
    if parent: o.parent = parent
    return o


def bevelled_box(name, size, r, material, parent=None, loc=(0, 0, 0), seg=5):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = add(me, name, material, parent); o.location = loc
    b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = seg; b.limit_method = 'ANGLE'
    smooth(o)
    return o


def smooth(o, angle=40):
    for p in o.data.polygons: p.use_smooth = True
    w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True


def spin(name, prof, material, seg=256, parent=None):
    """Revolve an (r, z) profile round Z."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))])
        else: rings.append([bm.verts.new((r * cos(tau * i / seg), r * sin(tau * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: f = (a[0], b[i], b[j])
            elif len(b) == 1: f = (a[i], b[0], a[j])
            else: f = (a[i], b[i], b[j], a[j])
            bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return add(me, name, material, parent)


def catmull(pts, n=10):
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = map(Vector, (P[i - 1], P[i], P[i + 1], P[i + 2]))
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(tuple(pts[-1]))
    return out


def tube(name, pts, r, material, parent=None, res=10, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_endpoint_u = not cyclic; sp.use_cyclic_u = cyclic; sp.order_u = 4; sp.resolution_u = res
    return add(cu, name, material, parent)


def card(loc, size, power, color=(1, 1, 1), aim=(0, 0, 0)):
    d = bpy.data.lights.new('card', 'AREA'); d.shape = 'RECTANGLE'
    d.size, d.size_y = size; d.energy = power; d.color = color
    o = bpy.data.objects.new('card', d); S.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def world(color, strength):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength


def studio(bounce, sky=(1.0, 0.90, 0.74), k=1.0):
    """A wrap-round gradient room: warm light above, dark band at the horizon, cloth colour below.
    Flat gold faces mirror one patch of the room each, so the room itself has to be interesting."""
    w = bpy.data.worlds.new('studio'); S.world = w; w.use_nodes = True
    nt = w.node_tree; N, L = nt.nodes.new, nt.links.new
    bg = nt.nodes['Background']
    tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sep.inputs[0])
    ramp = N('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'EASE'
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    L(sep.outputs[2], mr.inputs['Value']); L(mr.outputs[0], ramp.inputs[0])
    stops = [(0.0, bounce, 0.45), (0.22, bounce, 1.0), (0.36, sky, 1.55), (0.47, sky, 1.75), (0.55, (0.55, 0.30, 0.12), 0.45),
             (0.68, sky, 1.3), (0.86, sky, 2.0), (1.0, sky, 0.7)]
    while len(cr.elements) < len(stops): cr.elements.new(0.5)
    for e, (pos, c, v) in zip(cr.elements, stops):
        e.position = pos; e.color = (*[x * v for x in c], 1)
    # slow vertical folds, as if the room were hung with cloth
    at = N('ShaderNodeMath'); at.operation = 'ARCTAN2'; L(sep.outputs[0], at.inputs[0]); L(sep.outputs[1], at.inputs[1])
    si = N('ShaderNodeMath'); si.operation = 'SINE'
    mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 3.0; mu.inputs[2].default_value = 0.9
    L(at.outputs[0], mu.inputs[0]); L(mu.outputs[0], si.inputs[0])
    m2 = N('ShaderNodeMapRange'); m2.inputs['From Min'].default_value = -1
    m2.inputs['To Min'].default_value = 0.45 * k; m2.inputs['To Max'].default_value = 1.25 * k
    L(si.outputs[0], m2.inputs['Value'])
    L(ramp.outputs[0], bg.inputs[0]); L(m2.outputs[0], bg.inputs[1])


def camera(loc, aim, lens=85, ortho=None):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); S.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    c.lens = lens
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    S.camera = o
    return o


def catcher(z=0, size=60):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    bpy.context.object.is_shadow_catcher = True


def shoot_with_shadow(name, w, h):
    '''Object alone, then object plus floor; compose.py turns the difference into a soft tinted shadow.'''
    floor = [o for o in bpy.data.objects if o.type == 'MESH' and o.is_shadow_catcher]
    shoot(name + '_s.png', w, h)
    for o in floor:                      # keep the cloth's bounce, hide the cloth
        o.is_shadow_catcher = False; o.visible_camera = False
        o.data.materials.append(mat('cloth', (0.93, 0.60, 0.63), 0, 0.9))
    shoot(name + '_o.png', w, h)


def shoot(name, w, h):
    S.render.resolution_x, S.render.resolution_y = w, h
    S.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)


# ---------- the earring ----------
def polys(shapes, name, depth, bevel, material, parent, z):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth / 2; cu.bevel_depth = bevel; cu.bevel_resolution = 2; cu.offset = -bevel
    for sh in shapes:
        sp = cu.splines.new('POLY'); sp.points.add(len(sh) - 1); sp.use_cyclic_u = True
        for p, (x, y) in zip(sp.points, sh): p.co = (x / 10, y / 10, 0, 1)
    o = add(cu, name, material, parent); o.location = (0, 0, z)
    return o


EW, ED, EH = 0.8, 0.9, 4.6     # 8 x 9 x 46 mm: a slim bar, as deep as a pin cell and a small driver need


def column(n=16, pitch=0.262, h=0.242, w=0.215):
    """Sixteen petals in a column, one for each name. Local x across, y up, in mm for polys()."""
    out, y0 = [], -(n - 1) * pitch / 2
    for k in range(n):
        out.append([(x * 10, (y0 + k * pitch + y) * 10) for x, y in
                    [(px, py - h / 2) for px, py in _petal_up(h, w)]])
    return out


def _petal_up(h, w, n=16):
    L = []
    for i in range(n + 1):
        t = i / n
        L.append((w / 2 * (sin(pi * t ** 0.72)) ** 0.85 if 0 < t < 1 else 0, h * t))
    return L + [(-x, y) for x, y in reversed(L[1:-1])]


def earring(clip=True):
    """A plain gold bar. Front faces -Y, top faces +Z, origin at the bar's centre."""
    root = bpy.data.objects.new('earring', None); S.collection.objects.link(root)
    W, D, H = EW, ED, EH
    body = bevelled_box('body', (W, D, H), 0.06, GOLD, root, seg=6)
    cuts = [('front', (W - 0.15, 0.05, H - 0.15), 0.02, BRUSHED, (0, -D / 2, 0)),
            ('left', (0.05, D - 0.2, H - 0.2), 0.02, SATIN, (-W / 2, 0, 0)),
            ('right', (0.05, D - 0.2, H - 0.2), 0.02, SATIN, (W / 2, 0, 0)),
            ('top', (0.52, 0.56, 0.1), 0.045, DARK, (0, 0, H / 2)),
            ('window', (0.44, 0.06, 2.3), 0.028, RESIN, (0, D / 2, -0.95))]
    for n, size, r, m, loc in cuts:
        c = bevelled_box(n, size, r, m, root, loc, 4)
        b = body.modifiers.new(n, 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'; b.material_mode = 'TRANSFER'
        c.hide_render = c.hide_viewport = True
    body.modifiers.move(body.modifiers.find('wn'), len(body.modifiers) - 1)
    # resin strip on the back: a closed metal shell would block Bluetooth
    bevelled_box('resin', (0.41, 0.05, 2.27), 0.022, RESIN, root, (0, D / 2 - 0.012, -0.95), 4)
    # speaker grille in the top end, facing the ear
    bevelled_box('plate', (0.49, 0.53, 0.03), 0.012, SATIN, root, (0, 0, H / 2 - 0.03), 2)
    bm = bmesh.new()
    for a in range(5):
        for b in range(5):
            bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=0.027,
                                      matrix=Matrix.Translation(((a - 2) * 0.09, (b - 2) * 0.095, H / 2 - 0.016)))
    me = bpy.data.meshes.new('holes'); bm.to_mesh(me); bm.free(); add(me, 'holes', DARK, root)
    # the petals run down both sides
    for sx in (-1, 1):
        r = polys(column(), 'petals', 0.05, 0.011, GOLD, root, 0)
        r.rotation_euler = (pi / 2, 0, sx * pi / 2); r.location = (sx * (W / 2 - 0.012), 0, 0)
    for x in (-0.14, 0.14):
        c = spin('pin', [(0, 0.012), (0.05, 0.012), (0.06, 0)], SATIN, 32, root)
        c.rotation_euler = (pi, 0, 0); c.location = (x, 0, -H / 2)
    if clip:                                   # sprung arm: leaves the back, passes under the lobe, presses from behind
        y0, z0 = D / 2, 0.62
        path = [(y0 - 0.1, z0 + 0.05), (y0 + 0.10, z0), (y0 + 0.40, z0 - 0.02), (y0 + 0.62, z0 + 0.18), (y0 + 0.62, z0 + 0.52), (y0 + 0.55, z0 + 0.95), (y0 + 0.50, z0 + 1.2)]
        for x in (-0.12, 0.12):
            tube('arm', [(x, a, b) for a, b in path], 0.05, GOLD, root)
        tube('hinge', [(-0.25, y0 + 0.05, z0), (-0.1, y0 + 0.05, z0), (0.1, y0 + 0.05, z0), (0.25, y0 + 0.05, z0)], 0.08, GOLD, root)
        pad = spin('paddle', [(0, 0.05), (0.30, 0.05), (0.34, 0.03), (0.34, -0.02), (0.30, -0.04), (0, -0.04)], GOLD, 96, root)
        pad.rotation_euler = (pi / 2, 0, 0); pad.location = (0, y0 + 0.50, z0 + 1.12)
        cush = spin('cushion', [(0, 0.12), (0.20, 0.115), (0.27, 0.08), (0.29, 0.0), (0, 0.0)], SILICONE, 96, root)
        cush.rotation_euler = (pi / 2, 0, 0); cush.location = (0, y0 + 0.455, z0 + 1.12)
    return root


def jewel_light(bounce=PINK, k=1.0):
    """The gradient room, plus softboxes for the crisp edges."""
    studio(bounce, k=0.85 * k)
    card((-7, -6, 7), (5, 7), 620 * k, (1, 0.96, 0.90))
    card((7, -5, 3), (1.6, 9), 420 * k, (1, 0.95, 0.88))
    card((1, 7, 8), (7, 3), 480 * k, (1, 0.93, 0.84))


# ---------- scenes ----------
def kartal_mesh():
    dome = [(0.0, 1.02), (0.55, 0.99), (1.10, 0.90), (1.62, 0.72), (2.02, 0.44), (2.24, 0.16), (2.42, 0.03),
            (2.75, 0.0), (3.4, 0.045), (4.1, 0.04), (4.6, 0.0), (4.86, -0.045), (4.97, -0.10), (5.0, -0.17), (4.95, -0.23), (4.7, -0.20)]
    return spin('kartal', catmull(dome, 14), lathe_brass(), 360)


def scene_kartal():
    kartal_mesh()
    world((0.05, 0.016, 0.022), 1.0)
    card((-9, 8, 13), (6, 9), 2300, (1, 0.96, 0.9))
    card((11, -7, 9), (2.2, 12), 1100, (1, 0.93, 0.84))
    card((-3, -13, 6), (12, 3), 620, tuple(min(1, c * 2.2) for c in PINK))
    card((6, 12, 7), (3, 6), 700, (1, 0.9, 0.8))
    camera((0, 0, 40), (0, 0, 0), ortho=10.3)
    shoot('kartal.png', int(1200 * max(Q, .5)), int(1200 * max(Q, .5)))


def scene_earring():
    worn = 'worn' in args
    e = earring(clip=not worn); e.rotation_euler = (0, 0, radians(20 if worn else -32))
    jewel_light((0.50, 0.20, 0.10) if worn else PINK)
    camera((0, -22, 4.0 if not worn else 2.4), (0, 0.1, 0.0), 145)
    shoot('worn.png' if worn else 'earring.png', 700, 1300)


def scene_turn():
    e = earring(); jewel_light(BLUSH)
    camera((0, -24, 5.2), (0, 0.1, 0.0), 163)
    n = int(args[3]) if len(args) > 3 else 36
    S.cycles.samples = int(200 * Q)
    a, b = (int(args[4]), int(args[5])) if len(args) > 5 else (0, n)
    for i in range(a, b):
        e.rotation_euler = (0, 0, tau * i / n)
        shoot(f'turn_{i:02d}.png', 300, 600)


def wood():
    m = mat('wood', (0.12, 0.04, 0.015), 0, 0.42, Coat_Weight=0.25, Coat_Roughness=0.3)
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 5.0, 5.0)
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 10; n.inputs['Distortion'].default_value = 1.2
    r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[1].position = 0.68
    r.color_ramp.elements[0].color = (0.045, 0.012, 0.006, 1); r.color_ramp.elements[1].color = (0.27, 0.095, 0.035, 1)
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); L(n.outputs['Fac'], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color'])
    bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.25; bu.inputs['Distance'].default_value = 0.01
    L(n.outputs['Fac'], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    return m


def cloth(name, color):
    return grain(mat(name, color, 0, 0.9, Sheen_Weight=0.5, Sheen_Roughness=0.4), (260, 260, 260), 0.35, 0.01)


CW, CD = 6.2, 4.3          # the case, seen from above


def lid(parent, wd, dye):
    """A textile printing block: the motif carved in wood, old pink dye left in the hollows."""
    o = bpy.data.objects.new('lid', None); S.collection.objects.link(o); o.parent = parent
    slab = bevelled_box('slab', (CW, CD, 0.7), 0.22, wd, o, (0, 0, 0.35), 6)
    cut = bevelled_box('lcut', (CW - 0.46, CD - 0.46, 0.2), 0.09, dye, o, (0, 0, 0.7), 4)
    m = slab.modifiers.new('p', 'BOOLEAN'); m.object = cut; m.operation = 'DIFFERENCE'; m.material_mode = 'TRANSFER'
    cut.hide_render = cut.hide_viewport = True
    slab.modifiers.move(slab.modifiers.find('wn'), len(slab.modifiers) - 1)
    k = 2.46
    r = polys([[(-y * k, x * k) for x, y in sh] for sh in motif.shapes()], 'carve', 0.1, 0.02, wd, o, 0.65)
    return o


def cable(pts, colour, parent=None):
    t = tube('cable', pts, 0.115, colour, parent, 16)
    return t


def plug(parent, loc, rot):
    p = bpy.data.objects.new('plug', None); S.collection.objects.link(p); p.parent = parent
    p.location = loc; p.rotation_euler = rot
    bevelled_box('shell', (0.95, 0.62, 0.30), 0.12, GOLD, p, (0, 0, 0), 5)
    bevelled_box('tip', (0.5, 0.42, 0.13), 0.06, mat('steel', (0.75, 0.70, 0.66), 1, 0.25), p, (0.68, 0, 0), 4)
    return p


def scene_case():
    wd, dye = wood(), cloth('dye', (0.40, 0.008, 0.07))
    lining, cord = cloth('lining', (0.38, 0.008, 0.065)), cloth('cord', (0.42, 0.008, 0.075))
    root = bpy.data.objects.new('case', None); S.collection.objects.link(root)
    base = bevelled_box('base', (CW, CD, 1.75), 0.24, wd, root, (0, 0, 0.875), 6)
    well = bevelled_box('well', (CW - 0.5, CD - 0.5, 0.7), 0.12, lining, root, (0, 0, 1.75), 4)
    m = base.modifiers.new('w', 'BOOLEAN'); m.object = well; m.operation = 'DIFFERENCE'; m.material_mode = 'TRANSFER'
    well.hide_render = well.hide_viewport = True
    for y in (-0.72, 0.72):
        c = bevelled_box('nest', (EH + 0.16, EW + 0.16, 1.4), 0.08, mat('deep', (0.22, 0.006, 0.04), 0, 0.9), root, (0, y, 1.4), 4)
        m = base.modifiers.new('n', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.material_mode = 'TRANSFER'
        c.hide_render = c.hide_viewport = True
        e = earring(clip=False); e.parent = root
        e.rotation_euler = (radians(-90), 0, radians(90)); e.location = (0, y, 1.36)
    base.modifiers.move(base.modifiers.find('wn'), len(base.modifiers) - 1)
    l = lid(root, wd, dye)
    # hinge at the back edge, lid leaning open: turn it over so the lining faces us
    l.rotation_euler = (radians(-108), 0, 0)
    l.location = (0, CD / 2 + 0.10 + CD / 2 * -cos(radians(108)), 1.80 + CD / 2 * sin(radians(108)))
    liner = bevelled_box('liner', (CW - 0.5, CD - 0.5, 0.06), 0.03, lining, l, (0, 0, -0.01), 3)
    pr = polys([[(-y * 2.2, x * 2.2) for x, y in sh] for sh in motif.shapes()], 'emb', 0.02, 0.004, cloth('emb', (0.90, 0.34, 0.38)), l, -0.045)
    for x in (-1.7, 1.7):
        h = tube('hinge', [(x - 0.5, 0, 0), (x - 0.2, 0, 0), (x + 0.2, 0, 0), (x + 0.5, 0, 0)], 0.13, GOLD, root)
        h.location = (0, CD / 2 + 0.05, 1.72)
    # charging: cable in the right side, a small warm light on the front
    plug(root, (CW / 2 + 0.55, -0.4, 0.7), (0, 0, pi))
    cable([(CW / 2 + 0.95, -0.4, 0.7), (CW / 2 + 1.5, -0.4, 0.66), (CW / 2 + 2.3, -0.7, 0.18), (CW / 2 + 2.9, -1.9, 0.12),
           (CW / 2 + 1.9, -3.4, 0.12), (CW / 2 - 0.6, -3.9, 0.12), (CW / 2 - 4, -3.5, 0.12), (CW / 2 - 9, -4.6, 0.12), (-14, -4.0, 0.12)], cord, root)
    led = bpy.data.materials.new('led'); led.use_nodes = True
    b = led.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, 0.45, 0.10, 1); b.inputs['Emission Strength'].default_value = 14
    d = spin('led', [(0, 0.02), (0.07, 0.015), (0.09, 0)], led, 32, root); d.rotation_euler = (pi / 2, 0, 0); d.location = (0, -CD / 2 - 0.005, 0.86)
    root.rotation_euler = (0, 0, radians(-24))
    catcher()
    studio(BLUSH, k=0.8)
    card((-9, -4, 13), (6, 6), 1900, (1, 0.95, 0.88), (0, 0, 1)); card((9, -9, 7), (2.5, 8), 420, (1, 0.93, 0.85), (0, 0, 1))
    camera((0, -24, 17.5), (0.35, 0.2, 1.75), 80)
    shoot_with_shadow('case', int(1200 * max(Q, .5)), int(1080 * max(Q, .5)))


def scene_box():
    wd, dye = wood(), cloth('dye', (0.40, 0.008, 0.07)); cord = cloth('cord', (0.42, 0.008, 0.075))
    root = bpy.data.objects.new('k', None); S.collection.objects.link(root)
    # closed case, carved lid up
    c = bpy.data.objects.new('c', None); S.collection.objects.link(c); c.location = (0, 3.35, 0)
    bevelled_box('base', (CW, CD, 1.75), 0.24, wd, c, (0, 0, 0.875), 6)
    l = lid(c, wd, dye); l.location = (0, 0, 1.8)
    # the pair, one face up and one on its back edge so the petals show
    for x, r, roll in ((-3.0, 2, 0), (-1.55, -2, 90)):
        h = bpy.data.objects.new('lie', None); S.collection.objects.link(h)
        h.location = (x, -2.75, ED / 2 if not roll else EW / 2); h.rotation_euler = (0, 0, radians(r))
        e = earring(clip=False); e.parent = h; e.rotation_euler = (radians(-90), radians(roll), 0)
        e.rotation_mode = 'XYZ'
        e.matrix_local = Matrix.Rotation(radians(roll), 4, 'Y') @ Matrix.Rotation(radians(-90), 4, 'X')
    for x in (0.35, 1.35):
        q = spin('cush', [(0, 0.14), (0.22, 0.13), (0.29, 0.09), (0.32, 0.0), (0, 0.0)], SILICONE, 96); q.location = (x, -4.75, 0)
    pts = []
    for i in range(110):
        a = 0.6 + i / 110 * tau * 2.75; rr = 1.28 + 0.0042 * i
        pts.append((1.55 + rr * cos(a), -2.05 + rr * sin(a), 0.14 + 0.0022 * i + 0.05 * sin(a * 3)))
    ex, ey, ez = pts[-1]; a = 0.6 + tau * 2.75
    pts += [(ex - 0.55 * sin(a), ey + 0.55 * cos(a), 0.22), (ex - 1.0 * sin(a) + 0.25, ey + 1.0 * cos(a), 0.15)]
    cable(pts, cord)
    dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
    from math import atan2
    t = atan2(dy, dx)
    plug(root, (pts[-1][0] + 0.42 * cos(t), pts[-1][1] + 0.42 * sin(t), 0.16), (0, 0, t))
    catcher()
    studio(BLUSH, k=0.95)
    card((-8, 7, 12), (4, 4), 2300, (1, 0.95, 0.88)); card((10, -6, 9), (2, 9), 420, (1, 0.93, 0.85))
    camera((0, -0.35, 40), (0, -0.35, 0), ortho=13.2)
    shoot_with_shadow('box', int(960 * max(Q, .5)), int(1200 * max(Q, .5)))


def lamp_mesh():
    b = lathe_brass()
    prof = [(0, 0.0), (2.5, 0.0), (2.62, 0.08), (2.60, 0.2), (2.40, 0.32), (2.05, 0.42), (1.55, 0.72), (1.02, 1.12), (0.62, 1.42),
            (0.44, 1.72), (0.62, 1.90), (0.86, 2.04), (0.62, 2.20), (0.38, 2.42), (0.33, 3.0), (0.40, 3.5), (0.62, 3.68), (0.40, 3.86),
            (0.50, 4.12), (0.95, 4.42), (1.65, 4.78), (2.18, 5.28), (2.40, 5.80), (2.52, 6.02), (2.46, 6.08), (2.30, 5.98), (2.05, 5.40), (1.5, 5.05), (0, 4.92)]
    spin('lamp', catmull(prof, 8), b, 256)
    oil = mat('oil', (0.55, 0.22, 0.02), 0, 0.03, Transmission_Weight=0.35, IOR=1.47)
    spin('oil', [(0, 5.62), (2.13, 5.62)], oil, 128)
    spin('holder', [(0, 5.6), (0.42, 5.62), (0.36, 5.74), (0.16, 5.84), (0.15, 6.22), (0.11, 6.24), (0, 6.24)], GOLD, 64)
    spin('wick', [(0.10, 6.1), (0.09, 6.46), (0.05, 6.56), (0, 6.58)], mat('wick', (0.06, 0.03, 0.02), 0, 0.9), 32)


def scene_lamp():
    lamp_mesh()
    camera((0, -30, 9.5), (0, 0, 3.4), 118)
    w, h = int(800 * max(Q, .5)), int(960 * max(Q, .5))
    studio((0.30, 0.02, 0.09), (1.0, 0.62, 0.42), 0.34)
    a = card((-9, -4, 9), (3, 9), 1500, (1, 0.86, 0.74), (0, 0, 3)); c = card((9, 3, 7), (1.4, 9), 900, (0.95, 0.35, 0.48), (0, 0, 3))
    shoot('lamp_off.png', w, h)
    for z, e, r in ((7.0, 520, 0.35), (8.2, 380, 0.5)):
        d = bpy.data.lights.new('fl', 'POINT'); d.energy = e; d.color = (1, 0.50, 0.13); d.shadow_soft_size = r
        o = bpy.data.objects.new('fl', d); S.collection.objects.link(o); o.location = (0, 0, z)
    card((0, -11, 7), (6, 3), 1500, (1, 0.52, 0.16), (0, 0, 3))
    shoot('lamp_on.png', w, h)


if __name__ == '__main__' and 'scene_' + SCENE in globals():
    globals()['scene_' + SCENE]()
