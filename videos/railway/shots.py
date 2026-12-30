import sys, os, time
from lib import *
FPS = 24
SH = dict(A=(0, 3.5), B=(3.5, 6), C=(6, 8.5), D=(8.5, 14), E=(14, 19), F=(19, 23.5), G=(23.5, 28), H=(28, 33.5), I=(33.5, 39.5), J=(39.5, 45), K=(45, 50), L=(50, 59.5))
SP = .62
def shake(t, a, s=0):
    return Vector([a * sum(math.sin(t * w + p + s) for w, p in ((31, 0), (47, 1.3), (23, 4))) / 2, a * sum(math.sin(t * w + p + s) for w, p in ((37, 2), (53, .3), (19, 1))) / 2, a * sum(math.sin(t * w + p + s) for w, p in ((41, 5), (29, 2.3), (59, 1))) / 2])
class Ground:
    def __init__(s, base=0., wet=0., dry=0., mud_w=2.3, amp=.05, xr=(-12, 60), dx=.1, flat=1.6):
        y = np.unique(np.concatenate([np.arange(-1.5, 1.5, .045), np.arange(-3.5, -1.5, .09), np.arange(1.5, 3.5, .09), np.linspace(-14, -3.5, 50), np.linspace(3.5, 16, 50)])); x = np.arange(xr[0], xr[1], dx)
        s.X, s.Y = np.meshgrid(x, y, indexing='ij'); s.base = base; s.amp = amp; s.flat = flat; s.Z = s.z(s.X, s.Y)
        m = ss(mud_w + 1.2, mud_w - .2, np.abs(s.Y) + 1.6 * (fbm(s.X * .7, s.Y * .7) - .5)); s.mw = mud_w
        s.o = mesh('ground', np.stack([s.X, s.Y, s.Z], -1).reshape(-1, 3), grid_faces(len(x), len(y)), mat_ground(wet, dry=dry), True, None, m.ravel())
        fx, fy = np.meshgrid(np.linspace(-200, 400, 60), np.linspace(-260, 260, 60), indexing='ij'); fz = base - .25 + np.where(fy > 14, (fy - 14) * .035, 0) + 2.5 * (fbm(fx * .02, fy * .02) - .47) * ss(14, 60, np.abs(fy))
        mesh('far', np.stack([fx, fy, fz], -1).reshape(-1, 3), grid_faces(60, 60), s.o.data.materials[0], True, None, np.zeros(3600))
    def z(s, x, y):
        return s.base + (fbm(x * 1.3, y * 1.3) - .47) * s.amp * 2 * ss(.2, s.flat, np.abs(y)) + (fbm(x * 9, y * 9, 3) - .44) * .035 + ss(4, 14, np.abs(y)) * .35 * (fbm(x * .15, y * .15) + .1)
    def rut(s, d, spread, k=1.):
        Z = s.Z.copy(); d = d[:, None]; sp = spread[:, None]; n = .55 + .9 * vnoise(s.X * 5, s.Y * 5)
        for sd in (-1, 1):
            e = s.Y - sd * (G + sp); Z -= d * k * np.exp(-(e / .13) ** 2) * 1.05; Z += d * k * n * (np.exp(-((e - .27) / .10) ** 2) + np.exp(-((e + .27) / .10) ** 2)) * .75
        setv(s.o, np.stack([s.X, s.Y, Z], -1).reshape(-1, 3))
def deform(xs, rl, dz=None, dy=None, spread=None):
    for (o, v0), sd in zip(rl, (-1, 1)):
        v = v0.copy()
        if dz is not None: v[..., 2] -= dz[:, None]
        if dy is not None: v[..., 1] += dy[:, None]
        if spread is not None: v[..., 1] += sd * spread[:, None]; v[..., 1] += sd * (v0[..., 2]) * spread[:, None] * 1.6
        setv(o, v)
