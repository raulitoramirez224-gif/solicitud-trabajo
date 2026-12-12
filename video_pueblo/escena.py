import bpy, math, sys

SHOT = 144  # 6 s a 24 fps
NSHOTS = 8
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ENGINE = "CYCLES"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, SHOT * NSHOTS
sc.render.fps = 24
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.engine = ENGINE
if ENGINE == "CYCLES":
    sc.cycles.samples = 10
    sc.cycles.max_bounces = 2
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = False
    sc.cycles.device = "CPU"
sc.view_settings.view_transform = "Standard"

def S(n):  # inicio de plano n (1..8)
    return (n - 1) * SHOT + 1

# ---------- materiales ----------
_mats = {}
def mat(rgb, emit=0.0):
    k = (rgb, emit)
    if k in _mats:
        return _mats[k]
    m = bpy.data.materials.new(str(k))
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.6
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    _mats[k] = m
    return m

def box(name, size, loc, rgb, parent=None, emit=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    o.data.materials.append(mat(rgb, emit))
    if parent:
        o.parent = parent
    return o

# ---------- mundo ----------
w = bpy.data.worlds.new("w"); sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.75, 1.0, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8

bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(10), math.radians(30)))
bpy.context.object.data.energy = 4

box("suelo", (200, 200, 1), (0, 0, -0.5), (0.25, 0.7, 0.25))
box("camino", (4, 120, 1.02), (0, 10, -0.5), (0.75, 0.65, 0.45))

def casa(x, y, rgb, roof):
    box("casa", (5, 5, 4), (x, y, 2), rgb)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.2, depth=2.5, location=(x, y, 5.25), rotation=(0, 0, math.radians(45)))
    r = bpy.context.object; r.data.materials.append(mat(roof))
    box("puerta", (1.2, 0.1, 2), (x, y - 2.5, 1), (0.35, 0.2, 0.1))
    box("ventana", (1, 0.1, 1), (x + 1.5, y - 2.5, 2.6), (0.6, 0.85, 1))

cols = [(0.9, 0.4, 0.4), (0.95, 0.85, 0.4), (0.5, 0.6, 0.95), (0.95, 0.6, 0.85), (0.9, 0.55, 0.25)]
for i, y in enumerate(range(10, 60, 10)):
    casa(-7, y, cols[i % 5], (0.6, 0.15, 0.1))
    casa(7, y + 5, cols[(i + 2) % 5], (0.2, 0.3, 0.6))
for i in range(-30, 80, 6):
    box("arbol_t", (0.8, 0.8, 2), (-16, i, 1), (0.45, 0.3, 0.15))
    box("arbol_h", (3, 3, 3), (-16, i, 3.3), (0.15, 0.55, 0.2))

# cartel y puerta del pueblo
box("poste1", (0.4, 0.4, 5), (-3.5, 2, 2.5), (0.45, 0.3, 0.15))
box("poste2", (0.4, 0.4, 5), (3.5, 2, 2.5), (0.45, 0.3, 0.15))
box("tabla", (7.6, 0.3, 1.6), (0, 2, 5), (0.6, 0.42, 0.22))
bpy.ops.object.text_add(location=(0, 1.8, 4.55), rotation=(math.radians(90), 0, 0))
t = bpy.context.object; t.data.body = "VILLA DUPLO"; t.data.align_x = "CENTER"
t.data.size = 1.0; t.data.extrude = 0.05; t.data.materials.append(mat((1, 0.95, 0.3), 1.0))

# sotano con maquina (zona aparte)
MX = 60
box("sotano_suelo", (20, 20, 1), (MX, 0, -0.45), (0.25, 0.25, 0.3))
box("sotano_pared", (20, 1, 10), (MX, 6, 5), (0.35, 0.33, 0.4))
box("maquina", (4, 3, 5), (MX, 3, 2.5), (0.55, 0.55, 0.6))
box("pantalla", (2.6, 0.1, 1.4), (MX, 1.45, 3.6), (0.2, 1, 0.4), emit=2)
boton = box("boton", (0.8, 0.4, 0.8), (MX, 1.4, 1.8), (1, 0.1, 0.1), emit=3)
bpy.ops.object.text_add(location=(MX, 1.4, 5.3), rotation=(math.radians(90), 0, 0))
t = bpy.context.object; t.data.body = "COPIADORA 3000"; t.data.align_x = "CENTER"
t.data.size = 0.55; t.data.materials.append(mat((1, 1, 1), 1.5))
bpy.ops.object.light_add(type="POINT", location=(MX, -2, 6)); bpy.context.object.data.energy = 800

