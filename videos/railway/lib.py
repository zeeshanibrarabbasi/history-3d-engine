import bpy, numpy as np, math, random
from mathutils import Vector, Euler
R = np.random.default_rng(7)
G = 0.7175            # half gauge
RAIL_H = 0.17

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- value noise -------------------------------------------------
_P = R.random((256, 256))
def vnoise(x, y):
    xi = np.floor(x).astype(int); yi = np.floor(y).astype(int); fx = x - xi; fy = y - yi
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    g = lambda a, b: _P[a & 255, b & 255]
    return (g(xi, yi) * (1 - fx) + g(xi + 1, yi) * fx) * (1 - fy) + (g(xi, yi + 1) * (1 - fx) + g(xi + 1, yi + 1) * fx) * fy
def fbm(x, y, o=4):
    s = 0; a = .5
    for i in range(o):
        s = s + a * vnoise(x * 2 ** i + 17 * i, y * 2 ** i + 5 * i); a *= .5
    return s

# ---------- mesh helpers ------------------------------------------------
def mesh(name, v, f, mat=None, smooth=True, parent=None, col=None):
    v = np.asarray(v, np.float32); me = bpy.data.meshes.new(name)
    if isinstance(f, np.ndarray):
        n, k = f.shape
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        me.loops.add(n * k); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32))
        me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32))
        me.update(calc_edges=True)
    else:
        me.from_pydata(v.tolist(), [], f); me.update()
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), bool(smooth)))
    if col is not None:
        a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
        c = np.ones((len(v), 4), np.float32); c[:, :3] = col if np.ndim(col) == 2 else np.repeat(np.asarray(col)[:, None], 3, 1)
        a.data.foreach_set('color', c.ravel())
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if parent: o.parent = parent
    return o
def setv(o, v):
    o.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); o.data.update()
def grid_faces(nu, nv, cu=False):
    a = np.arange(nu * nv).reshape(nu, nv)
    if cu: a = np.concatenate([a, a[:, :1]], 1)
    return np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
def bevel(o, w=.02, s=2):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = s; m.limit_method = 'ANGLE'
    return o
CUBE_F = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
CUBE_V = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
def box(c, s, mat, parent=None, b=.02, rot=None):
    o = mesh('box', CUBE_V * np.array(s), CUBE_F, mat, False, parent); o.location = c
    if rot: o.rotation_euler = rot
    if b: bevel(o, b)
    return o
def lathe(prof, n=32, axis='y'):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); p = np.asarray(prof, float)     # (axial, radius)
    v = np.stack([np.outer(p[:, 1], np.cos(a)), np.repeat(p[:, :1], n, 1), np.outer(p[:, 1], np.sin(a))], -1)
    if axis == 'x': v = v[..., [1, 0, 2]]
    if axis == 'z': v = v[..., [0, 2, 1]]
    return v.reshape(-1, 3), grid_faces(len(p), n, True)
def cyl(c, r, l, axis, mat, parent=None, n=24, e=.01):
    v, f = lathe([(-l / 2, 0), (-l / 2, r - e), (-l / 2 + e, r), (l / 2 - e, r), (l / 2, r - e), (l / 2, 0)], n, axis)
    o = mesh('cyl', v, f, mat, True, parent); o.location = c
    return o

