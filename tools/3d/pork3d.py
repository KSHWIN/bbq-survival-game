# 3D 試做：五花肉（全部用腳本做的基本形狀），算成透明底 PNG
#   blender.exe -b --factory-startup -P pork3d.py -- <輸出資料夾> [解析度] [樣本數] [只算哪幾張，逗號分隔]
import bpy, bmesh, math, sys, os, time
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]
RES = int(argv[1]) if len(argv) > 1 else 400
SMP = int(argv[2]) if len(argv) > 2 else 64
ONLY = set(argv[3].split(',')) if len(argv) > 3 and argv[3] else None

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection


def setin(node, name, val):
    if name in node.inputs:
        node.inputs[name].default_value = val


def bsdf_of(m):
    try:
        m.use_nodes = True
    except Exception:
        pass
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            return n
    raise RuntimeError('no principled')


def mat(name, c, rough=0.5, sss=0.0, emit=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    b = bsdf_of(m)
    setin(b, 'Base Color', (c[0], c[1], c[2], 1))
    setin(b, 'Roughness', rough)
    if sss:
        setin(b, 'Subsurface Weight', sss)
        setin(b, 'Subsurface Radius', (0.25, 0.08, 0.05))
        setin(b, 'Subsurface Scale', 0.25)
    if emit:
        setin(b, 'Emission Color', (c[0], c[1], c[2], 1))
        setin(b, 'Emission Strength', emit)
    if coat:
        setin(b, 'Coat Weight', coat)
        setin(b, 'Coat Roughness', 0.15)
    return m


def obj(name, me, parent, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), m=None):
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.parent = parent
    o.location = loc
    o.scale = scale
    o.rotation_euler = rot
    if me is not None:
        for p in me.polygons:
            p.use_smooth = True
        if m:
            me.materials.append(m)
    return o