class Sleepers:
    def __init__(s, x0, n):
        w = mat_wood(); st = simple('plate', (.13, .06, .035), .7, .6); s.x = x0 + np.arange(n) * SP; s.o = []; s.j = R.normal(0, 1, (n, 4)); mb = mp = mc = None
        for i in range(n):
            if mb is None:
                a = box((0, 0, 0), (.25, 2.55, .15), w, None, .018); mb = a.data
            else:
                a = bpy.data.objects.new('sl', mb); bpy.context.collection.objects.link(a); bevel(a, .018)
            s.o.append(a)
            for sd in (-1, 1):
                for dx, dy, sz in ((0, 0, (.19, .34, .02)), (.06, .10, (.05, .05, .06)), (-.06, .10, (.05, .05, .06)), (.06, -.10, (.05, .05, .06)), (-.06, -.10, (.05, .05, .06))):
                    q = bpy.data.objects.new('pl', bpy.data.meshes.get('P%s' % (sz[0] > .1)) or mesh('P%s' % (sz[0] > .1), CUBE_V * np.array(sz), CUBE_F, st, False).data); bpy.context.collection.objects.link(q); q.parent = a; q.location = (dx, sd * G + dy, .077 if sz[0] > .1 else .10); bevel(q, .006)
        for o in list(bpy.data.objects):
            if o.name.startswith('P') and o.parent is None and o.type == 'MESH' and o.data.name.startswith('P'): bpy.data.objects.remove(o)
    def put(s, dz=0., dy=0., rz=0., rx=0.):
        f = lambda v: np.broadcast_to(v, len(s.x)); dz, dy, rz, rx = map(f, (dz, dy, rz, rx))
        for i, o in enumerate(s.o):
            j = s.j[i]; o.location = (s.x[i] + j[0] * .012, dy[i] + j[1] * .02, -.087 - dz[i]); o.rotation_euler = (rx[i], 0, rz[i] + j[2] * .010)
def bedpts(x0, x1, dens, half=1.75, top=-.03, slope=.62, ymax=2.7, sleepers=True, rr=.045):
    n = int((x1 - x0) * ymax * 2 * dens); x = R.uniform(x0, x1, n); y = R.uniform(-ymax, ymax, n); z = bed_h(y, top, half, slope) + R.uniform(-.05, .012, n)
    if sleepers:
        k = np.abs((x + 1000 * SP) % SP - 0); k = np.minimum(k, SP - k); q = (k < .125 + rr * .6) & (np.abs(y) < 1.275 + rr * .6); x, y, z = x[~q], y[~q], z[~q]
    q = np.abs(np.abs(y) - G) < .085; z[q] -= .05
    return np.stack([x, y, z], 1)
def core(x0, x1, half=1.75, top=-.08, slope=.62, ymax=2.75, dry=False):
    x = np.arange(x0, x1, .12); y = np.linspace(-ymax, ymax, 80); X, Y = np.meshgrid(x, y, indexing='ij'); k = M('core'); k.set(k.ramp(k.noise(25, 5), [(.35, (.03, .027, .024)), (.7, (.15, .14, .13))]), .95)
    return mesh('core', np.stack([X, Y, bed_h(Y, top, half, slope) + .10 * (fbm(X * 7, Y * 7, 3) - .5)], -1).reshape(-1, 3), grid_faces(len(x), 80), k.m)
def ballast(sharp, mat, near, far, dn=105, df=70, r=(.034, .058), sub=2, **k):
    P = bedpts(*near, dn, **k); s = Stones(len(P), sharp, mat, r, sub); s.put(P)
    if far:
        Q = bedpts(*far, df, **k); q = Stones(len(Q), sharp, mat, (r[0] * 1.15, r[1] * 1.2), 1); q.put(Q)
    return s, P
class Cars:
    def __init__(s, n=2, lights=True):
        s.c = [train(lights and i == 0) for i in range(n)]
        for r, b, w in s.c: r.rotation_euler = (0, 0, math.pi)
    def at(s, x, z=.17, roll=0., pitch=0., y=0., dist=None):          # x = nose of the first car, moving toward -x
        for i, (r, b, w) in enumerate(s.c):
            r.location = (x + LN / 2 + i * (LN + .7), y, z); b.rotation_euler = (roll, pitch, 0)
            for a in w: a.rotation_euler = (0, (dist if dist is not None else -x) / .46, 0)
    def objs(s): return [o for r, b, w in s.c for o in [r, b] + w]
def scenery(gz, ymin=4.0, dry=False, fence=True, near=True, ng=9000, tr=True, keep=None):
    lf = mat_leaf(dry)
    grass(ng, (-4, 38), (ymin, 13), lf, gz.z, (.14, .40)); 
    if near: grass(9000, (0, 48), (-17, -2.9), lf, gz.z, (.10, .34), lambda x, y: (y < -ymin + .4 * np.sin(x)) | (R.random(len(x)) < .12))
    grass(1600, (-3, 26), (2.9, ymin), lf, gz.z, (.05, .16))
    if tr: trees(mat_leaf(tree=True), 24, 46, (-20, 150), 60)
    if fence:
        w = mat_wood()
        for i in range(26): box((-2 + i * 2.6, 11 + .1 * math.sin(i), .75 + gz.base), (.11, .11, 1.5), w, None, 0, (0, R.normal(0, .04), R.uniform(0, 1)))
        for h in (.65, 1.15): box((30, 11, h + gz.base), (66, .035, .07), w, None, 0)