# ---------- materials ---------------------------------------------------
class M:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.n = s.t.nodes; s.b = s.n.get('Principled BSDF')
        if s.b is None:
            s.n.clear(); s.b = s.n.new('ShaderNodeBsdfPrincipled'); o = s.n.new('ShaderNodeOutputMaterial'); s.l(s.b.outputs[0], o.inputs[0])
    def l(s, a, b): s.t.links.new(a, b)
    def inp(s, node, i, v):
        if hasattr(v, 'is_output'): s.l(v, node.inputs[i])
        elif v is not None: node.inputs[i].default_value = v
    def math(s, op, a, b=None, c=None):
        n = s.n.new('ShaderNodeMath'); n.operation = op; s.inp(n, 0, a); s.inp(n, 1, b)
        if c is not None: s.inp(n, 2, c)
        return n.outputs[0]
    def pos(s, kind='Object'): return s.n.new('ShaderNodeTexCoord').outputs[kind]
    def geo(s): return s.n.new('ShaderNodeNewGeometry')
    def xyz(s, v): n = s.n.new('ShaderNodeSeparateXYZ'); s.l(v, n.inputs[0]); return n.outputs
    def noise(s, sc, d=4, vec=None, stretch=None, rough=.55):
        n = s.n.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = rough
        v = vec or s.geo().outputs['Position']
        if stretch:
            mp = s.n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; s.l(v, mp.inputs[0]); v = mp.outputs[0]
        s.l(v, n.inputs['Vector']); return n.outputs[0]
    def ramp(s, f, stops, const=False):
        n = s.n.new('ShaderNodeValToRGB'); s.l(f, n.inputs[0]); e = n.color_ramp.elements
        if const: n.color_ramp.interpolation = 'CONSTANT'
        while len(e) < len(stops): e.new(.5)
        for i, (p, c) in enumerate(stops):
            e[i].position = p; e[i].color = (*c, 1) if len(c) == 3 else c
        return n.outputs[0]
    def mix(s, f, a, b):
        n = s.n.new('ShaderNodeMix'); n.data_type = 'RGBA'; s.inp(n, 0, f)
        s.inp(n, 6, a if hasattr(a, 'is_output') else (*a, 1)); s.inp(n, 7, b if hasattr(b, 'is_output') else (*b, 1)); return n.outputs[2]
    def bump(s, h, st=.3, d=.02):
        n = s.n.new('ShaderNodeBump'); n.inputs['Strength'].default_value = st; n.inputs['Distance'].default_value = d; s.l(h, n.inputs['Height']); s.l(n.outputs[0], s.b.inputs['Normal'])
    def attr(s, name='col'):
        n = s.n.new('ShaderNodeAttribute'); n.attribute_name = name; return n
    def set(s, col=None, rough=None, metal=None, spec=None, emis=None, est=None, coat=None):
        for k, v in (('Base Color', col), ('Roughness', rough), ('Metallic', metal), ('Specular IOR Level', spec), ('Emission Color', emis), ('Emission Strength', est), ('Coat Weight', coat)):
            if v is None: continue
            if isinstance(v, tuple) and len(v) == 3: v = (*v, 1)
            s.inp(s.b, k, v)
        return s.m

def simple(name, col, r=.5, m=0., e=None, es=0., coat=None):
    return M(name).set(col, r, m, None, e, es if e else None, coat)

def mat_ground(wet=0., grass=True, dry=0.):
    k = M('ground'); p = k.geo().outputs['Position']; x = k.xyz(p); at = k.attr('col'); mud = k.xyz(at.outputs['Color'])[0]
    n = k.noise(1.7, 6); n2 = k.noise(14, 5)
    dirt = k.ramp(n2, [(.3, (.045, .026, .014)), (.55, (.10, .062, .035)), (.75, (.17, .115, .07))]) if not dry else k.ramp(n2, [(.3, (.16, .105, .06)), (.6, (.30, .21, .13)), (.8, (.40, .30, .19))])
    if wet: dirt = k.ramp(n2, [(.3, (.028, .017, .010)), (.6, (.06, .037, .022)), (.8, (.10, .066, .042))])
    gr = k.ramp(n, [(.3, (.035, .06, .012)), (.55, (.075, .11, .022)), (.75, (.13, .14, .035))]) if not dry else k.ramp(n, [(.3, (.13, .12, .03)), (.6, (.25, .21, .07)), (.8, (.34, .27, .11))])
    col = k.mix(mud, gr, dirt)
    pud = k.ramp(k.noise(.9, 3), [(.60 - .09 * wet, (0, 0, 0)), (.645 - .09 * wet, (1, 1, 1))])
    if wet:
        w = k.math('MULTIPLY', pud, mud); r = k.math('SUBTRACT', .62, k.math('MULTIPLY', w, .58)); k.set(col, r, 0, .5)
        h = k.math('MULTIPLY', n2, k.math('SUBTRACT', 1., k.math('MULTIPLY', w, .97))); k.bump(h, .7, .05)
    else:
        k.set(col, .88, 0, .25); k.bump(n2, .7, .05)
    return k.m
