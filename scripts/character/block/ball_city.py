"""볼링공 행성의 현대 도시와 숲. 볼 하나의 도시·숲·도로·자동차를 메시 하나로 만든다(물체 수가 적어 빠르다).
city(name, spec, seed, avoid)  spec: [("city"|"forest", 방향, 반지름(표면 거리), 밀도)] / avoid(방향) 이 True 면 비워 둔다."""
import math
import os
import random
import tempfile

import bpy
from mathutils import Matrix, Vector

import world as W

RP = 4.0


def _tex():
    from PIL import Image, ImageDraw
    d = tempfile.mkdtemp(); out = []
    rnd = random.Random(7)
    looks = [((34, 58, 92), (96, 150, 196), 2, 3), ((206, 208, 214), (70, 92, 120), 7, 9), ((58, 62, 78), (128, 140, 160), 5, 2), ((176, 120, 96), (60, 60, 70), 8, 9), ((22, 74, 86), (90, 180, 186), 2, 6)]
    for i, (wall, glass, gx, gy) in enumerate(looks):           # 창문 8x8 칸. 색 그림과 불 켜진 창 그림
        c = Image.new("RGB", (256, 256), wall); e = Image.new("RGB", (256, 256), (0, 0, 0)); dc, de = ImageDraw.Draw(c), ImageDraw.Draw(e)
        for y in range(8):
            for x in range(8):
                b = (x * 32 + gx, y * 32 + gy, x * 32 + 31 - gx, y * 32 + 31 - gy); k = rnd.uniform(.75, 1.15); lit = rnd.random() < .42
                g = (255, 214, 140) if lit else tuple(min(255, int(v * k)) for v in glass); dc.rectangle(b, fill=g)
                if lit:
                    de.rectangle(b, fill=rnd.choice([(255, 206, 120), (255, 226, 170), (255, 190, 100)]))
        c.save(f"{d}/c{i}.png"); e.save(f"{d}/e{i}.png"); out.append((f"{d}/c{i}.png", f"{d}/e{i}.png"))
    g = Image.new("RGB", (512, 512), (128, 130, 138)); dg = ImageDraw.Draw(g)      # 도시 바닥: 블록과 도로
    for a in range(0, 512, 256):
        for b in range(0, 512, 256):
            dg.rectangle((a, b, a + 255, b + 255), fill=(62, 64, 74)); dg.rectangle((a + 34, b + 34, a + 221, b + 221), fill=rnd.choice([(150, 152, 160), (132, 160, 120), (164, 160, 156)]))
            for q in range(0, 256, 40):
                dg.rectangle((a + q, b + 14, a + q + 20, b + 18), fill=(236, 220, 150)); dg.rectangle((a + 14, b + q, a + 18, b + q + 20), fill=(236, 220, 150))
    g.save(f"{d}/g.png"); return out, f"{d}/g.png"


