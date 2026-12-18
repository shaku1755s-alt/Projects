import math
import numpy as np
import pygame
import moderngl

# --- Deterministic PRNG (same seed as lily.html) ---
_s = 20261110
def rand():
    global _s
    _s = (_s * 1664525 + 1013904223) & 0xFFFFFFFF
    return _s / 4294967296.0

def rnd(a, b):
    return a + rand() * (b - a)

def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)

def smooth(a, b, x):
    x = clamp((x - a) / (b - a))
    return x * x * (3.0 - 2.0 * x)

def mix3(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]

def norm(v):
    l = math.hypot(v[0], v[1], v[2]) or 1.0
    return [v[0] / l, v[1] / l, v[2] / l]

def cross(a, b):
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]

TAU = math.pi * 2.0
LIGHT = norm([-0.35, 0.55, 0.78])

PTS, HAIR, CONN = [], [], []
surf_samples = []

def put(arr, p, c, v, seed, flag):
    arr.extend([p[0], p[1], p[2], c[0], c[1], c[2], v[0], v[1], v[2], seed, flag])

def frame(center, axis):
    Z = norm(axis)
    X = cross([0.0, 1.0, 0.0], Z)
    if math.hypot(*X) < 1e-3:
        X = [1.0, 0.0, 0.0]
    X = norm(X)
    Y = cross(Z, X)
    def pt(p):
        return [
            center[0] + X[0]*p[0] + Y[0]*p[1] + Z[0]*p[2],
            center[1] + X[1]*p[0] + Y[1]*p[1] + Z[1]*p[2],
            center[2] + X[2]*p[0] + Y[2]*p[1] + Z[2]*p[2],
        ]
    def direction(p):
        return [
            X[0]*p[0] + Y[0]*p[1] + Z[0]*p[2],
            X[1]*p[0] + Y[1]*p[1] + Z[1]*p[2],
            X[2]*p[0] + Y[2]*p[1] + Z[2]*p[2],
        ]
    return pt, direction

def petal_surface(o):
    N = 140
    R = [0.0] * (N + 1)
    Zt = [0.0] * (N + 1)
    PH = [0.0] * (N + 1)
    r, z = 0.03 * o['L'], 0.0
    for i in range(N + 1):
        u = i / N
        ph = o['phi0'] + o['a1'] * u + o['a2'] * u * u * u
        R[i], Zt[i], PH[i] = r, z, ph
        r += math.sin(ph) * o['L'] / N
        z += math.cos(ph) * o['L'] / N

    ca, sa = math.cos(o['az']), math.sin(o['az'])

    def width(u):
        return o['W'] * (math.sin(math.pi * (clamp(u) ** 0.78)) ** 0.72)

    def pos(u, v):
        uc = clamp(u)
        f = uc * N
        i = min(N - 1, int(f))
        t = f - i
        rr = R[i] + (R[i + 1] - R[i]) * t
        zz = Zt[i] + (Zt[i + 1] - Zt[i]) * t
        ph = PH[i] + (PH[i + 1] - PH[i]) * t
        w = width(uc)
        nr, nz = -math.cos(ph), math.sin(ph)
        tw = o['tw'] * uc
        ct, st = math.cos(tw), math.sin(tw)
        off = w * (
            -o['k'] * v * v
            + o['ruf'] * math.sin(uc * o['fr'] + o['ph'] + v * 1.3) * v * v * smooth(0.15, 0.6, uc)
            + o['ruf'] * 0.5 * math.sin(uc * o['fr'] * 2.3 + o['ph'] * 2 - v * 2.0) * abs(v) * v * v * uc
            - 0.10 * math.exp(-(v * v) / 0.02)
        )
        sv = v * w
        side_amt = sv * ct - off * st
        n_amt = sv * st + off * ct
        rad = rr + nr * n_amt
        zloc = zz + nz * n_amt
        tang = side_amt + o['bend'] * uc * uc * o['L']
        return [ca * rad - sa * tang, sa * rad + ca * tang, zloc]

    def inner(u):
        i = round(clamp(u) * N)
        ph = PH[i]
        return [-math.cos(ph) * ca, -math.cos(ph) * sa, math.sin(ph)]

    return pos, width, inner