# ---------- personajes de bloques ----------
SKIN = (1.0, 0.82, 0.2)
def muneco(name, shirt, pants, hat=None, s=1.0, perro=False):
    bpy.ops.object.empty_add(location=(0, 0, 0)); root = bpy.context.object; root.name = name
    root.scale = (s, s, s)
    if perro:
        box(name + "_c", (0.9, 1.6, 0.8), (0, 0, 0.9), shirt, root)
        box(name + "_h", (0.8, 0.8, 0.8), (0, -1, 1.4), shirt, root)
        box(name + "_n", (0.3, 0.3, 0.3), (0, -1.45, 1.35), (0, 0, 0), root)
        legs = []
        for x, y in [(-0.3, -0.6), (0.3, -0.6), (-0.3, 0.6), (0.3, 0.6)]:
            bpy.ops.object.empty_add(location=(x, y, 0.6)); p = bpy.context.object; p.parent = root
            box(name + "_l", (0.25, 0.25, 0.6), (0, 0, -0.3), pants, p); legs.append(p)
        return dict(root=root, legs=legs, arms=[], head=None)
    box(name + "_t", (1.6, 0.8, 1.6), (0, 0, 2.8), shirt, root)
    bpy.ops.object.empty_add(location=(0, 0, 3.6)); head = bpy.context.object; head.parent = root
    box(name + "_h", (1.1, 1.1, 1.1), (0, 0, 0.55), SKIN, head)
    box(name + "_e1", (0.15, 0.05, 0.25), (-0.22, -0.56, 0.65), (0, 0, 0), head)
    box(name + "_e2", (0.15, 0.05, 0.25), (0.22, -0.56, 0.65), (0, 0, 0), head)
    box(name + "_m", (0.5, 0.05, 0.1), (0, -0.56, 0.3), (0.1, 0.05, 0.05), head)
    if hat:
        box(name + "_g", (1.2, 1.2, 0.35), (0, 0, 1.2), hat, head)
        box(name + "_v", (1.2, 0.6, 0.12), (0, -0.8, 1.06), hat, head)
    arms, legs = [], []
    for x in (-1.1, 1.1):
        bpy.ops.object.empty_add(location=(x, 0, 3.5)); p = bpy.context.object; p.parent = root
        box(name + "_a", (0.6, 0.6, 1.6), (0, 0, -0.8), shirt, p)
        box(name + "_hand", (0.6, 0.6, 0.3), (0, 0, -1.75), SKIN, p); arms.append(p)
    for x in (-0.4, 0.4):
        bpy.ops.object.empty_add(location=(x, 0, 2.0)); p = bpy.context.object; p.parent = root
        box(name + "_p", (0.75, 0.75, 2.0), (0, 0, -1.0), pants, p); legs.append(p)
    return dict(root=root, legs=legs, arms=arms, head=head)

def visible(c, f0, f1):
    """visible solo de f0 a f1 (incl.)"""
    objs = [c["root"]] + list(c["root"].children_recursive)
    for o in objs:
        for f, v in ((1, True), (f0, False), (f1 + 1, True)):
            o.hide_render = v; o.hide_viewport = v
            o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        for fc in (o.animation_data.action.fcurves if o.animation_data else []):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"

def pos(c, f, loc, rz=None):
    r = c["root"]; r.location = loc; r.keyframe_insert("location", frame=f)
    if rz is not None:
        r.rotation_euler = (0, 0, math.radians(rz)); r.keyframe_insert("rotation_euler", frame=f)

