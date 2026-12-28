"""볼링공 행성의 파괴 연출: 무너지는 빌딩, 갈라지는 도로, 떠오르는 자동차, 먼지·파편, 번개, 대기권 불빛."""
import math
import random

import bpy
from mathutils import Matrix, Vector

import ball_city as C
import world as W

RP = C.RP; FAR = (0, 0, -99); R = math.radians


def _obj(mesh, name, parent=None):
    o = mesh.done(name); o.parent = parent; return o


class Tower:
    """아래 몸통 + 부러지는 윗부분. set(br) 0 멀쩡함 → 1 무너짐"""
    N = 0

    def __init__(self, x, y, h, w, parent, seed=0):
        Tower.N += 1; r = random.Random(seed * 31 + Tower.N); self.h, self.w, self.cut = h, w, h * r.uniform(.42, .58); self.base = C.frame_top(x, y); self.side = -1 if x > 0 else 1; self.r = r
        f = r.choice(("f0", "f2", "f4", "f1", "f0")); d = w * r.uniform(.8, 1.1); I = Matrix.Identity(4); q = C.rect(w, d); self.parent = parent
        a = C.Mesh(); a.prism(I, q, q, -.3, self.cut, f, "dark"); n = 5                    # 부러진 단면: 들쭉날쭉한 철근과 벽
        for i in range(n):
            a.box(I, ((i / (n - 1) - .5) * w * .85, r.uniform(-.35, .35) * d, self.cut), (w * .12, d * .12, r.uniform(.02, .10)), "roof")
        b = C.Mesh(); z = -self.cut; k = r.random(); H = h - self.cut
        if k < .4:
            b.prism(I, q, q, 0, H * .72, f, "roof"); q2 = C.rect(w, d, .66); b.prism(I, q2, q2, H * .72, H, f, "roof"); b.box(I, (0, 0, H), (.012, .012, h * .15), "white"); b.box(I, (0, 0, H + h * .15), (.024, .024, .024), "red")
        elif k < .7:
            b.prism(I, q, q, 0, H, f, "roof"); b.box(I, (w * .15, d * .1, H), (w * .35, d * .3, .05), "white"); b.box(I, (-w * .2, -d * .1, H), (.014, .014, .16), "white"); b.box(I, (-w * .2, -d * .1, H + .16), (.022, .022, .022), "red")
        else:
            b.prism(I, q, C.rect(w, d, .55), 0, H, f, "white"); b.prism(I, C.rect(w, d, .3), C.rect(w, d, .03), H, H + h * .2, "white", "white")
        self.lo, self.up = _obj(a, f"twl{Tower.N}", parent), _obj(b, f"twu{Tower.N}", parent); self.ax = r.uniform(-.5, .5); self.seed = r.random(); self.set(0)

    def set(self, br, T=0.0):
        br = max(0.0, br); q = min(1.0, br); s = self.side; j = .010 * math.sin(T * 47 + self.seed * 9) * (1 if 0 < br < 1 else 0)
        self.lo.matrix_local = self.base @ Matrix.Translation((j, 0, -.10 * q)) @ Matrix.Rotation(R(5 * q * s), 4, "Y")
        if br >= 1.0:
            self.up.location = FAR; self.up.hide_render = True; return
        self.up.hide_render = False; a = q ** 1.7
        self.up.matrix_local = self.base @ Matrix.Translation((s * .42 * a, self.ax * .3 * a, self.cut - .06 * q - self.cut * .95 * q ** 2.6)) @ Matrix.Rotation(R(82 * a * s), 4, "Y") @ Matrix.Rotation(R(26 * a * self.ax), 4, "X")

    def world(self, z):
        return self.parent.matrix_world @ self.base @ Vector((0, 0, z))