C = {
    'crimson': [0.82, 0.07, 0.27], 'pink': [0.95, 0.33, 0.52],
    'pale': [1.0, 0.86, 0.91], 'deep': [0.46, 0.01, 0.14],
    'nectar': [0.90, 0.82, 0.22], 'backPink': [0.80, 0.42, 0.55],
    'backGreen': [0.66, 0.70, 0.34], 'wiltY': [0.88, 0.76, 0.26],
    'wiltP': [0.74, 0.40, 0.50], 'leafD': [0.10, 0.26, 0.08],
    'leafL': [0.32, 0.52, 0.18],
}

def add_petal(fr_pt, fr_dir, o, mode, n_pts, n_hair):
    pos, width, inner = petal_surface(o)
    spots = []
    if mode != 'leaf':
        for _ in range(110 if mode == 'lily' else 40):
            spots.append((0.07 + 0.62 * (rand() ** 1.25), rnd(-0.8, 0.8), rnd(0.004, 0.011) * o['L']))

    for i in range(n_pts):
        u = rand() ** 0.85
        v = rnd(-1, 1)
        av = abs(v)
        P = pos(u, v)
        e = 0.004
        Pu = pos(u + e, v)
        Pv = pos(u, v + e)
        nl = norm(cross(
            [Pu[0] - P[0], Pu[1] - P[1], Pu[2] - P[2]],
            [Pv[0] - P[0], Pv[1] - P[1], Pv[2] - P[2]]
        ))
        ni = inner(u)
        if nl[0]*ni[0] + nl[1]*ni[1] + nl[2]*ni[2] < 0:
            nl = [-nl[0], -nl[1], -nl[2]]
        n = fr_dir(nl)
        W = fr_pt(P)
        front = n[2] > 0
        if not front:
            n = [-n[0], -n[1], -n[2]]

        if mode == 'leaf':
            c = mix3(C['leafD'], C['leafL'], 0.25 + 0.5 * rand() * u)
            if av < 0.06:
                c = mix3(c, C['leafL'], 0.6)
        elif mode == 'wilt':
            c = mix3(C['wiltY'], C['wiltP'], smooth(0.25, 0.9, av) * 0.8 + 0.15 * math.sin(u * 9 + v * 3))
            c = mix3(c, C['pale'], smooth(0.86, 1, av) * 0.8)
        elif front:
            c = mix3(C['crimson'], C['pink'], smooth(0.3, 0.85, av))
            if av < 0.12 and u > 0.25:
                c = mix3(c, C['deep'], 0.35 * (1 - av / 0.12))
            c = mix3(c, C['pale'], max(smooth(0.8, 1.0, av), smooth(0.86, 1.0, u) * 0.6))
            nect = (1 - smooth(0.12, 0.5, u)) * (1 - smooth(0.08, 0.3 + 0.2 * (1 - u), av))
            c = mix3(c, C['nectar'], nect)
        else:
            c = mix3(C['backPink'], C['backGreen'], (1 - smooth(0.0, 0.35, av)) * 0.75)
            c = mix3(c, C['pale'], smooth(0.8, 1, av) * 0.7)

        if mode != 'leaf' and (front or mode == 'wilt'):
            w = width(u)
            for su, sv, sr in spots:
                du = (u - su) * o['L']
                dv = (v - sv) * w
                if du*du*0.5 + dv*dv < sr*sr:
                    c = mix3(c, C['deep'], 0.9 if mode == 'lily' else 0.5)
                    break

        diff = max(0.0, n[0]*LIGHT[0] + n[1]*LIGHT[1] + n[2]*LIGHT[2])
        sh = (0.36 + 0.8 * diff) * (0.55 + 0.45 * smooth(0, 0.3, u)) * (0.84 + 0.3 * rand())
        if rand() < 0.04:
            sh *= 1.5
        c = [min(1.0, c[k] * sh) for k in range(3)]
        put(PTS, W, c, [0.0, 0.0, 0.0], rand(), 0.0)
        if i % 14 == 0:
            surf_samples.append(W)

    for _ in range(n_hair):
        u = 0.06 + 0.94 * (rand() ** 0.8)
        v = -1.0 if rand() < 0.5 else 1.0
        P = pos(u, v)
        Q = pos(min(1.02, u + 0.03 * rnd(-1, 2)), v * 1.3)
        d = norm([Q[0] - P[0], Q[1] - P[1], Q[2] - P[2]])
        d = norm([d[0] + rnd(-0.45, 0.45), d[1] + rnd(-0.45, 0.45), d[2] + rnd(-0.45, 0.45)])
        length = o['L'] * rnd(0.025, 0.075) * (2.2 if rand() < 0.08 else 1.0) * (0.6 if mode == 'leaf' else 1.0)
        W = fr_pt(P)
        V = [x * length for x in fr_dir(d)]
        base = [0.45, 0.6, 0.3] if mode == 'leaf' else ([0.95, 0.88, 0.6] if mode == 'wilt' else [0.97, 0.8, 0.86])
        tip = [0.7, 0.8, 0.55] if mode == 'leaf' else [1.0, 0.95, 0.96]
        seed = rand()
        put(HAIR, W, base, V, seed, 0.0)
        put(HAIR, W, tip, V, seed, 1.0)