def mat_rock(kind='sharp', dry=False):
    k = M('rock_' + kind); a = k.attr('col').outputs['Color']; n = k.noise(22, 5)
    v = k.math('MULTIPLY_ADD', n, .7, k.math('MULTIPLY', a, .55))
    if kind == 'sharp': c = k.ramp(v, [(.25, (.075, .058, .045)), (.5, (.21, .175, .145)), (.7, (.36, .31, .26)), (.88, (.52, .46, .39))])
    else: c = k.ramp(v, [(.25, (.10, .062, .038)), (.45, (.24, .165, .105)), (.62, (.36, .28, .20)), (.75, (.17, .15, .14)), (.9, (.44, .37, .29))])
    k.set(c, .82 if kind == 'sharp' else .42, 0, .4); k.bump(n, .5 if kind == 'sharp' else .12, .012); return k.m
def mat_wood():
    k = M('wood'); p = k.pos('Object'); n = k.noise(3, 6, p, (6, .55, 6)); n2 = k.noise(9, 4, p, (9, .5, 9))
    c = k.ramp(n, [(.28, (.045, .024, .012)), (.5, (.15, .085, .045)), (.72, (.27, .17, .10))]); k.set(c, .78, 0, .3); k.bump(n2, .8, .02); return k.m
def mat_rail(hot=0.):
    k = M('rail'); g = k.geo(); nz = k.xyz(g.outputs['Normal'])[2]; z = k.xyz(k.pos('Object'))[2]; n = k.noise(9, 5)
    top = k.math('MULTIPLY', k.math('GREATER_THAN', nz, .75), k.math('GREATER_THAN', k.attr('col').outputs['Fac'], .5))
    rust = k.ramp(n, [(.3, (.09, .032, .013)), (.55, (.21, .085, .036)), (.75, (.33, .16, .08))])
    k.set(k.mix(top, rust, (.62, .60, .58)), k.math('SUBTRACT', .75, k.math('MULTIPLY', top, .53)), top); k.bump(n, .25, .006)
    if hot:
        s = k.attr('heat').outputs['Fac']; k.inp(k.b, 'Emission Color', (1., .17, .03, 1)); k.l(k.math('MULTIPLY', s, hot), k.b.inputs['Emission Strength'])
    return k.m
def mat_leaf(dry=False, tree=False):
    k = M('leaf'); a = k.attr('col').outputs['Color']
    st = [(.0, (.02, .045, .008)), (.5, (.07, .125, .02)), (1., (.18, .21, .05))] if not dry else [(.0, (.11, .10, .025)), (.5, (.27, .21, .06)), (1., (.46, .36, .15))]
    if tree: st = [(.0, (.010, .022, .006)), (.45, (.05, .085, .018)), (1., (.20, .21, .05))]
    k.set(k.ramp(a, st), .7, 0, .25)
    
    return k.m
def mat_body():
    k = M('body'); p = k.pos('Object'); x = k.xyz(p); ax = k.math('ABSOLUTE', x[0])
    e = k.math('SMOOTH_MIN', 1., k.math('MAXIMUM', 0., k.math('DIVIDE', k.math('SUBTRACT', ax, 5.2), 2.3)), .2); e2 = k.math('MULTIPLY', e, e)
    band = k.math('SUBTRACT', 1.98, k.math('MULTIPLY', e2, .42)); d = k.math('ABSOLUTE', k.math('SUBTRACT', x[2], band))
    red = (.40, .028, .012); cream = (.80, .62, .36)
    c = k.mix(k.math('LESS_THAN', d, .19), red, cream); c = k.mix(k.math('MULTIPLY', k.math('LESS_THAN', d, .235), k.math('GREATER_THAN', d, .205)), c, cream)
    c = k.mix(k.math('GREATER_THAN', x[2], 3.42), c, (.10, .10, .105))
    n = k.noise(2.2, 7, p, (1, 1, .35)); low = k.math('SUBTRACT', 1.75, x[2]); dirt = k.math('MULTIPLY', k.ramp(n, [(.38, (0, 0, 0)), (.75, (1, 1, 1))]), k.math('MINIMUM', 1., k.math('MAXIMUM', .16, k.math('MULTIPLY', low, 1.0))))
    c = k.mix(dirt, c, (.085, .055, .035)); chips = k.ramp(k.noise(11, 8, p, None, .7), [(.70, (0, 0, 0)), (.715, (1, 1, 1))]); c = k.mix(chips, c, (.16, .07, .035))
    k.set(c, k.math('MULTIPLY_ADD', dirt, .5, .26), 0, .5, coat=.25); k.bump(n, .06, .02); return k.m