class FX:
    """프레임마다 begin → puff/chunk → end. 먼지와 파편을 돌려 쓴다."""

    def __init__(self, np_=130, nc=150, seed=5):
        r = random.Random(seed); self.r = r; self.P, self.K = [], []
        cols = [(92, 62, 60), (118, 82, 74), (70, 46, 50)]
        for i in range(np_):
            o = W.sphere(FAR, 1.0, cols[i % 3], .95, 0, seg=14); self.P.append(o)
        cc = [(96, 100, 116), (150, 152, 160), (60, 66, 84), (170, 70, 20), (52, 54, 62)]
        for i in range(nc):
            a, b, c = r.uniform(.5, 1.2), r.uniform(.4, 1.0), r.uniform(.3, .9); o = W.box(FAR, (a, b, c), cc[i % 5], .04); self.K.append(o)

    def begin(self):
        self.ip = self.ik = 0

    def puff(self, p, s, sq=.8):
        if self.ip < len(self.P) and s > .002:
            o = self.P[self.ip]; o.location = p; o.scale = (s, s, s * sq); self.ip += 1

    def chunk(self, p, s, rot):
        if self.ik < len(self.K) and s > .001:
            o = self.K[self.ik]; o.location = p; o.scale = (s,) * 3; o.rotation_euler = rot; self.ik += 1

    def end(self):
        for o in self.P[self.ip:] + self.K[self.ik:]:
            o.location = FAR

    def collapse(self, tw, br, seed, up=(0, 0, 1)):
        """무너지는 빌딩에서 나오는 먼지와 파편. br 은 1 을 넘어도 된다(먼지가 남음)"""
        if br <= 0 or br > 2.6:
            return
        r = random.Random(seed); U = Vector(up); b = tw.world(0); c = tw.world(tw.cut); sx = tw.side
        for i in range(9):
            a = r.uniform(0, 6.28); g = max(0, br - r.uniform(0, .35)); q = 1 - math.exp(-g * 2.2); s = (.05 + .16 * q) * max(0, 1 - g / 2.5) * r.uniform(.6, 1.2)
            self.puff(b + Vector((math.cos(a) * .32 * q + sx * .16 * q, math.sin(a) * .22 * q, 0)) + U * (.03 + .16 * q * r.random()), s)
        for i in range(4):
            g = max(0, br - .05 * i); self.puff(c + Vector((sx * .14 * g, r.uniform(-.08, .08), 0)) - U * (.10 * g * g), .10 * min(1, g * 5) * max(0, 1 - g / 1.4) * r.uniform(.7, 1.2))
        for i in range(11):
            g = max(0, br - r.uniform(0, .25)); v = Vector((sx * r.uniform(.1, .75), r.uniform(-.5, .3), 0)); h = tw.cut + r.uniform(0, tw.h - tw.cut) * .8 + r.uniform(.1, .5) * g - 1.5 * g * g
            if g > 0 and h > -.02:
                self.chunk(b + v * g + U * h, r.uniform(.025, .075), (g * 7 * r.random(), g * 9 * r.random(), r.random() * 6))


class Cracks:
    """도로와 볼 표면이 갈라지며 안쪽 붉은 불빛이 샌다. set(g) 0~1. 가지를 치는 들쭉날쭉한 금."""

    def __init__(self, parent, seed=12):
        r = random.Random(seed); self.r = r; self.seg = []; self.par = parent; self.hot = W.mat((255, 58, 14), .6, emit=2.6); self.dk = W.mat((16, 9, 13), .95)
        for x, y, a, L, w in ((.30, 1.9, -1.9, 2.2, .030), (.0, .75, -.55, 1.0, .018), (-.05, .55, -2.7, .9, .018), (.12, -.15, -1.35, 1.5, .022), (-.30, 1.2, 2.9, .9, .016), (.25, .1, .1, .9, .016), (-.25, -.5, -2.4, 1.0, .018), (.2, -1.0, -.6, .8, .016)):
            self.line(x, y, a, L, w, 0.0, 2)

    def line(self, x, y, a, L, w, g0, depth):
        r = self.r; n = max(5, int(L / .075)); st = L / n; pts = [(x, y)]; b = a
        for i in range(n):
            b = a + r.uniform(-.95, .95); x += math.cos(b) * st; y += math.sin(b) * st; pts.append((x, y)); a += r.uniform(-.12, .12)
            if depth and r.random() < .20:
                self.line(x, y, a + r.choice((-1, 1)) * r.uniform(.6, 1.2), L * r.uniform(.22, .42), w * .6, g0 + (1 - g0) * i / n, depth - 1)
        m = len(pts); W1 = [w * (1 - .88 * i / (m - 1)) * r.uniform(.45, 1.35) for i in range(m)]; W2 = [q * 1.35 + .007 * r.uniform(.4, 1.8) for q in W1]
        for wd, mt, h in ((W2, self.dk, .0355), (W1, self.hot, .0375)):
            side = []
            for i in range(m):
                p, q = pts[max(0, i - 1)], pts[min(m - 1, i + 1)]; dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l, dx / l; side.append((C.direc(pts[i][0] + nx * wd[i], pts[i][1] + ny * wd[i]) * (RP + h), C.direc(pts[i][0] - nx * wd[i], pts[i][1] - ny * wd[i]) * (RP + h)))
            for i in range(0, m - 1, 2):
                k = min(m - 1, i + 2); v = [tuple(c) for s_ in side[i:k + 1] for c in s_]; f = [(2 * t, 2 * t + 1, 2 * t + 3, 2 * t + 2) for t in range(k - i)]; me = bpy.data.meshes.new("crk"); me.from_pydata(v, [], f); me.materials.append(mt); o = bpy.data.objects.new("crk", me); W.coll().objects.link(o); o.parent = self.par; self.seg.append((g0 + (1 - g0) * i / m, o))

    def set(self, g):
        for t0, o in self.seg:
            o.hide_render = t0 >= g


