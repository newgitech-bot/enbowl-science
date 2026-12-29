"""3D 오일 레인 (금요일 '오일패턴 공략' 공통 모듈, 2027-01-01 EP.29 에서 처음 만듦).

정비표의 로드 표(시작 보드, 끝 보드, 로드 수, 시작 거리, 끝 거리)를 그대로 넣으면
  - 보드별 총량과 좌우 비율을 계산해 정비표와 맞는지 확인하고 (totals, ratios)
  - 보드 39개 x 거리 0.5피트 칸으로 오일 양을 나눠 레인 위에 높이·색으로 쌓는다 (OilLane)
  - 볼이 지나간 길의 오일을 깎고(wear), 패턴 뒤로 조금 묻어 나간 오일을 얹는다(carry)
화면의 높이는 보기 쉽게 과장한 것이다(HMAX). 버퍼가 펴 바른 꼬리(로드가 끝난 뒤 옅어지는 부분)는 어림으로 그린다.

좌표: 레인 폭 world.LANE_W, 길이 world.L = 60피트, 핀 쪽 +y. 오른손 보드 번호는 +x 쪽 끝이 1번, 왼손은 -x 쪽 끝이 1번.
"""
import math

import numpy as np

NB = 39
FT = 18.3 / 60.0
LANE_W = 1.06
BW = LANE_W / NB
HMAX = 0.25          # 가장 두꺼운 칸의 화면 높이(m)
STEP = 0.5           # 거리 칸(피트)
Y_MAX = 50.0         # 캐리다운까지 그릴 거리(피트)

RIGHT = (255, 122, 20)     # 오른손 라인 색 (편마다 같게)
LEFT = (40, 120, 255)      # 왼손 라인 색


def bx(board, hand="R"):
    """보드 번호(소수 가능) → 레인 가운데 기준 x"""
    x = LANE_W / 2 - (board - 0.5) * BW
    return x if hand == "R" else -x


# ---------------- 정비표 계산 (bpy 없이도 쓸 수 있다) ----------------
def totals(fwd, rev, ul=50):
    """로드 = (왼쪽 시작 보드, 오른쪽 끝 보드, 로드 수, 시작 피트, 끝 피트). 반환: 왼쪽 1번부터 39칸 총량(µL), 갈 때, 올 때"""
    out = []
    for tb in (fwd, rev):
        a = np.zeros(NB)
        for l, r, n, *_ in tb:
            a[l - 1:NB - r + 1] += n * ul
        out.append(a)
    return out[0] + out[1], out[0].sum(), out[1].sum()


def ratios(tot):
    """트랙 존 비율: 18L~18R 평균 ÷ 3~7번 평균 (왼쪽, 오른쪽)"""
    mid = tot[17:22].mean()
    return mid / tot[2:7].mean(), mid / tot[32:37].mean()


def density(fwd, rev, length, ul=50, tail_f=5.0, tail_r=2.5):
    """보드 x 거리 칸별 오일(µL/피트). 로드 구간에 고르게 나눈 뒤 버퍼가 진행 방향으로 펴 바른 꼬리를 얹는다."""
    n = int(Y_MAX / STEP) + 1
    ys = np.arange(n) * STEP
    D = np.zeros((NB, n))
    for tb, sgn, tail in ((fwd, 1, tail_f), (rev, -1, tail_r)):
        P = np.zeros((NB, n))
        for l, r, k, a, b in tb:
            lo, hi = min(a, b), max(a, b)
            if k:
                P[l - 1:NB - r + 1, (ys >= lo) & (ys < hi)] += k * ul / (hi - lo)
        ker = np.exp(-np.arange(0, 16, STEP) / tail)
        ker /= ker.sum()
        Q = np.zeros_like(P)
        for i, w in enumerate(ker):
            if sgn > 0:
                Q[:, i:] += w * P[:, :n - i]
            else:
                Q[:, :n - i] += w * P[:, i:]
        D += Q
    D[:, ys > length] = 0
    D[:, ys == length] *= 0.5
    return ys, D


def pchip(px, py):
    """단조 3차 보간 함수 (볼 길이 출렁이지 않게)"""
    px, py = np.array(px, float), np.array(py, float)
    h, d = np.diff(px), np.diff(py) / np.diff(px)
    m = np.zeros(len(px))
    for i in range(1, len(px) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0], m[-1] = d[0], d[-1] * 1.25

    def f(x):
        x = np.clip(np.asarray(x, float), px[0], px[-1])
        i = np.clip(np.searchsorted(px, x, side="right") - 1, 0, len(h) - 1)
        s = (x - px[i]) / h[i]
        return ((2 * s**3 - 3 * s**2 + 1) * py[i] + (s**3 - 2 * s**2 + s) * h[i] * m[i]
                + (-2 * s**3 + 3 * s**2) * py[i + 1] + (s**3 - s**2) * h[i] * m[i + 1])
    return f