# ---------- parts -------------------------------------------------------
def rails(L=80, mat=None, step=.12, x0=None):
    pr = np.array([(-.068, 0), (.068, 0), (.068, .014), (.013, .034), (.0095, .118), (.034, .136), (.036, .160), (.028, .170), (-.028, .170), (-.036, .160), (-.034, .136), (-.0095, .118), (-.013, .034), (-.068, .014)])
    x0 = -L / 2 if x0 is None else x0
    xs = np.arange(x0, x0 + L, step); out = []
    for s in (-1, 1):
        v = np.stack([np.repeat(xs[:, None], len(pr), 1), np.tile(pr[:, 0], (len(xs), 1)) + s * G, np.tile(pr[:, 1], (len(xs), 1))], -1)
        c = np.tile((pr[:, 1] > .155).astype(float), len(xs))
        o = mesh('rail', v.reshape(-1, 3), grid_faces(len(xs), len(pr), True), mat, False, None, c); o['n'] = len(xs); out.append((o, v.copy()))
    return xs, out

def rock_base(n, sharp, sub=2):
    import bmesh; out = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.); v = np.array([q.co[:] for q in bm.verts]); f = np.array([[q.index for q in p.verts] for p in bm.faces]); bm.free()
        sc = R.uniform(.72, 1.15, 3);
        if sharp:
            for _ in range(11):
                d = R.normal(size=3); d /= np.linalg.norm(d); h = R.uniform(.50, .80); t = v @ d; v = v - np.outer(np.maximum(t - h, 0), d)
        else:
            sc = np.array([1.1, .92, .72]) * R.uniform(.9, 1.1, 3); v = v * (1 + .08 * np.sin(v @ R.normal(size=3) * 2.)[:, None])
        out.append((v * sc, f))
    return out
def eul(a):
    cx, cy, cz = np.cos(a.T); sx, sy, sz = np.sin(a.T)
    m = np.empty((len(a), 3, 3)); m[:, 0] = np.stack([cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz], -1); m[:, 1] = np.stack([cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz], -1); m[:, 2] = np.stack([-sy, sx * cy, cx * cy], -1); return m
class Stones:
    def __init__(s, n, sharp, mat, r=(.03, .055), sub=2):
        s.b = rock_base(9, sharp, sub); s.n = n; s.k = np.arange(n) % 9; s.r = R.uniform(*r, n); s.rot = R.uniform(0, 6.28, (n, 3)); s.nv = len(s.b[0][0])
        s.V = np.stack([b[0] for b in s.b])[s.k] * s.r[:, None, None]; F = np.stack([b[1] for b in s.b])[s.k]; F = (F + (np.arange(n) * s.nv)[:, None, None]).reshape(-1, 3)
        c = np.repeat(R.random(n), s.nv); s.o = mesh('stones', np.zeros((n * s.nv, 3)), F, mat, not sharp, None, c)
    def put(s, pos, rot=None):
        m = eul(s.rot if rot is None else rot); setv(s.o, (np.einsum('nij,nvj->nvi', m, s.V) + pos[:, None]).reshape(-1, 3))

def bed_h(y, top=.0, half=1.75, slope=.62):
    return np.where(np.abs(y) < half, top, top - (np.abs(y) - half) * slope)