def andar(c, f0, f1, amp=35, per=12):
    for f in range(f0, f1 + 1, per // 2):
        sgn = 1 if ((f - f0) // (per // 2)) % 2 == 0 else -1
        for i, p in enumerate(c["legs"]):
            p.rotation_euler = (math.radians(amp * sgn * (1 if i % 2 == 0 else -1)), 0, 0); p.keyframe_insert("rotation_euler", frame=f)
        for i, p in enumerate(c["arms"]):
            p.rotation_euler = (math.radians(-amp * sgn * (1 if i % 2 == 0 else -1)), 0, 0); p.keyframe_insert("rotation_euler", frame=f)
    quieto(c, f1 + 1)

def quieto(c, f):
    for p in c["legs"] + c["arms"]:
        p.rotation_euler = (0, 0, 0); p.keyframe_insert("rotation_euler", frame=f)

def saltar(c, f, base, h=3, d=10):
    x, y, z = base
    for df, zz in ((0, z), (d // 2, z + h), (d, z)):
        c["root"].location = (x, y, zz); c["root"].keyframe_insert("location", frame=f + df)

def escala(c, f, s):
    c["root"].scale = (s, s, s); c["root"].keyframe_insert("scale", frame=f)

def cabeza(c, f, rx=0, ry=0, rz=0):
    c["head"].rotation_euler = tuple(math.radians(a) for a in (rx, ry, rz)); c["head"].keyframe_insert("rotation_euler", frame=f)

ROJO, AZUL, VAQ = (0.9, 0.1, 0.1), (0.15, 0.35, 0.85), (0.2, 0.25, 0.5)

heroe = muneco("heroe", AZUL, VAQ, hat=ROJO)
clon = muneco("clon", AZUL, VAQ, hat=ROJO)
heroe2 = muneco("heroe2", AZUL, VAQ, hat=ROJO)
pan = [muneco("pan%d" % i, (1, 1, 1), (0.3, 0.3, 0.3), hat=(1, 1, 1)) for i in range(2)]
nino = [muneco("nino%d" % i, (0.2, 0.8, 0.3), (0.5, 0.3, 0.1), s=0.7) for i in range(2)]
perro = [muneco("perro%d" % i, (0.75, 0.5, 0.25), (0.6, 0.4, 0.2), perro=True) for i in range(2)]
alc = [muneco("alc%d" % i, (0.15, 0.15, 0.15), (0.15, 0.15, 0.15), hat=(0.1, 0.1, 0.1)) for i in range(2)]
for a in alc:  # sombrero de copa
    box("copa", (0.9, 0.9, 1.2), (0, 0, 1.8), (0.1, 0.1, 0.1), a["head"])

# ---------- animacion por planos ----------
E = SHOT * NSHOTS
# Plano 1: llega al pueblo
pos(heroe, S(1), (0, -25, 0), 0); pos(heroe, S(1) + 120, (0, -2, 0), 0); andar(heroe, S(1), S(1) + 120)
cabeza(heroe, S(1) + 120, 0, 0, 0); cabeza(heroe, S(1) + 132, 0, 0, 25); cabeza(heroe, S(2) - 1, 0, 0, -25)
# Plano 2: parejas identicas pasan
pos(heroe, S(2), (2, 12, 0), 90); quieto(heroe, S(2))
cabeza(heroe, S(2), 0, 0, 0)
for k, (grp, y0) in enumerate(((pan, 16), (nino, 20), (perro, 24))):
    for j, c in enumerate(grp):
        f0 = S(2) + k * 35
        pos(c, S(2), (-10 - j * 2.2, y0 - k * 4, 0), -90); pos(c, f0, (-10 - j * 2.2, y0 - k * 4, 0), -90)
        pos(c, f0 + 70, (10 - j * 2.2, y0 - k * 4, 0), -90); andar(c, f0, f0 + 70)
        visible(c, S(2), S(3) - 1)
cabeza(heroe, S(2) + 40, 0, 0, -30); cabeza(heroe, S(2) + 80, 0, 0, 0); cabeza(heroe, S(2) + 120, 0, 0, 30)
# Plano 3: alcalde y su copia
pos(heroe, S(3), (0, 26, 0), 0); quieto(heroe, S(3)); cabeza(heroe, S(3), 0, 0, 0)
for j, a in enumerate(alc):
    x = -1.6 + j * 3.2
    for f in range(S(3), S(4), 8):
        z = 0.5 if ((f - S(3)) // 8) % 2 == 0 else 0
        pos(a, f, (x, 31, z), 180)
        a["arms"][1].rotation_euler = (math.radians(-80 if z else -30), 0, 0); a["arms"][1].keyframe_insert("rotation_euler", frame=f)
    visible(a, S(3), S(4) - 1)
cabeza(heroe, S(3) + 90, 15, 0, 0)
# Plano 4: aparece el clon
pos(heroe, S(4), (0, 30, 0), 0); quieto(heroe, S(4)); cabeza(heroe, S(4), 0, 0, 0)
pos(clon, S(4), (0, 34, 0), 180); escala(clon, S(4), 0.01); escala(clon, S(4) + 30, 1.15); escala(clon, S(4) + 40, 1.0)
cabeza(clon, S(4) + 50, 0, 20, 0); cabeza(clon, S(4) + 75, 0, -20, 0); cabeza(clon, S(4) + 100, 0, 20, 0)
cabeza(heroe, S(4) + 60, -10, 0, 0); pos(heroe, S(4) + 60, (0, 30, 0)); pos(heroe, S(4) + 80, (0, 28, 0)); andar(heroe, S(4) + 60, S(4) + 80, per=6)
# Plano 5: persecucion con saltos (en la calle)
pos(heroe, S(5), (0, 45, 0), 180); pos(clon, S(5), (0, 50, 0), 180); cabeza(clon, S(5), 0, 0, 0)
for f in range(S(5) + 1, S(6), 24):
    t = (f - S(5)) / SHOT
    saltar(heroe, f, (0, 45 - 28 * t, 0)); saltar(clon, f + 6, (0, 50 - 28 * ((f + 6 - S(5)) / SHOT), 0))
pos(heroe, S(6) - 1, (0, 17, 0)); pos(clon, S(6) - 1, (0, 22, 0))
andar(heroe, S(5), S(6) - 2, per=8); andar(clon, S(5), S(6) - 2, per=8)
# Plano 6: el heroe se queda quieto, el clon se confunde; maquina
pos(heroe, S(6), (MX - 5.5, -4, 0), 150); quieto(heroe, S(6))
pos(clon, S(6), (MX - 30, 0, 0), 0)  # fuera de cuadro
# Plano 7: pulsa el boton y las copias se convierten en cubos
pos(heroe, S(7), (MX - 0.5, -0.6, 0), 180)
heroe["arms"][1].rotation_euler = (0, 0, 0); heroe["arms"][1].keyframe_insert("rotation_euler", frame=S(7) + 10)
heroe["arms"][1].rotation_euler = (math.radians(-90), 0, 0); heroe["arms"][1].keyframe_insert("rotation_euler", frame=S(7) + 25)
boton.location = (MX, 1.4, 1.8); boton.keyframe_insert("location", frame=S(7) + 22)
boton.location = (MX, 1.55, 1.8); boton.keyframe_insert("location", frame=S(7) + 26)
# copias alrededor que explotan en cubos
copias = []
for j, c in enumerate([pan[1], nino[1], alc[1], clon]):
    pass
cubos = []
import random; random.seed(3)
for j in range(4):
    cx = MX - 6 + j * 4
    cp = muneco("copia%d" % j, AZUL, VAQ, hat=ROJO)
    pos(cp, S(7), (cx, -5, 0), 0); escala(cp, S(7) + 40, 1); escala(cp, S(7) + 52, 0.01)
    visible(cp, S(7), S(7) + 52)
    for q in range(6):
        cb = box("cubo", (0.6, 0.6, 0.6), (cx, -5, 2), random.choice(cols + [ROJO, AZUL]), emit=0.5)
        cb.scale = (0.01, 0.01, 0.01); cb.keyframe_insert("scale", frame=S(7) + 50)
        cb.keyframe_insert("location", frame=S(7) + 50)
        cb.scale = (0.6, 0.6, 0.6); cb.keyframe_insert("scale", frame=S(7) + 56)
        cb.location = (cx + random.uniform(-2.5, 2.5), -5 + random.uniform(-2.5, 2.5), random.uniform(0.3, 4)); cb.keyframe_insert("location", frame=S(7) + 70)
        cb.location.z = 0.3; cb.keyframe_insert("location", frame=S(7) + 95)
        cb.rotation_euler = (0, 0, 0); cb.keyframe_insert("rotation_euler", frame=S(7) + 50)
        cb.rotation_euler = tuple(random.uniform(0, 6) for _ in range(3)); cb.keyframe_insert("rotation_euler", frame=S(7) + 95)
        cb.hide_render = True; cb.keyframe_insert("hide_render", frame=1)
        cb.hide_render = False; cb.keyframe_insert("hide_render", frame=S(7) + 50)
        cb.hide_render = True; cb.keyframe_insert("hide_render", frame=S(8))
        for fc in cb.animation_data.action.fcurves:
            if fc.data_path == "hide_render":
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"
pos(heroe, S(7) + 100, (MX - 0.5, -0.6, 0), 0); saltar(heroe, S(7) + 105, (MX - 0.5, -0.6, 0), h=2)
# Plano 8: giro final, entra otro heroe
pos(heroe, S(8), (1.5, 5, 0), 180); quieto(heroe, S(8)); cabeza(heroe, S(8), 0, 0, 0)
pos(heroe2, S(8), (0, -30, 0), 0); pos(heroe2, S(8) + 100, (0, -1, 0), 0); andar(heroe2, S(8), S(8) + 100)
visible(heroe2, S(8), E)
cabeza(heroe, S(8) + 70, 0, 0, 0); cabeza(heroe, S(8) + 85, -15, 0, 0)
pos(heroe, S(8) + 85, (1.5, 5, 0)); pos(heroe, S(8) + 92, (1.5, 5, 0.8)); pos(heroe, S(8) + 99, (1.5, 5, 0))
visible(clon, S(4), S(6) - 1)

# ---------- camaras ----------
def cam(n, loc, target_loc, f1=None, loc2=None, lens=35, follow=None):
    bpy.ops.object.empty_add(location=target_loc or (0, 0, 0)); tg = bpy.context.object
    if follow:
        tg.parent = follow; tg.location = (0, 0, 3)
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.data.lens = lens
    con = c.constraints.new("TRACK_TO"); con.target = tg; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    if loc2:
        c.keyframe_insert("location", frame=S(n)); c.location = loc2; c.keyframe_insert("location", frame=S(n + 1) - 1)
    m = sc.timeline_markers.new("p%d" % n, frame=S(n)); m.camera = c
    return c

cam(1, (7, -32, 5), None, follow=heroe["root"], lens=28, loc2=(5, -10, 4.5))
cam(2, (2, 4, 4), (0, 18, 2), lens=24)
cam(3, (6, 19, 6), (0, 30, 3.5), lens=28, loc2=(4, 22, 5.5))
cam(4, (7, 24, 5), (0, 32, 3), lens=28, loc2=(5, 25.5, 4.5))
cam(5, (0, 60, 9), None, follow=heroe["root"], lens=28, loc2=(0, 32, 8))
cam(6, (MX + 1, -13, 4.5), (MX - 1.5, 1, 2.5), lens=30, loc2=(MX + 0.5, -9, 4))
cam(7, (MX + 5, -12, 6), (MX, -2, 2), lens=28)
cam(8, (7, 15, 6), (0, 0, 3), lens=24, loc2=(5, 12, 5))
sc.camera = sc.timeline_markers["p1"].camera

bpy.ops.wm.save_as_mainfile(filepath="/home/user/solicitud-trabajo/video_pueblo/pueblo.blend")