def _facade(name, c, e, rough=.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(c); nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if e:
        t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(e); nt.links.new(t2.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.1
    return m


M = {}


def mats():
    if not M:
        fs, g = _tex()
        for i, (c, e) in enumerate(fs):
            M[f"f{i}"] = _facade(f"facade{i}", c, e)
        M["ground"] = _facade("cityground", g, None, .8); M["roof"] = W.mat((120, 124, 134), .8); M["white"] = W.mat((236, 238, 242), .5); M["dark"] = W.mat((50, 54, 66), .6)
        M["red"] = W.mat((255, 50, 40), .5, emit=6.0); M["road"] = W.mat((58, 60, 70), .85); M["line"] = W.mat((246, 236, 200), .7); M["walk"] = W.mat((168, 170, 178), .85)
        M["trunk"] = W.mat((112, 76, 50), .9); M["g0"] = W.mat((44, 128, 78), .85); M["g1"] = W.mat((66, 158, 92), .85); M["g2"] = W.mat((30, 100, 70), .85); M["grass"] = W.mat((92, 160, 84), .9)
        M["c0"] = W.mat((255, 200, 40), .3, .5); M["c1"] = W.mat((226, 60, 56), .3, .5); M["c2"] = W.mat((240, 242, 246), .3, .5); M["c3"] = W.mat((60, 120, 230), .3, .5); M["glass"] = W.mat((36, 46, 62), .15, .5); M["lampw"] = W.mat((255, 240, 200), .4, emit=4.0)
    return M


class Mesh:
    def __init__(self):
        self.v, self.f, self.m, self.uv, self.names = [], [], [], [], []

    def mi(self, n):
        if n not in self.names:
            self.names.append(n)
        return self.names.index(n)

    def face(self, pts, mat, uv=None):
        i = len(self.v); self.v += [tuple(p) for p in pts]; self.f.append(tuple(range(i, i + len(pts)))); self.m.append(self.mi(mat)); self.uv += uv or [(0, 0)] * len(pts)

    def prism(self, T, ring0, ring1, z0, z1, side, cap, u=2.2):
        """아래 윤곽 ring0 (z0) → 위 윤곽 ring1 (z1) 기둥. 옆면은 창문 그림이 크기에 맞게 반복된다."""
        n = len(ring0); s = 0
        for k in range(n):
            a, b = ring0[k], ring0[(k + 1) % n]; c, d = ring1[(k + 1) % n], ring1[k]; l = math.hypot(b[0] - a[0], b[1] - a[1]); q = max(1, round(l * u * 8)) / 8
            self.face([T @ Vector((*a, z0)), T @ Vector((*b, z0)), T @ Vector((*c, z1)), T @ Vector((*d, z1))], side, [(s, z0 * u), (s + q, z0 * u), (s + q, z1 * u), (s, z1 * u)]); s += q
        self.face([T @ Vector((*p, z1)) for p in ring1], cap)

    def box(self, T, c, s, mat):
        x, y, z = c; a, b, h = s[0] / 2, s[1] / 2, s[2]; r = [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)]; self.prism(T, r, r, z, z + h, mat, mat)

    def done(self, name):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); MM = mats()
        for n in self.names:
            me.materials.append(MM[n])
        me.polygons.foreach_set("material_index", self.m); ul = me.uv_layers.new(name="uv"); ul.data.foreach_set("uv", [c for p in self.uv for c in p]); me.update()
        o = bpy.data.objects.new(name, me); W.coll().objects.link(o); return o


def frame(d, ang=0.0, h=0.0):
    d = Vector(d).normalized(); a = Vector((0, 0, 1)) if abs(d.z) < .92 else Vector((0, 1, 0)); y = (a - d * a.dot(d)).normalized(); x = y.cross(d)
    M3 = Matrix((x, y, d)).transposed() @ Matrix.Rotation(ang, 3, "Z"); return Matrix.Translation(d * (RP + h)) @ M3.to_4x4()


def rect(w, d, k=1.0):
    return [(-w / 2 * k, -d / 2 * k), (w / 2 * k, -d / 2 * k), (w / 2 * k, d / 2 * k), (-w / 2 * k, d / 2 * k)]


def tower(b, T, h, w, r):
    """현대 건물 7종"""
    k = r.random(); d = w * r.uniform(.75, 1.15); f = lambda *o: r.choice(o); B0 = -.30     # noqa: E731
    if h < .55:                                                # 낮은 상가
        q = rect(w, d); b.prism(T, q, q, B0, h, f("f1", "f3", "f0"), "roof"); b.box(T, (w * .15, d * .1, h), (w * .3, d * .3, .05), "white"); return
    if k < .24:                                                # 유리 커튼월 + 꼭대기 층 물림
        q, m = rect(w, d), f("f0", "f4"); b.prism(T, q, q, B0, h * .86, m, "roof"); q = rect(w, d, .72); b.prism(T, q, q, h * .86, h, m, "roof"); b.box(T, (0, 0, h), (.012, .012, h * .16), "white"); b.box(T, (0, 0, h * 1.16), (.024, .024, .024), "red")
    elif k < .42:                                              # 계단식 초고층 + 첨탑
        z = B0
        for q_, top in ((1, .42), (.78, .68), (.56, .86), (.34, .97)):
            q = rect(w, d, q_); b.prism(T, q, q, z, h * top, "f2", "roof"); z = h * top
        q0 = rect(w, d, .16); q1 = rect(w, d, .02); b.prism(T, q0, q1, z, h * 1.28, "white", "white"); b.box(T, (0, 0, h * 1.28), (.022, .022, .022), "red")
    elif k < .56:                                              # 위로 갈수록 좁아지는 탑
        q0, q1 = rect(w, w), rect(w, w, .42); b.prism(T, q0, q1, B0, h, f("f4", "f0"), "white"); q2 = rect(w, w, .03); b.prism(T, rect(w, w, .30), q2, h, h * 1.20, "white", "white")
    elif k < .68:                                              # 둥근 타워
        c = [(w * .52 * math.cos(math.pi * i / 8), w * .52 * math.sin(math.pi * i / 8)) for i in range(16)]; b.prism(T, c, c, B0, h, f("f0", "f4"), "roof"); c2 = [(x * .6, y * .6) for x, y in c]; b.prism(T, c2, c2, h, h + .06, "white", "roof")
    elif k < .80:                                              # 비스듬히 잘린 꼭대기
        q = rect(w, d); b.prism(T, q, q, B0, h * .85, "f0", "roof"); a = [T @ Vector((*p, h * .85)) for p in q]; t = [T @ Vector((*q[2], h)), T @ Vector((*q[3], h))]
        b.face([a[0], a[1], t[0], t[1]], "glass"); b.face([a[1], a[2], t[0]], "white"); b.face([a[3], a[0], t[1]], "white"); b.face([a[2], a[3], t[1], t[0]], "f0", [(0, 0), (1, 0), (1, .4), (0, .4)])
    else:                                                      # 아파트 (판상형 두 동)
        for s in (-1, 1):
            q = [(x + s * w * .30, y) for x, y in rect(w * .42, d * 1.15)]; hh = h * (.80 if s > 0 else .70); b.prism(T, q, q, B0, hh, "f1", "roof"); b.box(T, (s * w * .30, 0, hh), (w * .20, d * .3, .05), "white")
    if k < .8 and h > .7:                                      # 옥상 설비
        b.box(T, (w * .22, -d * .2, h * (.86 if k < .24 else .42 if k < .42 else 0)), (w * .16, w * .12, .04), "white") if k < .42 else None