def grass(n, xr, yr, mat, zf, h=(.12, .32), keep=None, blades=7):
    p = np.stack([R.uniform(*xr, n), R.uniform(*yr, n)], 1)
    if keep is not None: p = p[keep(p[:, 0], p[:, 1])]
    n = len(p); z = zf(p[:, 0], p[:, 1]); B = blades; P = np.repeat(p, B, 0) + R.normal(0, .05, (n * B, 2)); Z = np.repeat(z, B)
    a = R.uniform(0, 6.28, n * B); H = np.repeat(R.uniform(*h, n), B) * R.uniform(.5, 1.15, n * B); lean = R.uniform(.1, .65, n * B) * H; w = R.uniform(.004, .009, n * B)
    d = np.stack([np.cos(a), np.sin(a)], 1); q = np.stack([-d[:, 1], d[:, 0]], 1); vs = []
    for t, ww in ((0, 1), (.5, .8), (1, .08)):
        for s in (-1, 1): vs.append(np.concatenate([P + d * (lean * t * t)[:, None] + q * (s * w * ww)[:, None], (Z + H * (t - .15 * t * t) - .01)[:, None]], 1))
    v = np.stack(vs, 1).reshape(-1, 3); b = np.arange(n * B)[:, None] * 6; f = np.concatenate([b + [0, 1, 3, 2], b + [2, 3, 5, 4]])
    c = np.clip(np.repeat(np.repeat(R.normal(.5, .2, n), B) + R.normal(0, .1, n * B), 6) + np.tile([-.15, -.15, 0, 0, .15, .15], n * B), 0, 1)
    return mesh('grass', v, f, mat, True, None, c)