def clods(n, mat, r=(.012, .05)):
    s = Stones(n, True, mat, r, 1); s.p0 = np.zeros((n, 3)); s.v = np.zeros((n, 3)); s.t0 = np.full(n, 1e9); s.w = R.normal(0, 7, (n, 3)); return s
def fly(s, t, floor=0., g=9.8, hide=True):
    a = t - s.t0; q = np.maximum(a, 0); P = s.p0 + s.v * q[:, None]; P[:, 2] -= .5 * g * q ** 2
    hit = P[:, 2] < floor; P[hit, 2] = floor - .0; P[a < 0] = (0, 0, -50); s.put(P, s.rot + s.w * np.where(hit, 0, q)[:, None])
def rainfall(n, xr, yr, zr):
    k = M('rain'); k.set((.75, .8, .85), .1, 0, .5, (.6, .68, .75), .16); k.b.inputs['Alpha'].default_value = .33
    p = np.stack([R.uniform(*xr, n), R.uniform(*yr, n), R.uniform(0, 1, n)], 1); ln = R.uniform(.18, .34, n); o = mesh('rain', np.zeros((n * 3, 3)), np.arange(n * 3).reshape(-1, 3), k.m, False); H = zr[1] - zr[0]
    def up(t):
        z = zr[0] + ((p[:, 2] - t * 8.5 / H) % 1) * H; a = np.stack([p[:, 0], p[:, 1], z], 1); v = np.stack([a + [-.0025, 0, 0], a + [.0025, 0, 0], a + np.stack([.13 * ln / .25, 0 * ln, ln], 1)], 1); setv(o, v.reshape(-1, 3))
    return up
def splash(n, mat):
    return clods(n, mat, (.006, .03))
wheelx = np.array([(LN / 2 - 4.7) - 1.15, (LN / 2 - 4.7) + 1.15, (LN / 2 + 4.7) - 1.15, (LN / 2 + 4.7) + 1.15])