def conifer(b, T, s, r):
    c = r.choice(("g0", "g1", "g2")); ring = lambda q: [(q * math.cos(math.pi * i / 3), q * math.sin(math.pi * i / 3)) for i in range(6)]      # noqa: E731
    b.prism(T, ring(.018 * s), ring(.014 * s), -.03, .09 * s, "trunk", "trunk")
    for z, q in ((.06, .105), (.16, .082), (.25, .058)):
        b.prism(T, ring(q * s), ring(.004), z * s, (z + .15) * s, c, c)


def roundtree(b, T, s, r):
    c = r.choice(("g0", "g1")); ring = lambda q: [(q * math.cos(math.pi * i / 4), q * math.sin(math.pi * i / 4)) for i in range(8)]     # noqa: E731
    b.prism(T, ring(.018 * s), ring(.014 * s), -.03, .12 * s, "trunk", "trunk"); z = .10 * s
    for q0, q1, h in ((.05, .10, .05), (.10, .10, .06), (.10, .05, .05)):
        b.prism(T, ring(q0 * s), ring(q1 * s), z, z + h * s, c, c); z += h * s


def car(b, T, c):
    b.box(T, (0, 0, .012), (.095, .20, .040), c); b.box(T, (0, .008, .052), (.080, .105, .034), "glass"); b.box(T, (0, .008, .086), (.074, .090, .005), c)
    for k in (-1, 1):
        b.box(T, (.032 * k, -.101, .030), (.018, .004, .012), "lampw"); b.box(T, (.032 * k, .101, .030), (.018, .004, .012), "red")
        for y in (-.062, .062):
            b.box(T, (.042 * k, y, 0), (.014, .040, .030), "dark")


def cap(b, d, rad, mat, h, avoid=None, tile=1.0, n=10, m=36, wob=0.0, r=None):
    """볼 표면에 붙는 둥근 땅"""
    T = frame(d); E = Matrix.Translation(-Vector(d).normalized() * RP) @ T; ph = [r.uniform(0, 6) for _ in range(3)] if r else (0, 0, 0)

    def P(i, k):
        a = 2 * math.pi * k / m; q = rad * i / n * (1 + wob * (.5 * math.sin(3 * a + ph[0]) + .3 * math.sin(5 * a + ph[1]))); th = q / RP; x, y = math.sin(th) * math.cos(a), math.sin(th) * math.sin(a)
        rr = RP + (h if i < n else -.01); return (T.to_3x3() @ Vector((x, y, math.cos(th)))) * rr, (q * math.cos(a) / tile, q * math.sin(a) / tile)
    for i in range(n):
        for k in range(m):
            q = [P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)] if i else [P(0, 0), P(1, k), P(1, k + 1)]
            c = sum((p for p, _ in q), Vector()) / len(q)
            if avoid and avoid(c.normalized()):
                continue
            b.face([p for p, _ in q], mat, [u for _, u in q])


