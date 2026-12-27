"""한복 입은 핀 캐릭터 (EP.27 새해 인사 '핀들의 세배').
실제 핀보다 머리를 조금 키운 몸통에 저고리·동정·고름, 짧은 팔, 모자(갓·족두리·복건), 표정 6가지를 단다.
정면은 -y (볼러 쪽). 원점은 바닥 가운데. 키 0.40 (모자 빼고).
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import world as W

R = math.radians
PROF = [(0, 0), (.030, 0), (.046, .014), (.058, .06), (.0635, .11), (.060, .155), (.049, .195), (.037, .228), (.0335, .247),
        (.037, .268), (.0455, .296), (.0500, .325), (.0480, .355), (.038, .381), (.022, .396), (0, .400)]
HEAD_Z = .322


def _rad(z):
    for (r0, z0), (r1, z1) in zip(PROF[1:], PROF[2:]):
        if z0 <= z <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return .04


class B:
    """여러 모양을 재질 번호와 함께 메시 하나로 모은다."""
    def __init__(self):
        self.bm = bmesh.new(); self.mats = []

    def _m(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _tag(self, geom, m, smooth):
        i = self._m(m)
        fs = {f for v in geom["verts"] for f in v.link_faces}
        for f in fs:
            f.material_index = i; f.smooth = smooth

    def ball(self, loc, size, m, rot=(0, 0, 0)):
        M = Matrix.Translation(loc) @ W_rot(rot) @ Matrix.Diagonal((*size, 1))
        self._tag(bmesh.ops.create_uvsphere(self.bm, u_segments=20, v_segments=12, radius=1, matrix=M), m, True)

    def cube(self, loc, size, m, rot=(0, 0, 0)):
        M = Matrix.Translation(loc) @ W_rot(rot) @ Matrix.Diagonal((*size, 1))
        self._tag(bmesh.ops.create_cube(self.bm, size=1, matrix=M), m, False)

    def cone(self, loc, r1, r2, h, m, rot=(0, 0, 0), seg=28, sm=True):
        M = Matrix.Translation(loc) @ W_rot(rot)
        self._tag(bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h, matrix=M), m, sm)

    def tube(self, pts, r, m):
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b); d = b - a
            M = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            self._tag(bmesh.ops.create_cone(self.bm, cap_ends=True, segments=8, radius1=r, radius2=r, depth=d.length, matrix=M), m, True)
            self._tag(bmesh.ops.create_uvsphere(self.bm, u_segments=8, v_segments=6, radius=r, matrix=Matrix.Translation(b)), m, True)
        self._tag(bmesh.ops.create_uvsphere(self.bm, u_segments=8, v_segments=6, radius=r, matrix=Matrix.Translation(pts[0])), m, True)

    def done(self, name):
        me = bpy.data.meshes.new(name); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        return me


def W_rot(r):
    from mathutils import Euler
    return Euler(r).to_matrix().to_4x4()


def obj(name, me, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); W.coll().objects.link(o); o.location = loc
    if parent:
        o.parent = parent
    return o


INK = (28, 26, 32); RED = (206, 46, 52); PINK = (255, 150, 140)


def body_mesh(top, bottom):
    """몸통: 아래 치마·바지색, 위 저고리색, 목 빨간 줄, 얼굴은 흰 핀 그대로."""
    N = 36; v, f, mi = [], [], []
    zs = [(r, z) for r, z in PROF]
    for z in (.015, .125, .135, .205, .212, .236, .243, .252, .259):      # 색 경계를 또렷하게
        zs.append((_rad(z), z))
    zs = [zs[0]] + sorted(set(zs[1:]), key=lambda p: (p[1], p[0])) if False else [PROF[0], PROF[1]] + sorted(set(zs) - {PROF[0], PROF[1], PROF[-1]}, key=lambda p: p[1]) + [PROF[-1]]
    for r, z in zs:
        for k in range(N):
            a = 2 * math.pi * k / N; v.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(zs) - 1):
        zc = (zs[i][1] + zs[i + 1][1]) / 2
        m = 1 if .015 < zc < .125 else 3 if .125 < zc < .135 else 2 if zc < .205 and zc > .13 else 4 if .236 < zc < .243 or .252 < zc < .259 else 0
        for k in range(N):
            f.append((i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k)); mi.append(m)
    me = bpy.data.meshes.new("pinfolk"); me.from_pydata(v, [], f)
    for m in (W.mat((252, 252, 248), .28, .5), W.mat(bottom, .7), W.mat(top, .7), W.mat((250, 214, 90), .5), W.mat(RED, .35, .4)):
        me.materials.append(m)
    for p, m in zip(me.polygons, mi):
        p.material_index = m; p.use_smooth = True
    return me


def trim_mesh(ribbon):
    """동정(흰 깃)과 고름(리본)"""
    b = B(); wh = W.mat((255, 255, 255), .5); rb = W.mat(ribbon, .5)
    for k in (-1, 1):
        b.cube((.017 * k, -_rad(.187) + .001, .187), (.010, .008, .046), wh, (R(-22), R(38 * k), 0))
    y = -_rad(.155) - .003
    b.ball((.006, y, .158), (.010, .006, .009), rb)
    b.ball((-.010, y + .001, .164), (.014, .005, .007), rb, (0, R(20), 0))
    b.cube((.013, y - .001, .130), (.010, .005, .055), rb, (R(4), R(-12), 0))
    b.cube((-.001, y - .001, .134), (.009, .005, .046), rb, (R(4), R(8), 0))
    return b.done("trim")


def arm_mesh(top):
    """어깨에서 아래(-z)로 뻗은 소매 + 흰 손"""
    b = B(); t = W.mat(top, .7)
    b.cone((0, 0, -.030), .021, .013, .064, t)
    b.ball((0, 0, .0), (.013, .013, .013), t); b.cone((0, 0, -.060), .0225, .0215, .007, W.mat((255, 255, 255), .5))
    b.ball((0, 0, -.072), (.0145, .0145, .0145), W.mat((252, 252, 248), .3, .4))
    return b.done("arm")


def hat_mesh(kind):
    b = B(); K = W.mat((22, 22, 26), .45)
    if kind == "gat":            # 갓: 넓은 챙 + 원통 모자, 구슬 갓끈
        b.cone((0, 0, 0), .098, .096, .005, K, seg=40); b.cone((0, 0, .032), .043, .036, .062, K)
        b.cone((0, 0, .008), .0445, .0438, .008, W.mat((190, 40, 46), .5))
        for k in (-1, 1):
            for i in range(6):
                u = i / 5; b.ball(((.066 - .006 * u) * k, .004, -.010 - .085 * u), (.0046, .0046, .0085), W.mat((255, 200, 70) if i % 2 else (200, 60, 50), .3, .5))
        z = .368
    elif kind == "jok":          # 족두리: 검은 여섯모 관 + 구슬
        b.cone((0, 0, .016), .030, .038, .036, K, seg=6, sm=False)
        b.ball((0, 0, .042), (.010, .010, .010), W.mat((240, 70, 90), .25, .7))
        for i, c in enumerate(((90, 200, 130), (255, 214, 60), (240, 90, 110), (80, 160, 255), (255, 214, 60), (90, 200, 130))):
            a = R(60 * i - 90); b.ball((.036 * math.cos(a), .036 * math.sin(a), .020), (.0075,) * 3, W.mat(c, .25, .7))
        z = .388
    else:                        # 복건: 남색 두건 + 뒷자락 + 금빛 띠
        n = W.mat((38, 48, 104), .7); g = W.mat((250, 206, 80), .4)
        b.ball((0, .010, -.004), (.053, .050, .047), n); b.cube((0, .046, -.055), (.070, .012, .110), n, (R(-8), 0, 0))
        b.cone((0, .008, -.006), .0540, .0535, .010, g)
        z = .374
    me = b.done("hat_" + kind); return me, z


def face_mesh(kind):
    """표정: firm(결의) happy(웃음) wow(비명) nerv(식은땀) smug(여유) shut(눈 질끈) talk(말하는 입)"""
    b = B(); I = W.mat(INK, .3, .3); M = W.mat((150, 34, 46), .6); T = W.mat((255, 120, 120), .6); wh = W.mat((255, 255, 255), .3)
    hz = HEAD_Z

    def at(x, z, out=.0):        # 머리 표면 위 점
        r = _rad(z); return (x, -math.sqrt(max(1e-6, r * r - x * x)) - out, z)
    for k in (-1, 1):
        p = at(.0305 * k, hz - .012); b.ball(p, (.0085, .003, .0055), W.mat(PINK, .8), (0, 0, R(38 * k)))
    ex = .0185
    if kind in ("firm", "nerv", "talk", "nervtalk"):
        for k in (-1, 1):
            b.ball(at(ex * k, hz + .006), (.0062, .003, .0088), I, (0, 0, R(22 * k)))
            b.ball(at(ex * k - .002, hz + .010, .003), (.0019, .001, .0022), wh)
            br = -20 if not kind.startswith("nerv") else 20
            b.cube(at(ex * k, hz + .0235, .001), (.017, .004, .0042), I, (0, R(-br * k) * -1, R(22 * k)))
    elif kind in ("happy", "shut"):
        for k in (-1, 1):
            c = at(ex * k, hz + .006, .001); s = 1 if kind == "happy" else 0
            if s:
                pts = [(c[0] + .0085 * math.cos(a), c[1] + .003 * abs(math.cos(a)), c[2] - .003 + .0085 * math.sin(a)) for a in [R(x) for x in range(10, 171, 32)]]
                b.tube(pts, .0019, I)
            else:                # >  <
                b.tube([(c[0] + .008 * k, c[1] + .002, c[2] + .007), (c[0] - .005 * k, c[1], c[2]), (c[0] + .008 * k, c[1] + .002, c[2] - .007)], .0019, I)
    elif kind == "wow":
        for k in (-1, 1):
            b.ball(at(ex * k, hz + .009), (.0105, .004, .0125), wh, (0, 0, R(22 * k))); b.ball(at(ex * k, hz + .009, .003), (.0038, .003, .0045), I)
            b.cube(at(ex * k, hz + .031, .001), (.015, .004, .0038), I, (0, R(-20 * k), R(22 * k)))
    elif kind in ("smug", "smugtalk"):
        for k in (-1, 1):
            b.ball(at(ex * k, hz + .004), (.0062, .003, .0060), I, (0, 0, R(22 * k))); b.cube(at(ex * k, hz + .0105, .0015), (.0165, .005, .0040), I, (0, 0, R(22 * k)))
            b.cube(at(ex * k, hz + .024 + .004 * (k > 0), .001), (.015, .004, .0034), I, (0, R(-10 if k > 0 else 0), R(22 * k)))
    mz = hz - .020
    if kind == "firm":
        b.cube(at(0, mz, .001), (.015, .004, .0036), M)
    elif kind == "happy":
        b.ball(at(0, mz + .001), (.0110, .004, .0085), M); b.ball(at(0, mz - .003, .002), (.0065, .003, .0036), T)
    elif kind in ("talk", "smugtalk", "nervtalk"):
        b.ball(at(0, mz), (.0085, .004, .0078), M)
    elif kind == "wow":
        b.ball(at(0, mz - .004), (.0120, .005, .0160), M); b.ball(at(0, mz - .012, .002), (.0075, .003, .0050), T)
    elif kind in ("nerv", "shut"):
        c = at(0, mz, .001); b.tube([(-.012 + .006 * i, c[1] + .0008 * abs(i - 2), mz + (.0025 if i % 2 else -.0025)) for i in range(5)], .0017, M)
    if kind in ("nerv", "nervtalk"):
            d = W.mat((110, 190, 255), .1, .8, .25); p = at(.036, hz + .020, .003); b.ball(p, (.0058, .0045, .0078), d); b.cone((p[0], p[1], p[2] + .0095), .0042, .0002, .010, d)
    elif kind == "smug":
        c = at(0, mz, .001); b.tube([(-.009, c[1] + .001, mz - .001), (0, c[1], mz - .002), (.010, c[1] + .001, mz + .005)], .0018, M)
    return b.done("face_" + kind)


KINDS = ("firm", "happy", "wow", "nerv", "smug", "shut", "talk", "smugtalk", "nervtalk")
# (저고리, 치마·바지, 고름, 모자)
LOOK = [((58, 74, 150), (236, 236, 240), (30, 36, 80), "gat"), ((240, 110, 140), (96, 60, 130), (90, 40, 110), "jok"), ((96, 190, 150), (60, 80, 140), (200, 50, 60), "bok"),
        ((250, 196, 70), (200, 50, 70), (200, 40, 60), "jok"), ((120, 90, 190), (230, 230, 236), (60, 40, 110), "gat"), ((255, 130, 60), (50, 110, 120), (30, 80, 90), "bok"),
        ((110, 180, 240), (240, 240, 244), (40, 80, 150), "gat"), ((255, 170, 190), (190, 40, 70), (180, 40, 70), "jok"), ((170, 210, 90), (90, 60, 110), (90, 50, 100), "bok"),
        ((214, 60, 60), (40, 44, 60), (250, 206, 80), "gat")]
_F = {}


class PinFolk:
    def __init__(self, i, scale=1.0):
        top, bot, rib, hat = LOOK[i]
        self.i = i; self.root = W.empty(f"pf{i}", (0, 0, -9)); self.tilt = W.empty(f"pt{i}", (0, 0, 0), self.root)
        self.body = obj(f"pb{i}", body_mesh(top, bot), self.tilt); obj(f"ptr{i}", trim_mesh(rib), self.tilt)
        am = arm_mesh(top); self.arm = {k: obj(f"pa{i}{k}", am, self.tilt, (.047 * k, -.004, .196)) for k in (-1, 1)}
        for a in self.arm.values():
            a.scale = (1.25,) * 3
        hm, self.hz = hat_mesh(hat); self.hat = obj(f"ph{i}", hm, self.tilt, (0, 0, self.hz)); self.hat_kind = hat
        self.faces = {}
        for k in KINDS:
            if k not in _F:
                _F[k] = face_mesh(k)
            self.faces[k] = obj(f"pface{i}{k}", _F[k], self.tilt)
        self.set_face("firm"); self.reset()

    def set_face(self, kind):
        for k, o in self.faces.items():
            o.hide_render = k != kind

    def reset(self, loc=(0, 0, -9), rz=0.0, scale=1.0):
        self.root.location = loc; self.root.rotation_mode = "XYZ"; self.root.rotation_euler = (0, 0, rz); self.root.scale = (scale,) * 3
        self.tilt.location = (0, 0, 0); self.tilt.rotation_mode = "XYZ"; self.tilt.rotation_euler = (0, 0, 0); self.tilt.scale = (1, 1, 1)
        self.hat.parent = self.tilt; self.hat.location = (0, 0, self.hz); self.hat.rotation_euler = (0, 0, 0)
        self.arms(8, 8)

    def arms(self, l, r, fwd=0.0):
        """팔 벌림(도), 앞으로 든 각(도). 왼쪽 = +x"""
        self.arm[1].rotation_euler = (R(-fwd), R(-l - 12), 0); self.arm[-1].rotation_euler = (R(-fwd), R(r + 12), 0)

    def squash(self, s):
        self.tilt.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s)

    def bow(self, k):
        """세배. k 0(서 있음) → 1(앞으로 납작 엎드림: 이마가 바닥에, 두 팔은 앞으로)"""
        a = R(98) * k
        # 배(반지름 .0635, 높이 .11)가 바닥에 닿게 앞쪽 아래 모서리를 축으로 넘어간다
        self.tilt.rotation_euler = (a, 0, 0)
        py = -.046 * min(1, k * 1.5); px = Vector((0, py, 0))
        rot = Matrix.Rotation(a, 3, "X") @ px
        lift = .034 * math.sin(math.pi / 2 * max(0, (k - .5) * 2)) if k > .5 else 0
        self.tilt.location = (px.x - rot.x, px.y - rot.y, px.z - rot.z + lift * 1.35)
        f = 8 + 165 * k
        self.arm[1].rotation_euler = (R(-f), R(-20 + 52 * k), 0); self.arm[-1].rotation_euler = (R(-f), R(20 - 52 * k), 0)
        if self.hat_kind == "gat":      # 갓은 챙이 넓어서 뒤로 젖혀진다
            self.hat.rotation_euler = (R(-52 * k), 0, 0); self.hat.location = (0, .040 * k, self.hz + .012 * k)