class Path:
    """볼 길. pts = [(피트, 보드), ...] 그 손 기준 보드 번호. xy(피트) → 레인 가운데 기준 (x, y)"""

    def __init__(self, pts, hand="R"):
        self.hand, self.f, self.end = hand, pchip([p[0] for p in pts], [p[1] for p in pts]), pts[-1][0]

    def board(self, ft):
        return float(self.f(ft))

    def xy(self, ft):
        return bx(self.board(ft), self.hand), ft * FT

    def left_index(self, ys):
        b = self.f(ys)
        return b - 1 if self.hand == "L" else NB - b


def mix(p, q, k):
    """두 길 사이를 k(0~1) 만큼 옮긴 길"""
    if k <= 0:
        return p
    if k >= 1:
        return q
    r = Path([(0, 1), (1, 1)], p.hand)
    r.f, r.end = (lambda x: p.f(x) * (1 - k) + q.f(x) * k), p.end + (q.end - p.end) * k
    return r


# ---------------- 블렌더 물체 ----------------
class OilLane:
    def __init__(self, fwd, rev, length, x0=0.0):
        import bpy
        self.x0, self.length = x0, length
        self.ys, D = density(fwd, rev, length)
        self.h0 = D / D.max() * HMAX
        self.h = self.h0.copy()
        n = len(self.ys)
        co, faces = [], []
        for b in range(NB):
            xl = -LANE_W / 2 + b * BW + 0.0012
            xr = xl + BW - 0.0024
            base = len(co)
            for y in self.ys * FT:
                co += [(xl, y, 0), (xr, y, 0), (xl, y, -0.02), (xr, y, -0.02)]
            for j in range(n - 1):
                a, c = base + j * 4, base + (j + 1) * 4
                faces += [(a, a + 1, c + 1, c), (a + 2, a, c, c + 2), (a + 1, a + 3, c + 3, c + 1)]
            faces += [(base + 2, base + 3, base + 1, base)]
        me = bpy.data.meshes.new("oil")
        me.from_pydata(co, [], faces)
        self.co = np.array(co, np.float32)
        at = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        self.at = at.name
        m = bpy.data.materials.new("oil")
        m.use_nodes = True
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "col"
        nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
        nt.links.new(a.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 0.12
        p.inputs["Roughness"].default_value = 0.18
        p.inputs["Coat Weight"].default_value = 0.5
        me.materials.append(m)
        self.me = me
        self.o = bpy.data.objects.new("oil", me)
        self.o.location = (x0, 0, 0)
        bpy.context.scene.collection.objects.link(self.o)
        self.update()

    def reset(self):
        self.h = self.h0.copy()

    def wear(self, path, amt, width=1.7):
        """볼이 지나간 자리 깎기. 케겔 설명대로 레인 중간~패턴 끝이 앞쪽보다 더 많이 줄어든다."""
        if amt <= 0:
            return
        c = path.left_index(self.ys)
        prof = 0.45 + 0.5 * np.clip((self.ys - 8) / 20, 0, 1)
        g = np.exp(-0.5 * ((np.arange(NB)[:, None] - c[None, :]) / width) ** 2)
        self.h *= 1 - np.clip(amt * prof[None, :] * g, 0, 0.96)

    def carry(self, path, amt, seed=3):
        """패턴 끝 뒤에 짧은 띠로 묻은 오일(요즘 볼은 이어진 줄이 아니라 짧은 조각)."""
        if amt <= 0:
            return
        rnd = np.random.RandomState(seed)
        for k in range(16):
            ft = self.length + 0.3 + k * 0.36
            if (ft - self.length) / 6.0 > amt:
                break
            b = int(round(float(path.left_index(np.array([ft]))[0]) + rnd.uniform(-2.2, 2.2)))
            j = int(ft / STEP)
            if 0 <= b < NB:
                self.h[b, j] = max(self.h[b, j], 0.03 * (1 - 0.6 * (ft - self.length) / 6.0))

    def height(self, x, y):
        b = int(np.clip((x - self.x0 + LANE_W / 2) / BW, 0, NB - 1))
        j = y / FT / STEP
        if j < 0 or j >= len(self.ys) - 1:
            return 0.0
        i = int(j)
        return float(self.h[b, i] * (1 - (j - i)) + self.h[b, i + 1] * (j - i))

    def update(self, grow=1.0, clip=(0.0, 99.0)):
        """높이·색을 물체에 반영. grow: 0~1 로 자라남, clip: 이 거리(피트) 구간만 보이게"""
        h = self.h * grow * ((self.ys >= clip[0]) & (self.ys <= clip[1]))[None, :]
        z = np.where(h > 0.004, h, -0.012).reshape(-1)
        co = self.co.copy()
        co[0::4, 2] = z
        co[1::4, 2] = z
        self.me.vertices.foreach_set("co", co.reshape(-1))
        u = np.clip(h.reshape(-1) / HMAX, 0, 1)
        stops = np.array([0, 0.12, 0.45, 1.0])
        rgb = (np.array([(196, 236, 255), (120, 206, 255), (46, 120, 245), (24, 34, 150)]) / 255.0) ** 2.2
        c = np.stack([np.interp(u, stops, rgb[:, i]) for i in range(3)] + [np.ones_like(u)], 1)
        self.me.color_attributes[self.at].data.foreach_set("color", np.repeat(c, 4, 0).astype(np.float32).reshape(-1))
        self.me.update()


def glow(rgb, s=1.0):
    """조명과 상관없이 정한 색 그대로 보이는 재질"""
    import bpy
    import world as W
    m = bpy.data.materials.new("glow")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0, 0, 0, 1)
    p.inputs["Roughness"].default_value = 1.0
    p.inputs["Specular IOR Level"].default_value = 0.0
    p.inputs["Emission Color"].default_value = W.srgb(rgb)
    p.inputs["Emission Strength"].default_value = s
    return m