def petal_opts(L, az, inner, droop):
    return {
        'L': L * rnd(0.9, 1.06),
        'W': L * (rnd(0.2, 0.235) if inner else rnd(0.15, 0.18)),
        'az': az,
        'phi0': rnd(0.05, 0.25) if droop else rnd(0.7, 0.9),
        'a1': rnd(0.3, 0.7) if droop else rnd(0.9, 1.25),
        'a2': rnd(0.2, 1.2) if droop else rnd(1.2, 2.3),
        'tw': rnd(-1.0, 1.0), 'bend': rnd(-0.18, 0.18), 'k': rnd(0.22, 0.4),
        'ruf': rnd(0.16, 0.3), 'fr': rnd(16, 26), 'ph': rnd(0, TAU),
    }

def add_stamens(fr_pt, L):
    base = rnd(0, TAU)
    for i in range(7):
        pist = (i == 6)
        a = rnd(0, TAU) if pist else base + i * TAU / 6 + rnd(-0.25, 0.25)
        length = L * (0.78 if pist else rnd(0.55, 0.68))
        spread = 0.12 if pist else rnd(0.28, 0.42)
        ca, sa = math.cos(a), math.sin(a)

        def at(t):
            r = spread * length * t * t
            z = length * t * (1 - 0.15 * t)
            return [ca * r, sa * r, z]

        for _ in range(520):
            t = rand()
            p = at(t)
            j = 0.007 * L
            c = [0.72, 0.8, 0.42] if pist else mix3([0.80, 0.86, 0.36], [0.97, 0.80, 0.2], t)
            sh = rnd(0.7, 1.15)
            put(PTS, fr_pt([p[0] + rnd(-j, j), p[1] + rnd(-j, j), p[2] + rnd(-j, j)]),
                [min(1.0, x * sh) for x in c], [0.0, 0.0, 0.0], rand(), 0.0)

        tip, t0 = at(1), at(0.96)
        ax = norm([tip[0] - t0[0], tip[1] - t0[1], tip[2] - t0[2]])
        side = norm(cross(ax, [ca, sa, 0.3]))
        for _ in range(160 if pist else 420):
            s, th = rnd(-1, 1), rnd(0, TAU)
            rr = (0.022 if pist else 0.02) * L * math.sqrt(1 - s * s)
            along = ax if pist else side
            o2 = cross(along, side if pist else ax)
            hl = (0.02 if pist else 0.075) * L
            p = [tip[q] + along[q]*s*hl + (o2[q]*math.cos(th) + (side[q] if pist else ax[q])*math.sin(th))*rr for q in range(3)]
            c = [0.45, 0.5, 0.22] if pist else mix3([0.55, 0.2, 0.05], [0.9, 0.5, 0.15], rand())
            put(PTS, fr_pt(p), c, [0.0, 0.0, 0.0], rand(), 0.0)