def trees(mat, y0=26, y1=48, xr=(-90, 90), n=70, cards=1500):
    V = []; C = []
    for i in range(n):
        x = R.uniform(*xr); y = R.uniform(y0, y1); h = R.uniform(5.5, 11); m = 11; w = h * R.uniform(.26, .38)
        u = R.uniform(0, 1, m); cen = np.stack([R.normal(0, w * .45, m), R.normal(0, w * .45, m), h * (.30 + .58 * u)], 1); rad = w * (.62 - .30 * np.abs(u - .4)) * R.uniform(.7, 1.15, m)
        j = R.integers(0, m, cards); d = R.normal(size=(cards, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; rr = R.uniform(.72, 1.06, cards)
        p = cen[j] + d * (rad[j] * rr)[:, None] * [1, 1, .8]; t1 = np.cross(d + R.normal(0, .5, d.shape), R.normal(size=d.shape)); t1 /= np.linalg.norm(t1, axis=1)[:, None]; t2 = np.cross(d, t1); sz = (h * .030 * R.uniform(.6, 1.5, cards))[:, None]
        q = np.stack([p - t1 * sz, p - t2 * sz * .55, p + t1 * sz, p + t2 * sz * .55], 1) + [x, y, 0]; V.append(q.reshape(-1, 3))
        C.append(np.repeat(np.clip(.10 + .45 * (d[:, 2] * .5 + .5) * rr + .30 * p[:, 2] / h + R.normal(0, .10, cards) + R.normal(0, .04), 0, 1), 4))
        tr = np.array([[-.12, 0, -1], [.12, 0, -1], [.06, 0, h * .6], [-.06, 0, h * .6]]) * [h * .14, 1, 1] + [x, y, 0]; V.append(tr); C.append(np.zeros(4))
    V = np.concatenate(V); return mesh('trees', V, np.arange(len(V)).reshape(-1, 4), mat, False, None, np.concatenate(C))

# ---------- the train ---------------------------------------------------
LN, WD, HT, ZC, NOSE = 15.0, 2.86, 2.86, 2.42, 1.5
def _k(x):
    e = np.clip((np.abs(x) - (LN / 2 - NOSE)) / NOSE, 0, 1); return (1 - e ** 3.0) ** (1 / 3.0)
def side_y(x, z):
    k = _k(x); q = np.clip(np.abs(z - ZC) / (HT / 2 * k + 1e-6), 0, 1); return WD / 2 * k * (1 - q ** 5) ** .2
def front_x(y, z):
    k = np.clip((np.abs(y / (WD / 2)) ** 5 + np.abs((z - ZC) / (HT / 2)) ** 5) ** .2, 0, 1); return LN / 2 - NOSE + NOSE * (1 - k ** 3.0) ** (1 / 3.0)
def patch(fn, u, v, off, mat, par, corner=.0, n=14):
    U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing='ij'); P = fn(U, V);
    du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    return mesh('patch', (P + N * off).reshape(-1, 3), grid_faces(n, n), mat, True, par)

def train(lights=True):
    root = bpy.data.objects.new('train', None); bpy.context.collection.objects.link(root)
    body = bpy.data.objects.new('tbody', None); bpy.context.collection.objects.link(body); body.parent = root
    red = mat_body(); dark = simple('dark', (.022, .022, .024), .55, .3); steel = simple('steel', (.42, .40, .38), .3, 1.); glass = simple('glass', (.012, .016, .02), .06, 0, coat=1.); chrome = simple('chrome', (.72, .66, .55), .22, 1.); grime = simple('grime', (.075, .055, .042), .75, .25); warm = simple('warm', (1, .6, .25), .5, 0, (1., .55, .2), 1.6)
    xs = np.concatenate([-LN / 2 + NOSE - NOSE * np.sin(np.linspace(np.pi / 2, 0, 26)), np.linspace(-LN / 2 + NOSE, LN / 2 - NOSE, 30)[1:-1], LN / 2 - NOSE + NOSE * np.sin(np.linspace(0, np.pi / 2, 26))]); a = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    k = _k(xs); c, s = np.cos(a), np.sin(a); v = np.stack([np.repeat(xs[:, None], 96, 1), WD / 2 * np.outer(k, np.sign(c) * np.abs(c) ** .4), ZC + HT / 2 * np.outer(k, np.sign(s) * np.abs(s) ** .4)], -1)
    mesh('body', v.reshape(-1, 3), grid_faces(len(xs), 96, True), red, True, body)
    for d in (1, -1):                                                       # both ends
        for y0, y1 in ((-1.12, -.05), (.05, 1.12)):
            for off, m, g in ((.012, chrome, .05), (.022, glass, 0)):
                def fn(U, V, g=g):
                    y = y0 - g + (y1 - y0 + 2 * g) * U; z = 2.62 - g + (.62 + 2 * g) * V; return np.stack([d * front_x(y, z), y, z], -1)
                patch(fn, 0, 0, off * d, m, body)
        for y, z, r in ((-.86, 1.62, .15), (.86, 1.62, .15), (0, 3.46, .12)):
            x = float(front_x(np.array(y), np.array(z))); cyl((d * (x - .02), y, z), r + .045, .16, 'x', chrome, body); cyl((d * (x + .05), y, z), r, .06, 'x', simple('lamp', (1, .9, .7), .3, 0, (1., .80, .50), 14. if (lights and d == 1) else .6), body)
        for y in (-.9, .9): cyl((d * 7.45, y, 1.08), .09, .7, 'x', steel, body); cyl((d * 7.8, y, 1.08), .22, .06, 'x', steel, body, 32)
        box((d * 7.3, 0, 1.0), (.5, 2.3, .30), dark, body, .04); box((d * 7.62, 0, .98), (.4, .2, .26), steel, body, .03); box((d * 7.2, 0, .52), (.12, 2.2, .42), grime, body, .03, (0, d * .25, 0))
    for sd in (-1, 1):
        for i in range(8):
            xc = -4.9 + i * 1.4
            for off, m, g in ((.010, chrome, .045), (.020, glass if i % 3 else warm, 0)):
                def fn(U, V, g=g):
                    x = xc - .46 - g + (.92 + 2 * g) * U; z = 2.42 - g + (.74 + 2 * g) * V; return np.stack([x, sd * side_y(x, z), z], -1)
                patch(fn, 0, 0, -off * sd, m, body, n=6)
        for i in range(9): box((-1.2 + i * .3, sd * 1.40, 1.36), (.2, .06, .34), dark, body, .01)
        for x in (-1.6, 1.2): box((x, sd * 1.0, .78), (2.2, .6, .5), grime, body, .05)
        cyl((-3.3, sd * 1.05, .72), .24, 1.2, 'x', grime, body)
    for x in (-4, -1.4, 1.2, 3.8): box((x, 0, 3.90), (1.3, 1.2, .18), dark, body, .05); cyl((x, 0, 4.0), .36, .1, 'z', grime, body)
    for y in (-.3, .3): cyl((5.4, y, 3.93), .06, .5, 'x', chrome, body)
    wheels = []; wv, wf = lathe([(-.03, 0), (-.05, .10), (-.05, .14), (-.012, .17), (-.012, .37), (-.05, .40), (-.055, .455), (.055, .465), (.06, .50), (.085, .50), (.09, .46), (.075, .40), (.012, .37), (.012, .17), (.04, .14), (.04, 0)], 40)
    wm = M('wheel'); r2 = wm.xyz(wm.pos('Object')); rad = wm.math('SQRT', wm.math('ADD', wm.math('MULTIPLY', r2[0], r2[0]), wm.math('MULTIPLY', r2[2], r2[2]))); tr = wm.math('GREATER_THAN', rad, .44); wm.set(wm.mix(tr, (.06, .045, .038), (.6, .58, .56)), wm.math('SUBTRACT', .7, wm.math('MULTIPLY', tr, .5)), tr)
    for bx in (-4.7, 4.7):
        for sd in (-1, 1):
            box((bx, sd * 1.02, .56), (3.3, .12, .26), grime, body, .04); box((bx, sd * 1.05, .74), (.9, .16, .3), dark, body, .04)
            for ax in (-1.15, 1.15):
                box((bx + ax, sd * 1.06, .46), (.40, .2, .36), dark, body, .05); cyl((bx + ax, sd * 1.17, .46), .10, .06, 'y', steel, body)
            for sx in (-.5, -.25, .25, .5): cyl((bx + sx, sd * 1.08, .56), .085, .36, 'z', steel, body, 12)
        for ax in (-1.15, 1.15):
            w = bpy.data.objects.new('axle', None); bpy.context.collection.objects.link(w); w.parent = body; w.location = (bx + ax, 0, .46); wheels.append(w); cyl((0, 0, 0), .07, 1.5, 'y', dark, w)
            for sd in (-1, 1):
                o = mesh('wheel', wv * [1, -sd, 1], wf if sd < 0 else wf[:, ::-1], wm.m, True, w); o.location = (0, sd * G, 0)
    return root, body, wheels

# ---------- world, camera ----------------------------------------------
def sky(elev=12, rot=200, strength=.12, sun=1., tint=None, overcast=None, sundeg=1.2):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputWorld'); b = t.nodes.new('ShaderNodeBackground'); t.links.new(b.outputs[0], o.inputs[0])
    if overcast:
        tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.5); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 7; r = t.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = (*overcast[0], 1); r.color_ramp.elements[1].position = .7; r.color_ramp.elements[1].color = (*overcast[1], 1)
        t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs['Vector']); t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength
    else:
        s = t.nodes.new('ShaderNodeTexSky'); s.sky_type = 'MULTIPLE_SCATTERING'; s.sun_elevation = math.radians(elev); s.sun_rotation = math.radians(rot); s.sun_disc = False
        tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.1, 1.1, 4.2); mp.inputs['Location'].default_value = (rot * .37, 1.7, 0); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.1; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .52; r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .50; r.color_ramp.elements[1].position = .74; r.color_ramp.elements[1].color = (.8, .8, .8, 1)
        mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs['Vector']); t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], mx.inputs[0]); t.links.new(s.outputs[0], mx.inputs[6]); c_ = tint or (1, .95, .9); g_ = 7. if elev > 15 else 5.; mx.inputs[7].default_value = (c_[0] * g_, c_[1] * g_ * .98, c_[2] * g_ * 1.12, 1); t.links.new(mx.outputs[2], b.inputs[0]); b.inputs[1].default_value = strength
    if sun:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = math.radians(sundeg); l.color = tint or (1, .9, .78); q = bpy.data.objects.new('sun', l); bpy.context.collection.objects.link(q)
        # direction to the sun: same convention as the sky (rotation clockwise from +Y)
        a = math.radians(rot); e = math.radians(elev); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); q.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def camera(fov=35):
    c = bpy.data.cameras.new('cam'); c.lens = fov; o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.dof.use_dof = True; return o
def aim(o, p, t, roll=0.):
    p = Vector(p); q = (Vector(t) - p).to_track_quat('-Z', 'Y'); o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
def haze(dens=.004, col=(1, .85, .7)):
    pass
def setup(w=1280, h=720, spp=20, exposure=0., look='AgX - Medium High Contrast'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .07; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    try: c.denoising_quality = 'FAST'; c.denoising_prefilter = 'FAST'
    except Exception as e: print(e)
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 8; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_light_tree = False
    s.render.use_persistent_data = True; s.render.resolution_x = w; s.render.resolution_y = h; s.render.fps = 24; s.render.threads_mode = 'AUTO'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