def sphere_mesh(name, half=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
    if half:  # 只留下半球（嘴巴）
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=bm.edges[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def ell(name, parent, loc, scale, m, rot=(0, 0, 0), half=False):
    return obj(name, sphere_mesh(name, half), parent, loc, scale, rot, m)


def empty(name, parent, loc=(0, 0, 0)):
    return obj(name, None, parent, loc)


# ── 身體的材質：直條的肥 / 瘦 + 上面和兩側烤焦的邊 ──
def body_mat():
    m = bpy.data.materials.new('body')
    b = bsdf_of(m)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sep.inputs[0])
    noi = N.new('ShaderNodeTexNoise')
    noi.inputs['Scale'].default_value = 2.2
    L.new(tc.outputs['Object'], noi.inputs['Vector'])

    def math_(op, a, bv=None):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((a, bv)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def rng(v, a, bq, smooth=True):
        n = N.new('ShaderNodeMapRange')
        n.clamp = True
        if smooth:
            n.interpolation_type = 'SMOOTHSTEP'
        L.new(v, n.inputs[0])
        n.inputs[1].default_value = a
        n.inputs[2].default_value = bq
        return n.outputs[0]

    def mix(f, ca, cb):
        n = N.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        if isinstance(f, (int, float)):
            n.inputs[0].default_value = f
        else:
            L.new(f, n.inputs[0])
        for i, c in ((6, ca), (7, cb)):
            if isinstance(c, tuple):
                n.inputs[i].default_value = (c[0], c[1], c[2], 1)
            else:
                L.new(c, n.inputs[i])
        return n.outputs[2]

    x, z = sep.outputs[0], sep.outputs[2]
    noi2 = N.new('ShaderNodeTexNoise')            # fine noise: char speckles / ragged crust edge
    noi2.inputs['Scale'].default_value = 13.0
    L.new(tc.outputs['Object'], noi2.inputs['Vector'])
    noi3 = N.new('ShaderNodeTexNoise')            # very fine: surface grain (bump only)
    noi3.inputs['Scale'].default_value = 30.0
    L.new(tc.outputs['Object'], noi3.inputs['Vector'])
    zc = math_('ADD', z, math_('MULTIPLY', math_('SUBTRACT', noi.outputs[0], 0.5), 0.16))
    xc = math_('ADD', math_('ABSOLUTE', x), math_('MULTIPLY', math_('SUBTRACT', noi2.outputs[0], 0.5), 0.07))
    wob = math_('MULTIPLY', math_('SUBTRACT', noi.outputs[0], 0.5), 0.16)
    v = math_('ADD', math_('ADD', x, math_('MULTIPLY', z, 0.10)), wob)
    s = math_('SINE', math_('MULTIPLY', v, 2 * math.pi * 3.1))
    fat = rng(s, 0.18, 0.50)                      # 0 = 瘦肉、1 = 肥肉
    meat = mix(rng(noi.outputs[0], 0.35, 0.7), (0.80, 0.15, 0.12), (0.62, 0.09, 0.08))
    base = mix(fat, meat, (0.98, 0.76, 0.62))
    # 烤焦：上緣、下緣、左右兩側
    top = rng(zc, 0.50, 0.66)
    bot = math_('MULTIPLY', rng(math_('MULTIPLY', zc, -1), 0.58, 0.72), 0.8)
    side = rng(xc, 0.37, 0.46)
    cr = math_('MAXIMUM', math_('MAXIMUM', top, bot), side)
    cr = math_('MULTIPLY', cr, math_('ADD', 0.72, math_('MULTIPLY', noi.outputs[0], 0.5)))
    crust = mix(rng(noi.outputs[0], 0.3, 0.75), (0.50, 0.17, 0.04), (0.27, 0.08, 0.02))
    char = math_('MULTIPLY', rng(noi2.outputs[0], 0.60, 0.74), 0.6)
    crust = mix(char, crust, (0.09, 0.03, 0.012))
    out = mix(cr, base, crust)
    L.new(out, b.inputs['Base Color'])
    # roughness: fat is glossy, meat medium, crust dry
    rough = math_('ADD', math_('SUBTRACT', 0.46, math_('MULTIPLY', fat, 0.16)), math_('MULTIPLY', cr, 0.30))
    L.new(rough, b.inputs['Roughness'])
    # bump: grainy crust, fat stripes slightly raised
    grain = math_('ADD', math_('MULTIPLY', noi3.outputs[0], 0.6), math_('MULTIPLY', noi2.outputs[0], 0.9))
    hgt = math_('ADD', math_('ADD', math_('MULTIPLY', grain, cr), math_('MULTIPLY', fat, 0.22)), math_('MULTIPLY', noi3.outputs[0], 0.08))
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.36
    bp.inputs['Distance'].default_value = 0.06
    L.new(hgt, bp.inputs['Height'])
    L.new(bp.outputs['Normal'], b.inputs['Normal'])
    setin(b, 'Subsurface Weight', 0.12)
    setin(b, 'Subsurface Radius', (0.3, 0.1, 0.06))
    setin(b, 'Subsurface Scale', 0.2)
    setin(b, 'Coat Weight', 0.12)
    setin(b, 'Coat Roughness', 0.3)
    return m


M_EYE = mat('eye', (0.05, 0.022, 0.02), 0.12, coat=1)
M_HI = mat('hi', (1, 1, 1), 0.3, emit=1.6)
M_MOUTH = mat('mouth', (0.42, 0.05, 0.06), 0.5)
M_TONGUE = mat('tongue', (1.0, 0.45, 0.45), 0.5)
M_BLUSH = mat('blush', (1.0, 0.50, 0.48), 1.0)
M_ARM = mat('arm', (0.93, 0.50, 0.38), 0.5, sss=0.15)
M_LEG = mat('leg', (0.62, 0.24, 0.16), 0.5, sss=0.1)
M_BODY = body_mat()

# ── 骨架：dir（轉身）→ lean（前傾 / 後仰）→ 各部位 ──
E_DIR = empty('dir', None)
E_LEAN = empty('lean', E_DIR, (0, 0, 0.06))
BW, BD, BH = 0.50, 0.33, 0.74     # 身體半寬 / 半厚 / 半高
BZ = 0.95

# v2: rounded box built by hand (thicker; wavy left / right / top / bottom edges like a slice of pork; the front stays flat for the face)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=2.0)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=30, use_grid_fill=True)
RB = 0.17
for v in bm.verts:
    p = Vector((v.co.x * BW, v.co.y * BD, v.co.z * BH))
    q = Vector((max(-BW + RB, min(BW - RB, p.x)), max(-BD + RB, min(BD - RB, p.y)), max(-BH + RB, min(BH - RB, p.z))))
    d = p - q
    if d.length > 1e-9:
        p = q + d.normalized() * RB
    p.x *= 1 - 0.05 * (p.z / BH)
    sgx, sgz = (1 if p.x > 0 else -1), (1 if p.z > 0 else -1)
    p.x += sgx * (abs(p.x) / BW) ** 3 * 0.032 * math.sin(p.z * 7.5 + (0.8 if sgx > 0 else 2.6))
    p.z += sgz * (abs(p.z) / BH) ** 4 * 0.026 * math.sin(p.x * 9.0 + (1.0 if sgz > 0 else 3.0))
    v.co = p
me = bpy.data.meshes.new('body')
bm.to_mesh(me)
bm.free()
BODY = obj('body', me, E_LEAN, (0, 0, BZ), m=M_BODY)

FY = -BD - 0.005   # 臉貼在正面（-Y）
FACE = {'normal': [], 'hit': [], 'happy': []}
RY = math.radians
for sx in (-1, 1):
    ex = 0.20 * sx
    FACE['normal'] += [
        ell('eye', E_LEAN, (ex, FY + 0.01, BZ + 0.09), (0.112, 0.04, 0.132), M_EYE),
        ell('hi1', E_LEAN, (ex - 0.035, FY - 0.028, BZ + 0.145), (0.038, 0.014, 0.038), M_HI),
        ell('hi2', E_LEAN, (ex + 0.04, FY - 0.028, BZ + 0.04), (0.019, 0.010, 0.019), M_HI)]
    # hit: > <  (tips point at the nose)
    FACE['hit'] += [
        ell('hitA', E_LEAN, (ex, FY, BZ + 0.09 + 0.048), (0.105, 0.022, 0.030), M_EYE, rot=(0, RY(-29 * sx), 0)),
        ell('hitB', E_LEAN, (ex, FY, BZ + 0.09 - 0.048), (0.105, 0.022, 0.030), M_EYE, rot=(0, RY(29 * sx), 0))]
    # happy: ^ ^
    FACE['happy'] += [
        ell('hapA', E_LEAN, (ex - 0.048, FY, BZ + 0.10), (0.082, 0.022, 0.030), M_EYE, rot=(0, RY(-40), 0)),
        ell('hapB', E_LEAN, (ex + 0.048, FY, BZ + 0.10), (0.082, 0.022, 0.030), M_EYE, rot=(0, RY(40), 0))]
    ell('blush', E_LEAN, (0.34 * sx, FY + 0.012, BZ - 0.06), (0.075, 0.016, 0.045), M_BLUSH)
    ell('leg', E_LEAN, (0.21 * sx, 0, 0.18), (0.085, 0.085, 0.15), M_LEG)
    ell('foot', E_LEAN, (0.21 * sx, -0.045, 0.03), (0.12, 0.16, 0.075), M_LEG)
FACE['normal'] += [
    ell('mouth', E_LEAN, (0, FY + 0.012, BZ - 0.05), (0.115, 0.03, 0.125), M_MOUTH, half=True),
    ell('tongue', E_LEAN, (0, FY - 0.004, BZ - 0.135), (0.065, 0.016, 0.035), M_TONGUE)]
FACE['hit'] += [ell('mouthO', E_LEAN, (0, FY + 0.012, BZ - 0.13), (0.085, 0.03, 0.105), M_MOUTH),
                ell('tongueO', E_LEAN, (0, FY - 0.006, BZ - 0.185), (0.05, 0.014, 0.035), M_TONGUE)]
FACE['happy'] += [ell('mouthH', E_LEAN, (0, FY + 0.012, BZ - 0.03), (0.165, 0.03, 0.175), M_MOUTH, half=True),
                  ell('tongueH', E_LEAN, (0, FY - 0.004, BZ - 0.15), (0.09, 0.016, 0.045), M_TONGUE)]

SH = {}
for sx in (-1, 1):
    s = empty('sh', E_LEAN, (0.46 * sx, 0, BZ + 0.02))
    ell('arm', s, (0.17 * sx, 0, 0), (0.19, 0.068, 0.068), M_ARM)
    ell('hand', s, (0.36 * sx, 0, 0), (0.092, 0.085, 0.092), M_ARM)
    ell('thumb', s, (0.37 * sx, 0, 0.085), (0.04, 0.04, 0.05), M_ARM)
    SH[sx] = s


def pose(d8=0, lean=0, up=40, fwd=0, sq=1.0, tilt=0, yaw=None, face='normal'):
    """d8：面向（0 = 面對鏡頭，每格 45°）；lean：前傾角度；up：手舉高；fwd：手往前伸；sq：拉長 / 壓扁"""
    E_DIR.rotation_euler = (0, 0, math.radians(d8 * 45 if yaw is None else yaw))
    E_LEAN.rotation_euler = (math.radians(lean), math.radians(tilt), 0)
    for k, objs in FACE.items():
        for o in objs:
            o.hide_render = (k != face)
    E_LEAN.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
    for sx in (-1, 1):
        SH[sx].rotation_euler = (0, math.radians(-up * sx), math.radians(-fwd * sx))


# ── 燈光 / 鏡頭 / 算圖設定 ──
w = bpy.data.worlds.new('w')
scene.world = w
try:
    w.use_nodes = True
except Exception:
    pass
for n in w.node_tree.nodes:
    if n.type == 'BACKGROUND':
        n.inputs[0].default_value = (1.0, 0.96, 0.92, 1)
        n.inputs[1].default_value = 0.42


def sun(name, energy, rot, c=(1, 1, 1), angle=20):
    l = bpy.data.lights.new(name, 'SUN')
    l.energy = energy
    l.color = c
    l.angle = math.radians(angle)
    o = bpy.data.objects.new(name, l)
    col.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o


sun('key', 2.5, (52, 0, -32), (1.0, 0.97, 0.92))       # 左前上
sun('rim', 2.2, (-62, 0, 160), (1.0, 0.85, 0.65), 10)  # 後面的暖色輪廓光（深色烤盤上才跳得出來）

cam_d = bpy.data.cameras.new('cam')
cam_d.type = 'ORTHO'
cam_d.ortho_scale = 2.75
cam = bpy.data.objects.new('cam', cam_d)
col.objects.link(cam)
ELEV = math.radians(20)        # 稍微從上面往下看（跟烤盤的視角比較合）
tgt = Vector((0, 0, 0.98))
cam.location = tgt + Vector((0, -8 * math.cos(ELEV), 8 * math.sin(ELEV)))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

r = scene.render
r.engine = 'CYCLES'
scene.cycles.samples = SMP
scene.cycles.use_denoising = True
r.film_transparent = True
r.resolution_x = r.resolution_y = RES
r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
try:
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
except Exception as e:
    print('VIEW_SETTINGS', e)

SHOTS = [('d%d' % k, dict(d8=k)) for k in range(8)]
SHOTS += [
    ('push', dict(d8=7, lean=20, up=8, fwd=78, sq=0.97)),
    ('push_side', dict(d8=6, lean=22, up=8, fwd=78, sq=0.97)),
    ('hit', dict(d8=1, lean=-24, up=72, sq=1.04, tilt=6, face='hit')),
    ('cheer', dict(d8=0, up=74, sq=1.07, face='happy')),
    ('squash', dict(d8=0, up=10, sq=0.80)),
]
# game frames: push pose in 8 directions (the game already leans the sprite while dashing -> small lean here)
# game yaw: a thin slab seen exactly side-on is a stick -> left / right are 3/4 views (60 deg), up-diagonals 3/4 back
GYAW = [0, 32, 60, 128, 180, 232, 300, 328]
SHOTS += [('g%d' % k, dict(yaw=GYAW[k])) for k in range(8)]
SHOTS += [('p%d' % k, dict(yaw=GYAW[k], lean=8, up=8, fwd=78, sq=1.0)) for k in range(8)]
SHOTS += [('h%d' % k, dict(yaw=GYAW[k], lean=-12, up=48, fwd=28, sq=1.03, face='hit')) for k in range(8)]      # knocked / falling / almost cooked
SHOTS += [('c%d' % k, dict(yaw=GYAW[k], up=58, fwd=12, sq=1.05, face='happy')) for k in range(8)]               # just landed a hit
t0 = time.time()
n = 0
for name, kw in SHOTS:
    if ONLY and name not in ONLY:
        continue
    pose(**kw)
    r.filepath = os.path.join(OUT, 'pork_' + name + '.png')
    bpy.ops.render.render(write_still=True)
    n += 1
print('B3D_DONE %d shots %.1fs' % (n, time.time() - t0))