def direc(x, y):
    a = math.hypot(x, y) / RP
    if a < 1e-6:
        return Vector((0, 0, 1))
    s = math.sin(a) / math.hypot(x, y); return Vector((x * s, y * s, math.cos(a)))


def strip(b, x0, x1, y0, y1, h, mat, step=.12):
    """꼭대기 근처 표면을 따라 놓인 길쭉한 띠 (도로·차선·인도)"""
    n = max(1, int((y1 - y0) / step)); m = max(1, int((x1 - x0) / .15))
    for i in range(n):
        for j in range(m):
            a, c = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; u, v = x0 + (x1 - x0) * j / m, x0 + (x1 - x0) * (j + 1) / m
            b.face([direc(p, q) * (RP + h) for p, q in ((u, a), (v, a), (v, c), (u, c))], mat)


def city(name, spec, seed=1, avoid=None, avenue=False, front=None):
    r = random.Random(seed); b = Mesh(); av = avoid or (lambda d: False); used = []
    for kind, d, rad, dens in spec:
        d = Vector(d).normalized(); cap(b, d, rad, "ground" if kind == "city" else "grass", .010 if kind == "city" else .016, av, .55, wob=.18, r=r); T = frame(d); n = int(dens * rad * rad)
        for _ in range(n * 6):
            if n <= 0:
                break
            q = rad * math.sqrt(r.random()) * .92; a = r.uniform(0, 2 * math.pi); th = q / RP; p = T.to_3x3() @ Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))
            if av(p):
                continue
            if kind == "city":
                w = r.uniform(.17, .30); h = max(.22, (1.0 - .62 * q / rad) * r.uniform(.55, 1.45)); gap = w * .72 + .10
            else:
                w = .1; h = 0; gap = .085
            if any((p - u).length * RP < gap + g for u, g in used):
                continue
            used.append((p, gap - (.06 if kind == "city" else .02))); n -= 1; F = frame(p, r.choice((0, .5, 1)) * math.pi / 2 + (0 if kind == "city" else r.random()))
            if kind == "city":
                tower(b, F, h, w, r)
            else:
                (conifer if r.random() < .78 else roundtree)(b, F, r.uniform(.8, 1.7), r)
    if avenue:                                                 # 핀들이 도망치는 큰길 (+y 도심 → -y 카메라 쪽)
        strip(b, -.47, .47, -3.2, 3.4, .022, "walk"); strip(b, -.41, .41, -3.2, 3.4, .030, "road")
        for y in range(-14, 15):
            strip(b, -.012, .012, y * .22, y * .22 + .12, .034, "line")
        for x in (-.375, .375):
            strip(b, x - .006, x + .006, -3.2, 3.4, .034, "c0")
        for i in range(5):                                     # 횡단보도
            strip(b, -.34 + .15 * i, -.34 + .15 * i + .08, 1.30, 1.50, .034, "line")
        for x, y, a, c in ((-.25, .95, .12, "c0"), (.25, 1.12, 2.9, "c2"), (-.20, 1.85, .1, "c1"), (.22, 2.2, 3.3, "c3"), (.62, .10, -.5, "c1"), (-.60, .36, .35, "c3")):
            car(b, frame_top(x, y, a, .032), c)
        for y in (-.5, .45, 1.2, 2.0):                         # 가로등
            for x in (-.50, .50):
                T = frame_top(x, y, 0, .02); b.box(T, (0, 0, 0), (.018, .018, .44), "dark"); b.box(T, (-.06 * (1 if x > 0 else -1), 0, .43), (.13, .022, .014), "dark"); b.box(T, (-.11 * (1 if x > 0 else -1), 0, .418), (.045, .024, .012), "lampw")
    for x, y, h, w in (front or ()):                           # 자리를 직접 정한 건물
        p = direc(x, y); tower(b, frame_top(x, y, 0, 0), h, w, r); used.append((p, w))
    return b.done(name)


def frame_top(x, y, ang=0.0, h=0.0):
    d = direc(x, y); yv = Vector((0, 1, 0)); yv = (yv - d * yv.dot(d)).normalized(); xv = yv.cross(d)
    return Matrix.Translation(d * (RP + h)) @ (Matrix((xv, yv, d)).transposed() @ Matrix.Rotation(ang, 3, "Z")).to_4x4()