def add_lily(center, axis, L, wilt=False, n=15000):
    fr_pt, fr_dir = frame(center, axis)
    base = rnd(0, TAU)
    for k in range(2):
        for i in range(3):
            az = base + i * TAU / 3 + (TAU / 6 if k else 0) + rnd(-0.12, 0.12)
            add_petal(fr_pt, fr_dir, petal_opts(L, az, k == 1, wilt), 'wilt' if wilt else 'lily',
                      n if k else int(n * 0.8), 400 if wilt else 700)
    if not wilt:
        add_stamens(fr_pt, L)

def add_leaf(origin, axis, az, L):
    fr_pt, fr_dir = frame(origin, axis)
    add_petal(fr_pt, fr_dir, {
        'L': L, 'W': L * 0.13, 'az': az, 'phi0': rnd(0.9, 1.3), 'a1': rnd(0.2, 0.6),
        'a2': rnd(0, 0.5), 'tw': rnd(-0.5, 0.5), 'bend': rnd(-0.1, 0.1), 'k': 0.5,
        'ruf': 0.05, 'fr': 9, 'ph': rnd(0, TAU)
    }, 'leaf', 6500, 160)

def add_bud(center, axis, L):
    fr_pt, fr_dir = frame(center, axis)
    for i in range(9000):
        s, th = rand(), rnd(0, TAU)
        rib = math.cos(3 * th)
        rad = 0.17 * L * (math.sin(math.pi * (s ** 0.72)) ** 0.8) * (1 + 0.1 * rib)
        p = fr_pt([rad * math.cos(th), rad * math.sin(th), s * L])
        n = fr_dir(norm([math.cos(th), math.sin(th), 0.25 - s * 0.5]))
        if n[2] < 0:
            n = [-x for x in n]
        c = mix3([0.28, 0.46, 0.14], [0.88, 0.84, 0.3], smooth(0.05, 0.55, s))
        if rib < -0.75:
            c = mix3(c, [0.3, 0.4, 0.1], 0.6)
        sh = (0.3 + 0.8 * max(0.0, n[0]*LIGHT[0] + n[1]*LIGHT[1] + n[2]*LIGHT[2])) * rnd(0.85, 1.15)
        put(PTS, p, [min(1.0, x * sh) for x in c], [0.0, 0.0, 0.0], rand(), 0.0)
        if i % 14 == 0:
            surf_samples.append(p)
        if i % 22 == 0:
            d = [x * L * rnd(0.02, 0.05) for x in fr_dir(norm([math.cos(th) + rnd(-0.4, 0.4), math.sin(th) + rnd(-0.4, 0.4), rnd(-0.3, 0.5)]))]
            seed = rand()
            put(HAIR, p, [0.9, 0.88, 0.5], d, seed, 0.0)
            put(HAIR, p, [1.0, 1.0, 0.85], d, seed, 1.0)

def add_stem(a, ctrl, b, rad):
    for i in range(4200):
        t, th = rand(), rnd(0, TAU)
        m = 1 - t
        c = [m*m*a[q] + 2*m*t*ctrl[q] + t*t*b[q] for q in range(3)]
        n = [math.cos(th), 0.0, math.sin(th)]
        p = [c[0] + n[0]*rad, c[1], c[2] + n[2]*rad]
        sh = (0.25 + 0.75 * max(0.0, n[0]*LIGHT[0] + abs(n[2])*LIGHT[2])) * rnd(0.8, 1.15)
        put(PTS, p, [0.22*sh, 0.42*sh, 0.13*sh], [0.0, 0.0, 0.0], rand(), 0.0)
        if i % 40 == 0:
            surf_samples.append(p)