class Cars:
    def __init__(self, parent, seed=6):
        self.c = []; r = random.Random(seed)
        for x, y, a, c in ((-.25, .95, .12, "c0"), (.25, 1.12, 2.9, "c2"), (-.20, 1.85, .1, "c1"), (.22, 2.2, 3.3, "c3"), (.62, .10, -.5, "c1"), (-.60, .36, .35, "c3"), (.18, .55, .3, "c0")):
            m = C.Mesh(); C.car(m, Matrix.Translation((0, 0, -.045)), c); o = _obj(m, "car", parent); self.c.append((o, C.frame_top(x, y, a, .032 + .045), [r.uniform(-1, 1) for _ in range(4)], r.uniform(0, .35)))

    def set(self, t, h=1.0):
        """t 초 동안 떠오른 정도 (0 이면 도로 위)"""
        for o, M, q, dl in self.c:
            g = max(0, t - dl); o.matrix_local = M @ Matrix.Translation((q[2] * .12 * g, 0, h * (.34 * g + .10 * g * g) * (.8 + .3 * q[3]))) @ Matrix.Rotation(q[0] * 1.5 * g, 4, "X") @ Matrix.Rotation(q[1] * 1.2 * g, 4, "Y") @ Matrix.Rotation(q[2] * .8 * g, 4, "Z")


class Bolts:
    """하늘에서 빌딩으로 떨어지는 번개 (3D)"""

    def __init__(self, seed=8):
        r = random.Random(seed); self.b = []; m = W.mat((255, 170, 160), .5, emit=26.0)
        for (x, y, z) in ((-1.5, 2.6, 4.6), (1.35, 2.3, 4.7), (-.4, 3.6, 4.2), (2.2, 3.4, 4.0)):
            cu = bpy.data.curves.new("bolt", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .015; cu.bevel_resolution = 1

            def path(p, d, n, w):
                pts = [p.copy()]
                for i in range(n):
                    p = p + d + Vector((r.uniform(-w, w), r.uniform(-w, w) * .4, 0)); pts.append(p.copy())
                s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
                for q, v in zip(s.points, pts):
                    q.co = (*v, 1)
                for i, q in enumerate(s.points):
                    q.radius = 1.25 - .8 * i / len(pts)
                return pts
            top = Vector((x + r.uniform(-.8, .8), y + .4, z + 5.2)); d = (Vector((x, y, z)) - top) / 15; main = path(top, d, 15, .26)
            for k in (4, 7, 10):
                path(main[k], Vector((r.choice((-1, 1)) * .22, 0, -.20)), 5, .13)
            o = bpy.data.objects.new("bolt", cu); cu.materials.append(m); W.coll().objects.link(o); o.hide_render = True; self.b.append(o)

    def set(self, k, i):
        for j, o in enumerate(self.b):
            o.hide_render = not (k > .45 and j == i % len(self.b))


def heat_shell(parent, r=RP * 1.02):
    """대기에 들어온 볼 가장자리가 붉게 달아오른다"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.parent = parent
    m = bpy.data.materials.new("heat"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links; N = nt.nodes.new
    out, mx, tr, em, lw, pw, mu = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeLayerWeight"), N("ShaderNodeMath"), N("ShaderNodeMath")
    pw.operation = "POWER"; pw.inputs[1].default_value = 3.4; mu.operation = "MULTIPLY"; mu.inputs[1].default_value = .85; mu.use_clamp = True; em.inputs[0].default_value = W.srgb((255, 62, 24)); em.inputs[1].default_value = 2.2
    L.new(lw.outputs["Facing"], pw.inputs[0]); L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); o.data.materials.append(m); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    return o, mu


def flash(T, times):
    """번개 세기 0~1 (두 번 깜빡임)과 번호"""
    k = 0.0; n = 0
    for i, a in enumerate(times):
        for d, g in ((0, 1.0), (.10, .75)):
            q = T - a - d
            if 0 <= q < .5:
                v = g * math.exp(-q / .055)
                if v > k:
                    k, n = v, i
    return k, n