def build(s, W, H, spp):
    clear(); setup(W, H, spp); S = bpy.context.scene; anim = []; upd = lambda t: None; mb = False
    t0, t1 = SH[s]; mudm = simple('clod', (.115, .066, .036), .45)
    if s in 'ABC':
        sky(9, 118, .16 if s != 'B' else .26, 4.2 if s != 'B' else 9., (1., .72, .45)); gd = Ground(0, .75, amp=.07, xr=(-6, 60 if s == 'A' else 24), dx=.1 if s == 'A' else .06); scenery(gd); rm = mat_rail(); xs, rl = rails(80, rm, .12 if s == 'A' else .07, -8); gx = gd.X[:, 0]
        tr = Cars(2 if s != 'B' else 1); cam = camera()
    if s == 'A':
        mb = True; cam.data.lens = 27; cl = clods(420, mudm, (.008, .038)); v = 8.4; x_ = lambda t: 28.5 - v * t
        cl.t0 = np.sort(R.uniform(0, 3.5, 420)); cl.p0 = np.stack([x_(cl.t0) + 1.6, R.choice([-1, 1], 420) * (G + R.uniform(-.1, .2, 420)), np.full(420, .05)], 1); cl.v = np.stack([R.normal(-5, 2.5, 420), np.sign(cl.p0[:, 1]) * R.uniform(.3, 3.2, 420), R.uniform(1.2, 5.2, 420)], 1)
        def anim_(t): x = x_(t); tr.at(x, .17 - .075, .012 * math.sin(t * 19) + .012 * t, .006 * math.sin(t * 13)); k = ss(40, 4, x); aim(cam, Vector((0, -2.05 + .12 * t, .34)) + shake(t, .002 + .022 * k), (9, -.15 + .1 * t, .95 + .22 * t), .02 * math.sin(t * 9) * k); cam.data.dof.focus_distance = max(5, x + 1); cam.data.dof.aperture_fstop = 1.6
        def upd(t):
            x = x_(t); f = lambda q: .095 * ss(x + .6, x + 7, q) * (.7 + .6 * vnoise(q * .8, q * 0 + 3)); sp = lambda q: .05 * ss(x + 1, x + 14, q); deform(xs, rl, f(xs), None, sp(xs)); gd.rut(f(gx), sp(gx)); fly(cl, t, .0)
    if s == 'B':
        mb = False; cam.data.lens = 50; v = 1.9; x_ = lambda t: 3.1 - v * t; cl = clods(240, mudm, (.006, .026)); cl.t0 = np.sort(R.uniform(0, 2.6, 240)); cl.p0 = np.stack([x_(cl.t0) + R.choice(wheelx[:2], 240) - .1, -(G + .12) + R.normal(0, .06, 240), np.full(240, -.02)], 1); cl.v = np.stack([R.normal(-.7, .5, 240), R.normal(-.6, .5, 240), R.uniform(.5, 1.9, 240)], 1)
        def anim_(t): x = x_(t); tr.at(x, .17 - .10 - .05 * t, -.02 * t); aim(cam, Vector((x + .75 - .35 * t, -3.0, .80 + .04 * t)) + shake(t, .004), (x + 2.55, -.72, .10 - .04 * t)); cam.data.dof.focus_distance = 2.75; cam.data.dof.aperture_fstop = 2.2
        def upd(t):
            x = x_(t); d = .10 + .05 * t; w = x + wheelx[0]; f = lambda q: d * ss(w - 1.3, w + .15, q); sp = lambda q: (.02 + .045 * t) * ss(w - .6, w + 2, q); deform(xs, rl, f(xs), None, sp(xs)); gd.rut(f(gx), sp(gx), .62); fly(cl, t, -.02, 5.5)
    if s == 'C':
        mb = False; cam.data.lens = 34; cl = clods(420, mudm, (.006, .034)); hit = 1.0; n = 420; cl.t0 = np.where(np.arange(n) < 300, hit + R.uniform(0, .10, n), R.uniform(.1, 1., n)); cl.p0 = np.stack([6.2 + R.uniform(0, 5.5, n), R.normal(-1.2, .5, n), np.zeros(n)], 1); cl.v = np.stack([R.normal(-2, 1.6, n), R.normal(-1.6, 1.5, n), R.uniform(1., 5.6, n)], 1)
        def anim_(t):
            sl = 5.4 + 2.6 * math.exp(-1.7 * t); q = float(ss(.25, hit, t)); q = q * q; b = math.exp(-5 * max(0, t - hit)) * math.sin(22 * max(0, t - hit)); tr.at(sl, .17 - .13 - .42 * q + .05 * b, .25 * q + .03 * b, -.035 * q, -.32 * q)
            k = math.exp(-4 * max(0, t - hit)) if t > hit else 0; aim(cam, Vector((.9 - .5 * float(ss(hit, 2.7, t)), -4.1, .55 + .25 * float(ss(hit, 2.7, t)))) + shake(t, .003 + .05 * k), (7.6, -.2, 1.55), .05 * k * math.sin(t * 40) + .035); cam.data.dof.focus_distance = 6.2; cam.data.dof.aperture_fstop = 2.8
        def upd(t):
            q = float(ss(.25, hit, t)) ** 2; f = lambda u: (.14 + .10 * q) * ss(4.4, 6.4, u); sp = lambda u: (.05 + .24 * q) * ss(3.6, 8, u); deform(xs, rl, f(xs), None, sp(xs)); gd.rut(f(gx) * (1 + .5 * q), sp(gx), 1.1); fly(cl, t, .0)
    if s == 'D':
        sky(24, 142, .11, 4.6, (1, .82, .60)); gd = Ground(-.13, .35, amp=.05, xr=(-6, 40)); scenery(gd); xs, rl = rails(80, mat_rail(), .4, -8); sl = Sleepers(-4 * SP, 75); cam = camera(30)
        T = .25 + 3.0 * (np.arange(75) / 75) ** .62; cl = clods(300, mudm, (.006, .024)); c = R.integers(5, 24, 300); cl.t0 = T[c]; cl.p0 = np.stack([sl.x[c] + R.normal(0, .12, 300), R.uniform(-1.4, 1.4, 300), np.full(300, -.12)], 1); cl.v = np.stack([R.normal(0, .8, 300), R.normal(-.4, .8, 300), R.uniform(.5, 2.2, 300)], 1); TR = 3.5
        def anim_(t):
            e = float(ss(0, 6, t)); aim(cam, Vector((-1.2 + 3.0 * e, -2.5 + .5 * e, .55 + .55 * e)) + shake(t, .02 * math.exp(-7 * (t - TR)) if t > TR else 0), (4.6 + 3.2 * e, .15, .05)); cam.data.dof.focus_distance = 4.3; cam.data.dof.aperture_fstop = 2.2
        def upd(t):
            a = t - T; h = np.where(a < 0, 4.9 * a ** 2 * 1.0, .05 * np.abs(np.sin(np.minimum(a, .32) * 9.8)) * np.exp(-9 * np.maximum(a, 0))); sl.put(-h, 0, np.where(a < 0, a * .5, 0) * sl.j[:, 3], np.where(a < 0, a * .35, 0) * sl.j[:, 1])
            a = t - TR; h = min(1.35, 4.9 * a * a) if a < 0 else .03 * abs(math.sin(min(a, .3) * 10.4)) * math.exp(-8 * a); deform(xs, rl, np.full(len(xs), -h)); fly(cl, t, -.12)
    if s == 'E':
        mb = True; sky(50, 150, 3.6, 2.2, (.65, .75, .9), ((.045, .054, .068), (.20, .23, .27)), 25); gd = Ground(-.13, 1.5, amp=.07, xr=(-6, 60)); scenery(gd); xs, rl = rails(80, mat_rail(), .12, -8); sl = Sleepers(-6 * SP, 60); tr = Cars(2); cam = camera(30); rn = rainfall(5200, (-1, 13), (-4.0, 7), (-.1, 6)); wm = simple('mudw', (.07, .042, .025), .12, 0, coat=.6); v = 14.; x_ = lambda t: 27 - v * t; cl = splash(1500, wm)
        n = 1500; c = R.integers(5, 26, n); wt = R.choice(4, n); car = R.integers(0, 2, n); cl.t0 = (27 + wheelx[wt] + car * (LN + .7) - sl.x[c]) / v + R.uniform(0, .05, n); cl.p0 = np.stack([sl.x[c] + R.choice([-.17, .17], n) + R.normal(0, .03, n), R.choice([-1, 1], n) * R.uniform(.9, 1.4, n), np.full(n, -.1)], 1); cl.v = np.stack([R.normal(-.8, .7, n), np.sign(cl.p0[:, 1]) * R.uniform(.2, 1.8, n), R.uniform(1., 4.2, n)], 1)
        def dfl(x, q):
            d = np.zeros_like(q)
            for i in range(2):
                for w in wheelx: d = d + .062 * np.exp(-((q - (x + w + i * (LN + .7))) / .8) ** 2)
            return np.minimum(d, .085)
        def anim_(t): x = x_(t); tr.at(x, .17 - .05, .008 * math.sin(t * 17)); near = math.exp(-((x + 8) / 14) ** 2); aim(cam, Vector((-.6 + .25 * t, -2.75, .42)) + shake(t, .004 + .017 * near), (5.2, -.3, .62 + .12 * near), 0); cam.data.dof.focus_distance = 4.; cam.data.dof.aperture_fstop = 2.8
        def upd(t): x = x_(t); deform(xs, rl, dfl(x, xs)); sl.put(dfl(x, sl.x)); fly(cl, t, -.11); rn(t)
    if s in 'FG':
        sky(22, 146, .11, 4.8, (1, .80, .58)); gd = Ground(-.42, .8, amp=.05, xr=(-6, 45)); scenery(gd); xs, rl = rails(80, mat_rail(), .2, -8); sl = Sleepers(-6 * SP, 70); rk = mat_rock('round'); core(-5, 44, top=-.13); cam = camera(32); P = bedpts(-1.6, 12.5, 88, rr=.05); st = Stones(len(P), False, rk, (.040, .066), 2); Q = bedpts(12.5, 34, 60, rr=.05); q = Stones(len(Q), False, rk, (.05, .075), 1)
    if s == 'F':
        T = .25 + (P[:, 0] + 1.6) / 14.1 * 2.9 + R.uniform(0, .55, len(P)); TQ = 2.9 + (Q[:, 0] - 12.5) / 21 * .9; hgt = R.uniform(2.6, 3.4, len(P)); vx = R.normal(.5, .35, len(P)); vy = R.normal(0, .25, len(P)); sp_ = R.normal(0, 6, (len(P), 3)); q.o.hide_render = False
        def anim_(t): e = float(ss(0, 4.6, t)); aim(cam, Vector((-1.6 + 2.4 * e, -3.25 + .4 * e, .42 + .75 * e)) + shake(t, .006 * ss(.3, 1, t) * ss(4, 3.2, t)), (3.6 + 3 * e, .1, .05)); cam.data.dof.focus_distance = 4.2; cam.data.dof.aperture_fstop = 2.5
        def upd(t):
            a = T - t; f = np.maximum(a, 0); b = np.maximum(-a, 0); X = P.copy(); X[:, 2] += np.minimum(4.9 * f * f, 3.3) + .05 * np.abs(np.sin(np.minimum(b, .3) * 10.5)) * np.exp(-7 * b) * (a < 0); X[:, 0] -= vx * f; X[:, 1] += vy * f; X[4.9 * f * f > hgt, 2] = -40; st.put(X, st.rot + sp_ * f[:, None])
            a = np.maximum(TQ - t, 0); Y = Q.copy(); Y[:, 2] += 4.9 * a * a; Y[4.9 * a * a > 3, 2] = -40; q.put(Y); sl.put()
    if s == 'G':
        q.put(Q); wn = lambda x, t: float(ss(.7, 4.6, t)) * .55 * np.sin(x * .55 + .6) * ss(-3, 3, x); ph = R.uniform(0, 6.28, len(P)); out = np.sign(P[:, 1]) * ss(1.0, 2.2, np.abs(P[:, 1])); lz = R.uniform(.2, 1.5, len(P)); roll = R.random(len(P)) < .45
        def anim_(t): aim(cam, Vector((-1.0 + .25 * t, -2.5, 1.25 - .06 * t)) + shake(t, .007), (5.2, .05, -.12), .01 * math.sin(t * 3)); cam.data.dof.focus_distance = 4.6; cam.data.dof.aperture_fstop = 3.2
        def upd(t):
            y = wn(P[:, 0], t); g = np.maximum(t - .35 - lz * .8, 0); r_ = roll * np.abs(out) * np.minimum(g * .75, 1.5); X = P.copy(); X[:, 1] += y * (1 - .5 * np.abs(out)) + np.sign(P[:, 1]) * r_; X[:, 2] = np.where(r_ > .002, np.maximum(bed_h(np.abs(X[:, 1]), -.03) + .02, -.37), X[:, 2]); b = .012 * np.sin(t * 33 + ph); X[:, 2] += b; ro = st.rot.copy(); ro[:, 0] -= np.sign(P[:, 1]) * r_ / .05; ro[:, 2] += y; st.put(X, ro)
            d = lambda u: .05 * float(ss(1, 4.6, t)) + .015 * np.sin(u * 3 + t * 21); deform(xs, rl, d(xs), wn(xs, t)); sl.put(d(sl.x), wn(sl.x, t), np.gradient(wn(sl.x, t), SP))
    if s == 'H':
        sky(25, 150, .11, 5., (1, .82, .60)); gd = Ground(-.42, 0., amp=.05, xr=(-6, 45)); scenery(gd); xs, rl = rails(80, mat_rail(), .2, -8); sl = Sleepers(-6 * SP, 70); sl.put(); rk = mat_rock('sharp'); core(-5, 60, top=-.12); cam = camera(48); tr = Cars(2); mb = True
        ballast(True, rk, (-1.2, 7), (7, 36), 118, 78); n = 900; P = bedpts(-.2, 4.6, 75, ymax=2.1, top=.005)[:n]; n = len(P); st = Stones(n, True, rk, (.038, .062), 2); T = R.uniform(.05, 1.9, n); sp_ = R.normal(0, 7, (n, 3)); vv = R.normal(0, .3, (n, 2)); v = 13.; x_ = lambda t: 14 - v * (t - 2.6)
        def anim_(t):
            e = float(ss(1.7, 3.2, t)); tr.at(x_(t) if t > 1.2 else 60, .17); aim(cam, Vector((.6 + .15 * t, -2.45 - 1.25 * e, .22 + .35 * e)) + shake(t, .009 * ss(3, 3.4, t)), (2.7 + 2.3 * e, -.75 + .4 * e, -.02 + .85 * e)); cam.data.dof.focus_distance = 2.4 + 1.6 * e; cam.data.dof.aperture_fstop = 2.0 + 1.0 * e
        def upd(t):
            a = T - t; f = np.maximum(a, 0); b = np.maximum(-a, 0); X = P.copy(); X[:, 2] += np.minimum(4.9 * f * f, 2.5) + .035 * np.abs(np.sin(np.minimum(b, .22) * 14)) * np.exp(-12 * b) * (a < 0); X[:, :2] += vv * f[:, None]; X[4.9 * f * f > 2.4, 2] = -40; st.put(X, st.rot + sp_ * f[:, None])
    if s in 'IJK':
        sky(38 if s != 'I' else 14, 140 if s != 'I' else 24, .09 if s != 'I' else .15, 6. if s != 'I' else 9., (1, .82, .56)); gd = Ground(-.42, 0., 1., amp=.05, xr=(-6, 60), dx=.12); scenery(gd, dry=True); xs, rl = rails(110, mat_rail(1.), .16, -8); sl = Sleepers(-6 * SP, 90); rk = mat_rock('sharp', True); core(-5, 75, half=1.35, slope=.55, top=-.12); cam = camera()
        for o, v0 in rl:
            a = o.data.attributes.new('heat', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.zeros(len(o.data.vertices), np.float32))
        def heat(v):
            for o, _ in rl: o.data.attributes['heat'].data.foreach_set('value', np.repeat(v * (.6 + .6 * vnoise(xs * .7, xs * 0)), 14).astype(np.float32)); o.data.update()
    if s == 'I':
        sl.put(); ballast(True, rk, (-1, 7), (7, 50), 105, 60, half=1.35, slope=.55, top=-.045); cam.data.lens = 70
        def anim_(t): e = t / 6.; aim(cam, Vector((-1.5 + 1.9 * e, -.98 + .20 * e, .62 - .20 * e)), (9, .02, .02 + .05 * e)); cam.data.dof.focus_distance = 5.2 + 3.5 * e; cam.data.dof.aperture_fstop = 2.5
        def upd(t): k = float(ss(1.2, 5.9, t)); heat(1.5 * k); y = .075 * k * np.sin(xs * 1.15) * ss(2.5, 8, xs) * (1 + .15 * math.sin(t * 40) * k); deform(xs, rl, None, y); sl.put(0, np.interp(sl.x, xs, y))
    if s == 'J':
        TS = 1.5; P = bedpts(-1, 20, 105, half=1.35, slope=.55, top=-.045); st = Stones(len(P), True, rk, (.038, .062), 1); Q = bedpts(20, 55, 45, half=1.35, slope=.55, top=-.045); Stones(len(Q), True, rk, (.05, .075), 1).put(Q); cam.data.lens = 34
        env_ = lambda x: np.exp(-((x - 8.6) / 3.3) ** 2) * np.sin((x - 8.6) * .78 + 1.45); kick = R.random(len(P)); vz = R.uniform(.6, 4.6, len(P)); vy_ = R.uniform(.3, 2.6, len(P)); sp_ = R.normal(0, 9, (len(P), 3))
        def amp(t):
            a = t - TS; return .06 * float(ss(0, TS, t)) * (1 + .25 * math.sin(t * 45)) if a < 0 else .98 * (1 - math.exp(-24 * a) * math.cos(26 * a)) + .06 * math.exp(-24 * a) + (.38 * (1 - math.exp(-22 * (a - 1.5)) * math.cos(24 * (a - 1.5))) if a > 1.5 else 0)
        def anim_(t): a = t - TS; k = max(math.exp(-5 * a), .7 * math.exp(-6 * (a - 1.5)) if a > 1.5 else 0) if a > 0 else .06; e = float(ss(0, 5.5, t)); aim(cam, Vector((.2 + 2.6 * float(ss(1.6, 5.5, t)), -3.1 - .2 * e, 2.35 - .45 * float(ss(1.6, 5.5, t)))) + shake(t, .05 * k), (8.2, .1, -.1), .03 * k * math.sin(t * 38)); cam.data.dof.focus_distance = 8.; cam.data.dof.aperture_fstop = 3.5
        def upd(t):
            A = amp(t); y = A * env_(xs); deform(xs, rl, None, y); ys = A * env_(sl.x); sl.put(0, ys, np.gradient(ys, SP)); heat(.5 * math.exp(-1.2 * max(0, t - TS)))
            o = env_(P[:, 0]); a = max(0, t - TS); push = np.abs(P[:, 1]) < 2.4; ed = P[:, 1] * np.sign(o) > 1.15; X = P.copy(); Yk = A * o; w = np.where(ed, .8, .95) * (np.abs(P[:, 1]) < 2.2); X[:, 1] += Yk * w; mv = (kick < .5 * np.abs(o)) & push & (a > 0); fl = np.where(mv, vz * a - 4.9 * a * a, 0); fl = np.maximum(fl, 0); tm = np.minimum(a, vz / 4.9); X[:, 1] += np.where(mv, np.sign(o) * vy_ * tm * .8, 0); X[:, 2] = np.where(np.abs(X[:, 1] - Yk) > 1.3, np.maximum(np.minimum(X[:, 2], bed_h(np.abs(X[:, 1]), -.045, 1.7, .4)), -.38), X[:, 2]); X[:, 2] += fl; st.put(X, st.rot + sp_ * np.where(mv, tm, 0)[:, None])
    if s == 'K':
        sl.put(); ballast(True, rk, (-1.5, 9), (9, 45), 100, 60, half=1.35, slope=.55, top=-.045); cam.data.lens = 36
        n0 = bedpts(-1.2, 13, 170, half=1.95, slope=.72, top=.045, ymax=2.75, sleepers=False); n0 = n0[(n0[:, 1] < -1.18)]; m0 = bedpts(-1.2, 13, 90, half=1.95, slope=.72, top=.045, ymax=2.75, sleepers=False); m0 = m0[m0[:, 1] > 1.2]; P = np.concatenate([n0, m0]); P[:, 2] -= R.uniform(0, .07, len(P)); st = Stones(len(P), True, rk, (.040, .064), 1); T = .35 + (P[:, 0] + 1.2) / 14.2 * 1.9 + R.uniform(0, .5, len(P)) + (P[:, 1] > 0) * .25; sp_ = R.normal(0, 7, (len(P), 3)); vy_ = R.normal(-.5, .4, len(P)) * np.sign(-P[:, 1])
        def anim_(t): e = float(ss(0, 5, t)); a = t - 3.5; aim(cam, Vector((-.9 + 1.5 * e, -3.9 + .35 * e, .50 + .35 * e)) + shake(t, .013 * math.exp(-3 * a) if a > 0 else .003), (3.8 + 1.5 * e, -.9, -.05)); cam.data.dof.focus_distance = 4.; cam.data.dof.aperture_fstop = 2.8
        def upd(t):
            a = T - t; f = np.maximum(a, 0); b = np.maximum(-a, 0); X = P.copy(); X[:, 2] += np.minimum(4.9 * f * f, 3) + .04 * np.abs(np.sin(np.minimum(b, .25) * 12.5)) * np.exp(-9 * b) * (a < 0); X[:, 1] += vy_ * f; X[4.9 * f * f > 2.6, 2] = -40; st.put(X, st.rot + sp_ * f[:, None]); a = t - 3.5; k = .035 * math.exp(-3.2 * a) * math.sin(42 * a) if a > 0 else 0; y = k * np.sin(xs * .8); deform(xs, rl, None, y); heat(.35 * float(ss(2.8, 3.6, t)) * math.exp(-1.5 * max(a, 0)))
    if s == 'L':
        mb = True; sky(7, 118, .17, 4.6, (1., .62, .34)); gd = Ground(-.42, 0., amp=.05, xr=(-6, 60)); scenery(gd); xs, rl = rails(110, mat_rail(), .3, -8); sl = Sleepers(-6 * SP, 90); sl.put(); rk = mat_rock('sharp'); core(-5, 75, half=1.95, top=-.10); ballast(True, rk, (-1.2, 8), (8, 50), 112, 62, half=1.95, top=-.02); tr = Cars(2); cam = camera(27); v = 13.; x_ = lambda t: 56 - v * t; cam.data.dof.aperture_fstop = 2.
        def anim_(t): x = x_(t); tr.at(x, .17, .004 * math.sin(t * 15)); k = math.exp(-((x + 14) / 13) ** 2); e = float(ss(0, 9, t)); aim(cam, Vector((0, -2.55 + .1 * e, .40)) + shake(t, .0012 + .010 * k), (9, -.1, .95 + .1 * e)); cam.data.dof.focus_distance = max(4.5, min(x + 1, 30)) if x > 2 else 4.5 + 6 * float(ss(-2, -34, x))
    n = round((t1 - t0) * FPS); S.frame_start = 0; S.frame_end = n - 1; mv = [cam] + (tr.objs() if s in 'ABCEHL' else [])
    for f in range(-1, n + 1):
        anim_(f / FPS)
        for o in mv: o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion' if o is cam else 'rotation_euler', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f); cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
    S.render.use_motion_blur = mb; S.render.motion_blur_shutter = .45
    return n, upd
if __name__ == '__main__':
    s, fr, W, H, spp, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; step = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    R.__setstate__(np.random.default_rng(100 + ord(s)).__getstate__()) if hasattr(R, '__setstate__') else None
    os.makedirs(out, exist_ok=True); a = time.time(); n, upd = build(s, W, H, spp); S = bpy.context.scene; print(s, n, 'build', round(time.time() - a, 1), flush=True)
    F = range(0, n, step) if fr == 'all' else range(*map(int, fr[1:].split('-'))) if fr[0] == 'r' else [int(float(q) * FPS) for q in fr.split(',')]
    for f in F:
        p = f'{out}/{s}{f:04d}.jpg'
        if fr == 'all' and os.path.exists(p): continue
        a = time.time(); bpy.context.scene.frame_set(f); upd(f / FPS); b = time.time(); bpy.context.scene.render.filepath = p[:-4] + '_.jpg'; bpy.ops.render.render(write_still=True); os.rename(p[:-4] + '_.jpg', p); print(s, f, round(b - a, 1), round(time.time() - b, 1), flush=True)