class Line:
    """볼이 지나간 길을 레인 위에 남기는 선 (halo=True 면 오일 색에 묻히지 않게 흰 테두리)"""
    N = 90

    def __init__(self, rgb, r=0.016, halo=True):
        import bpy
        self.halo = Line((255, 255, 255), r * 1.75, halo=False) if halo else None
        cu = bpy.data.curves.new("line", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = r
        cu.bevel_resolution = 2
        sp = cu.splines.new("POLY")
        sp.points.add(self.N - 1)
        cu.materials.append(glow(rgb))
        self.cu = cu
        self.o = bpy.data.objects.new("line", cu)
        bpy.context.scene.collection.objects.link(self.o)
        self.hide()

    def hide(self):
        self.o.hide_render = True
        if self.halo:
            self.halo.hide()

    def set(self, path, oil, upto=1.0, start=0.0, lift=0.034, thick=1.0):
        if upto <= start + 0.003:
            return self.hide()
        if self.halo:
            self.halo.set(path, oil, upto, start, lift - 0.022, thick)
        self.o.hide_render = False
        co = []
        for i in range(self.N):
            ft = path.end * (start + (upto - start) * i / (self.N - 1))
            x, y = path.xy(ft)
            x += oil.x0
            z = max(oil.height(x + d, y) for d in (-BW, 0, BW)) + lift
            co += [x, y, z, 1.0]
        # 선 높이를 조금 부드럽게
        z = np.array(co[2::4])
        z = np.convolve(np.pad(z, 3, "edge"), np.ones(7) / 7, "valid")
        co[2::4] = list(z)
        sp = self.cu.splines[0]
        sp.points.foreach_set("co", co)
        sp.points.foreach_set("radius", [thick] * self.N)
        self.cu.update_tag()


class Label:
    """카메라를 보는 글자판. set(위치, 카메라, 화면 크기)"""

    def __init__(self, text, rgb, fg=(255, 255, 255)):
        import os
        import bpy
        import world as W
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(os.path.join(W.ROOT, "fonts/Pretendard-Black.otf"), 150)
        w, h = int(f.getlength(text)) + 130, 230
        im = Image.new("RGBA", (w, h), tuple(rgb) + (0,))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 4, w - 5, h - 5), radius=70, fill=tuple(rgb) + (255,), outline=(255, 255, 255, 255), width=11)
        d.text((w / 2, h / 2 - 4), text, font=f, fill=tuple(fg) + (255,), anchor="mm")
        os.makedirs(W.TEX, exist_ok=True)
        path = os.path.join(W.TEX, "label_%d_%d.png" % (os.getpid(), id(self)))
        im.save(path)
        m = bpy.data.materials.new("label")
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out, mx, tx, em, tr = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "MixShader", "TexImage", "Emission", "BsdfTransparent"))
        tx.image = bpy.data.images.load(path)
        tx.image.pack()
        os.remove(path)
        for a, b in ((tx.outputs["Alpha"], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (tx.outputs["Color"], em.inputs["Color"]),
                     (em.outputs[0], mx.inputs[2]), (mx.outputs[0], out.inputs["Surface"])):
            nt.links.new(a, b)
        self.e = W.plane((0, 0, 0), (w / 170, h / 170), m)
        self.base = self.e.scale.copy()
        self.e.visible_shadow = False
        self.e.rotation_mode = "QUATERNION"
        self.parts = [self.e]
        self.hide()

    def hide(self):
        for o in self.parts:
            o.hide_render = True

    def set(self, loc, cam, size=0.03, k=1.0):
        from mathutils import Vector
        if k <= 0.02:
            return self.hide()
        for o in self.parts:
            o.hide_render = False
        loc = Vector(loc)
        d = max(0.3, (loc - cam.location).length)
        s = size * d * 36.0 / cam.data.lens * k
        self.e.location = loc
        self.e.scale = self.base * s
        self.e.rotation_quaternion = cam.rotation_quaternion