def build_scene():
    print("Building lily geometry...")
    root = [0.12, -2.5, -0.35]
    F = [
        {'c': [-0.52, 0.80, 0.00], 'a': [-0.72, 0.28, 0.63], 'L': 1.15},
        {'c': [0.52, 0.18, 0.28], 'a': [0.30, 0.02, 0.95], 'L': 1.20},
        {'c': [-0.60, -0.85, 0.12], 'a': [-0.42, -0.5, 0.75], 'L': 1.18},
    ]
    wilt = {'c': [0.78, -0.8, -0.1], 'a': [0.22, -0.95, 0.2], 'L': 0.95}
    bud = {'c': [0.34, 1.2, -0.3], 'a': [0.25, 0.95, 0.15], 'L': 0.72}
    for f in F + [wilt, bud]:
        ax = norm(f['a'])
        back = [f['c'][0] - ax[0]*0.7, f['c'][1] - ax[1]*0.7 - 0.3, f['c'][2] - ax[2]*0.7]
        add_stem(f['c'], back, root, 0.032)

    add_leaf([0.05, 0.75, -0.3], [0.2, 0.9, 0.3], 0.3, 0.9)
    add_leaf([0.1, -0.2, -0.3], [-0.1, 0.9, 0.3], 2.6, 0.85)
    add_leaf([0.2, -0.5, -0.35], [0.5, 0.7, 0.3], 0.0, 0.95)
    add_leaf([0.1, -1.4, -0.3], [-0.5, 0.6, 0.4], 3.3, 0.8)
    add_leaf([0.55, 0.9, -0.4], [0.6, 0.6, 0.2], 0.4, 0.7)
    add_bud(bud['c'], bud['a'], bud['L'])
    add_lily(wilt['c'], wilt['a'], wilt['L'], wilt=True, n=9000)
    for f in F:
        add_lily(f['c'], f['a'], f['L'])

    bins, bh = {}, 0.022
    for idx, p in enumerate(surf_samples):
        bins.setdefault(int(math.floor(p[1] / bh)), []).append(idx)

    made, guard = 0, 0
    while made < 6000 and guard < 200000:
        guard += 1
        a = surf_samples[int(rand() * len(surf_samples))]
        row = bins.get(int(math.floor(a[1] / bh)) + int(rand() * 3) - 1)
        if not row:
            continue
        b = surf_samples[row[int(rand() * len(row))]]
        dx = abs(a[0] - b[0])
        if dx < 0.25 or dx > 1.3:
            continue
        z = min(a[2], b[2]) - rnd(0.2, 0.5)
        g = rnd(0.3, 0.9)
        col = [g, g * 0.95, g * 0.93]
        put(CONN, [a[0], a[1], z], col, [0.0, 0.0, 0.0], rand(), 0.0)
        put(CONN, [b[0], b[1], z], col, [0.0, 0.0, 0.0], rand(), 0.0)
        made += 1

build_scene()

# --- Window & OpenGL 3.3 setup ---
W, H = 900, 900
pygame.init()
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
pygame.display.set_mode((W, H), pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE)
pygame.display.set_caption("Lily Point-Lines (Python GPU)")

ctx = moderngl.create_context()
ctx.enable(moderngl.PROGRAM_POINT_SIZE | moderngl.DEPTH_TEST)
ctx.depth_func = '<='
ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA

VS = """
#version 330
in vec3 aPos, aCol, aVec;
in vec2 aSF;
uniform mat3 uR;
uniform float uT, uF, uAsp, uPs, uAlpha, uBias, uHair;
out vec4 vC;

vec3 flow(vec3 p, float t) {
    return vec3(
        sin(p.y*1.9 + t*0.55) + 0.6*sin(p.z*3.1 + p.x*1.3 + t*0.37),
        sin(p.x*2.2 + t*0.47 + 1.7) + 0.6*sin(p.z*2.7 - t*0.41 + p.y*0.9),
        sin(p.x*2.9 + p.y*1.1 + t*0.43) + 0.6*sin(p.y*2.5 - t*0.52)
    );
}

void main() {
    float s = aSF.x, tip = aSF.y;
    vec3 p = aPos;
    p += 0.045 * flow(p, uT);
    p += 0.012 * flow(p*3.7 + 4.0, uT*1.9);
    p += 0.0035 * vec3(sin(uT*2.3 + s*90.0), cos(uT*2.9 + s*70.0), sin(uT*1.7 + s*50.0));
    vec3 hv = aVec * uHair * (0.7 + 0.5*sin(uT*1.4 + s*40.0));
    hv += length(aVec) * 0.4 * vec3(sin(uT*2.1 + s*61.0), cos(uT*1.7 + s*47.0), sin(uT*1.3 + s*29.0));
    p += tip * hv;
    vec3 q = uR * p;
    float w = 6.0 - q.z;
    gl_Position = vec4(q.x*uF/uAsp, (q.y + 0.22)*uF, (-q.z*0.15 - uBias)*w, w);
    gl_PointSize = uPs * 6.0 / w;
    vC = vec4(aCol, uAlpha * (1.0 - 0.45*tip));
}
"""

FS = """
#version 330
in vec4 vC;
out vec4 fragColor;
void main() {
    fragColor = vC;
}
"""

prog = ctx.program(vertex_shader=VS, fragment_shader=FS)

def make_vao(arr):
    data = np.array(arr, dtype='f4')
    vbo = ctx.buffer(data.tobytes())
    return ctx.vertex_array(prog, [(vbo, '3f 3f 3f 2f', 'aPos', 'aCol', 'aVec', 'aSF')])

vao_pts = make_vao(PTS)
vao_hair = make_vao(HAIR)
vao_conn = make_vao(CONN)

clock = pygame.time.Clock()
running = True
paused = False
t = 0.0
mx, my, mtx, mty = 0.0, 0.0, 0.0, 0.0

while running:
    dt = min(0.05, clock.tick(60) / 1000.0)
    if not paused:
        t += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.VIDEORESIZE:
            W, H = event.w, event.h
            ctx.viewport = (0, 0, W, H)
        elif event.type == pygame.MOUSEMOTION:
            mtx = event.pos[0] / max(1, W) * 2.0 - 1.0
            mty = event.pos[1] / max(1, H) * 2.0 - 1.0
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            paused = not paused

    mx += (mtx - mx) * 0.05
    my += (mty - my) * 0.05
    ay = math.sin(t * 0.23) * 0.10 + mx * 0.28
    ax = math.sin(t * 0.17 + 1.0) * 0.04 + my * 0.16
    cy, sy = math.cos(ay), math.sin(ay)
    cx, sx = math.cos(ax), math.sin(ax)
    R = np.array([cy, sx * sy, -cx * sy, 0.0, cx, sx, sy, -sx * cy, cx * cy], dtype='f4')

    asp = W / max(1, H)
    ctx.depth_mask = True
    ctx.clear(0.0, 0.0, 0.0, 1.0)

    prog['uR'].write(R.tobytes())
    prog['uT'].value = t
    prog['uAsp'].value = asp
    prog['uF'].value = min(6.0 / 2.0, 6.0 * asp / 1.8)
    prog['uPs'].value = max(1.6, min(H, W * 1.2) / 900.0 * 2.5)
    prog['uHair'].value = 1.0 + 0.45 * math.sin(t * 0.55)

    ctx.disable(moderngl.BLEND)
    ctx.depth_mask = True
    prog['uAlpha'].value = 1.0
    prog['uBias'].value = 0.0
    vao_pts.render(moderngl.POINTS)

    ctx.enable(moderngl.BLEND)
    ctx.depth_mask = False
    prog['uAlpha'].value = 0.2
    vao_conn.render(moderngl.LINES)

    prog['uAlpha'].value = 0.7
    prog['uBias'].value = 0.004
    vao_hair.render(moderngl.LINES)

    pygame.display.flip()

pygame.quit()
