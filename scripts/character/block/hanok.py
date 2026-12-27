"""한옥 볼링장 세트 (EP.27 '핀들의 세배' 전용, 2026-12-27 준서님 요청).
기본 볼링장 world.alley() 는 그대로 두고, 이 릴스에서만 쓴다. 레인 좌표는 alley 와 같다(레인 x=0, 파울라인 y=0, 핀 y≈17.4~18.2).
  hanok("hall")   대청마루 안: 나무 기둥·서까래·창호문·청사초롱, 핀 뒤에 병풍
  hanok("yard")   눈 온 한옥 마당: 돌담·기와지붕·단청 정자 안에 핀, 하늘과 먼 산
돌려주는 값: {"cover": [핀 덱을 내려다볼 때 숨길 물체], "key": 핀 조명 세기}
"""
import math
import os
import random

import bpy
import numpy as np

import world as W

R = math.radians
L, LW, PITCH = W.L, W.LANE_W, 2.0
XS = (-2.0, 0.0, 2.0)


# ---------------- 상자·원기둥을 메시 하나로 모으기 ----------------
class M:
    def __init__(self):
        self.v, self.f, self.mi, self.sm, self.mats, self.n = [], [], [], [], [], 0

    def _m(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def add(self, v, f, m, smooth=False):
        self.v.append(np.asarray(v, float)); self.f += [tuple(i + self.n for i in q) for q in f]
        self.mi += [self._m(m)] * len(f); self.sm += [smooth] * len(f); self.n += len(v)

    def box(self, c, s, m, rx=0.0, ry=0.0, rz=0.0, taper=1.0):
        p = np.array([(x, y, z) for z in (-.5, .5) for y in (-.5, .5) for x in (-.5, .5)]) * s
        if taper != 1.0:
            p[4:, :2] *= taper
        for a, ax in ((rx, 0), (ry, 1), (rz, 2)):
            if a:
                i, j = ((1, 2), (2, 0), (0, 1))[ax]; ca, sa = math.cos(a), math.sin(a)
                pi, pj = p[:, i].copy(), p[:, j].copy(); p[:, i] = pi * ca - pj * sa; p[:, j] = pi * sa + pj * ca
        self.add(p + c, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)

    def cyl(self, a, b, r, m, r2=None, seg=14, caps=True, capm=None):
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (1.0, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u)
        t = np.linspace(0, 2 * math.pi, seg, endpoint=False); ring = np.outer(np.cos(t), u) + np.outer(np.sin(t), w); r2 = r if r2 is None else r2
        self.add(np.vstack([a + ring * r, b + ring * r2]), [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)], m, True)
        if caps:
            self.add(a + ring * r, [tuple(range(seg))[::-1]], capm or m); self.add(b + ring * r2, [tuple(range(seg))], capm or m)

    def ball(self, c, s, m, seg=14):
        th = np.linspace(0, math.pi, seg // 2 + 1); ph = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        v = [(math.sin(a) * math.cos(b) * s[0] + c[0], math.sin(a) * math.sin(b) * s[1] + c[1], math.cos(a) * s[2] + c[2]) for a in th for b in ph]
        self.add(v, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)[::-1] for i in range(seg // 2) for j in range(seg)], m, True)

    def done(self, name):
        me = bpy.data.meshes.new(name); me.from_pydata(np.vstack(self.v).tolist(), [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.mi); me.polygons.foreach_set("use_smooth", self.sm); me.update()
        o = bpy.data.objects.new(name, me); W.coll().objects.link(o)
        return o


# ---------------- 재질 ----------------
_c = {}


def wood(a, b, axis="y", scale=9.0, rough=.55, coat=0.0):
    """나뭇결: axis 방향으로 길게 늘인 노이즈 두 색 섞기"""
    k = ("w", a, b, axis, scale, rough)
    if k in _c:
        return _c[k]
    m = bpy.data.materials.new("wood"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); st = .09
    mp.inputs["Scale"].default_value = {"x": (st, 1, 1), "y": (1, st, 1), "z": (1, 1, st)}[axis]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 4; n.inputs["Distortion"].default_value = .6
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .33; r.color_ramp.elements[1].position = .68
    r.color_ramp.elements[0].color = W.srgb(a); r.color_ramp.elements[1].color = W.srgb(b)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    nt.links.new(n.outputs[0], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Coat Weight"].default_value = coat
    _c[k] = m
    return m


def snowy(rgb, amount=.5, rough=.75):
    """위를 보는 면에 눈이 얼룩덜룩 쌓인 재질. amount 0(눈 없음)~1"""
    k = ("s", rgb, amount)
    if k in _c:
        return _c[k]
    m = bpy.data.materials.new("snowy"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    geo = N("ShaderNodeNewGeometry"); sp = N("ShaderNodeSeparateXYZ"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.7; nz.inputs["Detail"].default_value = 5
    ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.5
    mr = N("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = 1.62 - .75 * amount; mr.inputs[2].default_value = 1.74 - .75 * amount
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = W.srgb(rgb); mx.inputs[7].default_value = W.srgb((250, 252, 255))
    nt.links.new(geo.outputs["Normal"], sp.inputs[0]); nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    nt.links.new(nz.outputs[0], ad.inputs[0]); nt.links.new(sp.outputs[2], ad.inputs[2]); nt.links.new(ad.outputs[0], mr.inputs[0])
    nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    _c[k] = m
    return m


def C():
    m = W.mat
    return dict(post=wood((128, 78, 48), (164, 106, 66), "z"), beam=wood((122, 74, 45), (158, 101, 62), "x"), beamy=wood((122, 74, 45), (158, 101, 62), "y"),
                raft=wood((172, 118, 74), (200, 144, 96), "x"), lat=wood((120, 74, 46), (146, 94, 58), "z", 14), hanji=m((255, 243, 218), .9, emit=.80), plaster=m((246, 238, 222), .9),
                stone=m((172, 168, 160), .9), stone2=m((150, 146, 140), .9), stone3=m((190, 184, 172), .9), tile=m((58, 62, 70), .6), tile2=m((72, 77, 86), .55),
                red=m((156, 58, 44), .6), green=m((58, 124, 106), .6), dgreen=m((34, 82, 72), .6), blue=m((44, 88, 158), .6), gold=m((236, 190, 84), .4), white=m((250, 250, 246), .7), ink=m((26, 26, 30), .5))


# ---------------- 부재 ----------------
def lanes(c, floor_wood, edge):
    """세 레인: 결이 보이는 나무 레인, 짙은 나무 거터, 화살표·점, 핀 자리"""
    g = M(); tones = [wood(a, b, "y", 7, .32, .25) for a, b in (((222, 170, 108), (236, 190, 130)), ((212, 158, 98), (228, 178, 116)), ((216, 164, 102), (232, 184, 122)))]
    mark = W.mat((120, 62, 34), .5); gut = wood((84, 52, 34), (108, 70, 46), "y", 8); deck = wood((190, 132, 78), (208, 150, 92), "y", 7, .3, .25)
    for x0 in XS:
        for i in range(13):
            g.box((x0 - LW / 2 + LW * (i + .5) / 13, (L - 1.1) / 2, -.03), (LW / 13 * .982, L - 1.1, .06), tones[(i * 7 + 1) % 3])
        g.box((x0, L - .22, -.03), (LW, 1.76, .06), deck)
        for k in (-1, 1):
            g.box((x0 + k * (LW / 2 + .12), L / 2, -.075), (.24, L + .4, .05), gut); g.box((x0 + k * (LW / 2 + .25), L / 2, .0), (.03, L + .4, .09), edge)
        for k in range(7):
            x = x0 - LW / 2 + LW * (k + .5) / 7; y = 4.6 + abs(k - 3) * .3
            g.add([(x - .035, y - .05, .002), (x + .035, y - .05, .002), (x, y + .09, .002)], [(0, 1, 2)], mark)
        for sx, y in ((-.38, 10.4), (.38, 10.4), (-.24, 10.4), (.24, 10.4), (-.31, 13.1), (.31, 13.1)):
            g.box((x0 + sx, y, .001), (.02, .9, .004), mark)
        sp = .3048
        for r, row in enumerate([[0], [-.5, .5], [-1, 0, 1], [-1.5, -.5, .5, 1.5]]):
            for xx in row:
                g.cyl((x0 + xx * sp, L - .86 + r * sp * .866, 0), (x0 + xx * sp, L - .86 + r * sp * .866, .003), .03, W.mat((86, 52, 34), .6), seg=16)
        for y in (-3.66, -4.57):
            for k in (-.3, -.15, 0, .15, .3):
                g.cyl((x0 + k, y, 0), (x0 + k, y, .003), .018, mark, seg=10)
    g.box((0, 0, .001), (7, .03, .004), c["ink"])
    return g.done("hk_lanes")


def maru(x0, x1, y0, y1, z=0.0, seed=1):
    """우물마루: 세로 장귀틀 사이에 짧은 마루청을 가로로 끼운 마루"""
    g = M(); rnd = random.Random(seed); t = [wood(a, b, "x", 7, .38, .15) for a, b in (((158, 104, 62), (184, 126, 78)), ((148, 96, 56), (174, 118, 72)), ((166, 112, 68), (190, 134, 84)))]
    fr = wood((134, 84, 50), (158, 104, 64), "y", 7, .38, .15); n = max(1, round((x1 - x0) / .98)); w = (x1 - x0) / n
    for i in range(n + 1):
        g.box((x0 + i * w, (y0 + y1) / 2, z - .03), (.13, y1 - y0, .062), fr)
    k = max(1, round((y1 - y0) / .27)); d = (y1 - y0) / k
    for i in range(n):
        for j in range(k):
            g.box((x0 + (i + .5) * w, y0 + (j + .5) * d, z - .032), (w - .135, d - .010, .06), rnd.choice(t))
    return g.done("hk_maru")


def door(g, c, cx, y, z0, w, h, face="y", panes=2, pat="tti", sgn=-1):
    """창호문 한 칸. face 'y' 는 y=상수 벽, 'x' 는 x=상수 벽 (cx 가 y 좌표, y 가 x 좌표). 종이는 빛이 비친다."""
    def bx(u, v, su, sv, th, m, off=0.0):
        if face == "y":
            g.box((cx + u, y + off * sgn, z0 + v), (su, th, sv), m)
        else:
            g.box((y + off * sgn, cx + u, z0 + v), (th, su, sv), m)
    bx(0, h / 2, w, h, .012, c["hanji"], -.02)
    th = 1.0 if face == "y" else .30         # 옆벽은 비스듬히 보이니 살을 얇게
    pw = w / panes
    for p in range(panes):
        u0 = -w / 2 + pw * (p + .5); f = .055
        for s in (-1, 1):
            bx(u0 + s * (pw / 2 - f / 2), h / 2, f, h, .05 * th, c["lat"])
        for v in (f / 2, h - f / 2):
            bx(u0, v, pw, f, .05 * th, c["lat"])
        iw, ih = pw - 2 * f, h - 2 * f
        nv = max(3, round(iw / .085))
        for i in range(1, nv):
            bx(u0 - iw / 2 + iw * i / nv, h / 2, .013, ih, .026 * th, c["lat"], .01 * th)
        if pat == "tti":                          # 띠살: 위·가운데·아래에 가로살 묶음
            for v0 in (.14, .5, .86):
                for q in range(-2, 3):
                    bx(u0, f + ih * v0 + q * .055, iw, .013, .026 * th, c["lat"], .012 * th)
        else:                                     # 아자·격자살
            nh = max(4, round(ih / .11))
            for i in range(1, nh):
                bx(u0, f + ih * i / nh, iw, .013, .026 * th, c["lat"], .012 * th)


def giwa(g, c, x0, x1, yr, zr, ye, ze, tm, bm, lift=.0, sp=.17, r=.052, seg=9, ends=True):
    """기와지붕 한 면. 용마루(yr, zr)에서 처마(ye, ze)로 내려가는 오목한 곡선, 양 끝이 살짝 들림. 골마다 수키와."""
    vs = np.linspace(0, 1, seg + 1); H = zr - ze

    def P(x, v, dz=0.0):
        u = (2 * (x - x0) / (x1 - x0) - 1)
        return (x, yr + (ye - yr) * v, ze + H * (1 - v) ** 1.45 + lift * abs(u) ** 3.2 * (.25 + .75 * v) + dz)
    nx = 24; X = np.linspace(x0, x1, nx + 1)
    g.add([P(x, v) for x in X for v in vs] + [P(x, v, -.05) for x in X for v in vs],
          [(i * (seg + 1) + j, i * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j) for i in range(nx) for j in range(seg)], bm, True)
    n = round((x1 - x0) / sp); m = 7
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n; v_, f_ = [], []
        for j in range(seg):                      # 토막마다 아래쪽이 살짝 굵어 겹쳐 보이게
            for q, rr in ((vs[j], r * .92), (vs[j + 1], r * 1.08)):
                b = P(x, q)
                for a in range(m):
                    t = math.pi * a / (m - 1); v_.append((b[0] + rr * math.cos(t), b[1], b[2] + rr * math.sin(t)))
            o = j * 2 * m; f_ += [(o + a, o + a + 1, o + m + a + 1, o + m + a) for a in range(m - 1)]
        g.add(v_, f_, tm, True)
        if ends:                                  # 막새
            b = P(x, 1); d = math.copysign(1, ye - yr); g.cyl((b[0], b[1] - .02 * d, b[2] + .004), (b[0], b[1] + .022 * d, b[2] + .004), r * 1.16, c["tile2"], seg=14)
    return P


def ridge(g, c, x0, x1, y, z, lift, top, h=.20, w=.16):
    """용마루: 흰 회반죽 띠 위에 기와, 양 끝이 들림"""
    n = 22; X = np.linspace(x0, x1, n + 1)
    for a, b in zip(X, X[1:]):
        m_ = (a + b) / 2; u = 2 * (m_ - x0) / (x1 - x0) - 1; zz = z + lift * abs(u) ** 3.2
        g.box((m_, y, zz + h * .30), (b - a + .01, w * .8, h * .62), c["white"]); g.box((m_, y, zz + h * .72), (b - a + .012, w, h * .20), c["tile"]); g.box((m_, y, zz + h * .90), (b - a + .012, w * .7, h * .16), top)


def lantern(g, c, x, y, z, s=1.0):
    """청사초롱: 위 붉은 비단, 아래 푸른 비단"""
    g.cyl((x, y, z + .20 * s), (x, y, z + .20 * s + .5), .006, c["ink"], seg=6)
    r1 = W.mat((226, 44, 50), .6, emit=.85); b1 = W.mat((44, 92, 196), .6, emit=.75)
    g.cyl((x, y, z), (x, y, z + .17 * s), .115 * s, r1, seg=18); g.cyl((x, y, z - .17 * s), (x, y, z), .115 * s, b1, seg=18)
    for zz in (-.175, .0, .175):
        g.cyl((x, y, z + zz * s - .010), (x, y, z + zz * s + .010), .121 * s, c["gold"], seg=18)
    g.cyl((x, y, z - .30 * s), (x, y, z - .18 * s), .018 * s, W.mat((214, 50, 56), .7), r2=.008 * s, seg=8)


# ---------------- 그림 (PIL) ----------------
def _tex():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    os.makedirs(W.TEX, exist_ok=True); rnd = random.Random(7); npr = np.random.default_rng(3)
    # 병풍: 봉우리·해·달·소나무·물결을 직접 그린 산수 (12폭이 이어짐)
    S = 2; w, h = 2880, 780; im = Image.new("RGB", (w * S, h * S), (246, 230, 192)); d = ImageDraw.Draw(im)
    for y in range(h * S):
        k = y / (h * S); d.line((0, y, w * S, y), fill=tuple(int(a + (b - a) * k) for a, b in zip((250, 236, 204), (240, 214, 166))))
    d.ellipse([v * S for v in (2030, 90, 2190, 250)], fill=(214, 58, 44)); d.ellipse([v * S for v in (690, 90, 850, 250)], fill=(255, 253, 244), outline=(206, 178, 120), width=4 * S)

    def cloud(cx, cy, s):
        for dx, dy, r in ((-70, 6, 30), (-30, -10, 40), (20, -14, 44), (66, 4, 32), (0, 14, 36)):
            d.ellipse([(cx + dx * s - r * s) * S, (cy + dy * s - r * s * .62) * S, (cx + dx * s + r * s) * S, (cy + dy * s + r * s * .62) * S], fill=(255, 250, 236))
    for cx, cy, s in ((420, 190, 1.2), (1080, 120, 1.0), (1700, 170, 1.1), (2480, 210, 1.3), (160, 300, .9), (2760, 330, .8)):
        cloud(cx, cy, s)

    def peak(cx, top, half, cols):
        n = len(cols)
        for i, c in enumerate(cols):
            k = 1 - i / n; pts = []
            for a in np.linspace(-1, 1, 41):
                y = top + (h - top) * (abs(a) ** 1.35) + (1 - k) * (h - top) * .92 + 9 * math.sin(a * 11 + cx) * (1 - abs(a)); pts.append(((cx + a * half * (.98 if i else 1)) * S, y * S))
            d.polygon(pts + [((cx + half) * S, h * S), ((cx - half) * S, h * S)], fill=c)
        for a in (-.45, -.2, .1, .38):           # 산 주름
            x0 = cx + a * half * .5; y0 = top + (h - top) * (abs(a * .5) ** 1.35) + 16
            d.line([(x0 * S, y0 * S), ((x0 + a * 60) * S, (y0 + 120) * S), ((x0 + a * 40 + 20) * S, (y0 + 250) * S)], fill=(38, 84, 84), width=3 * S)
    BG_ = [(62, 122, 150), (74, 146, 150), (96, 168, 140), (146, 190, 140), (196, 208, 150)]; GG = [(48, 100, 104), (60, 126, 112), (92, 154, 116), (150, 186, 128), (206, 206, 146)]
    for cx, top, half, cols in ((240, 330, 330, BG_), (2640, 320, 340, BG_), (820, 300, 360, GG), (2060, 290, 370, GG), (1440, 130, 470, BG_), (1120, 420, 260, GG), (1780, 430, 260, GG)):
        peak(cx, top, half, cols)
    for row in range(5):                          # 물결
        y = 640 + row * 32
        for i in range(-1, 50):
            x = i * 62 + (row % 2) * 31
            for q, c in ((30, (40, 92, 140)), (22, (240, 246, 244)), (15, (58, 122, 168)), (8, (240, 246, 244))):
                d.pieslice([(x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S], 180, 360, fill=c)
        d.rectangle([0, y * S, w * S, (y + 32) * S], fill=(48, 104, 150))
    for bx, s in ((110, 1), (2780, -1), (1010, 1), (1900, -1)):       # 붉은 줄기 소나무
        big = 1.25 if bx in (110, 2780) else .8; p = [(bx, 660), (bx + 26 * s * big, 520), (bx - 8 * s, 400 + 60 * (big < 1)), (bx + 40 * s * big, 300 + 130 * (big < 1))]
        for a, b in zip(p, p[1:]):
            d.line([a[0] * S, a[1] * S, b[0] * S, b[1] * S], fill=(156, 72, 48), width=int(17 * S * big))
        for ox, oy, r in ((40, 270, 74), (-46, 340, 62), (94, 350, 60), (30, 420, 52)):
            oy = oy + 130 * (big < 1); ox *= s * big; r *= big
            d.ellipse([(bx + ox - r) * S, (oy - r * .48) * S, (bx + ox + r) * S, (oy + r * .48) * S], fill=(34, 92, 66))
            for q in range(9):
                a = -math.pi * q / 8; d.line([(bx + ox) * S, oy * S, (bx + ox + r * .9 * math.cos(a)) * S, (oy + r * .44 * math.sin(a)) * S], fill=(74, 142, 92), width=2 * S)
    im = im.resize((w, h), Image.LANCZOS); a = np.asarray(im).astype(float); a += npr.normal(0, 3.2, a.shape[:2])[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    pw = w // 12
    for i in range(12):
        p = Image.new("RGB", (pw + 28, h + 150), (38, 56, 104)); dd = ImageDraw.Draw(p)
        for yy in range(0, h + 150, 26):
            for xx in range(0, pw + 28, 26):
                dd.ellipse((xx + 9, yy + 9, xx + 15, yy + 15), fill=(58, 80, 136))
        dd.rectangle((8, 60, pw + 19, 60 + h + 11), fill=(214, 170, 80)); p.paste(im.crop((i * pw, 0, (i + 1) * pw, h)), (14, 66)); p.save(os.path.join(W.TEX, f"hk_screen{i}.png"))
    # 현판
    for name, bg, fg, bd in (("hk_sign", (34, 30, 28), (246, 236, 208), (156, 58, 44)), ("hk_sign2", (30, 74, 66), (252, 242, 206), (156, 58, 44))):
        p = Image.new("RGB", (900, 420), bd); dd = ImageDraw.Draw(p); dd.rectangle((36, 36, 864, 384), fill=bg); dd.rectangle((48, 48, 852, 372), outline=(222, 180, 90), width=5)
        dd.text((450, 214), "앤볼", font=ImageFont.truetype(os.path.join(W.ROOT, "fonts/HyeonpanBrush.ttf"), 330), fill=fg, anchor="mm", stroke_width=6, stroke_fill=fg); p.save(os.path.join(W.TEX, name + ".png"))


def sign(c, name, loc, w, rz=0.0, tilt=12):
    h = w * 420 / 900; W.plane(loc, (w, h), W.img_mat(os.path.join(W.TEX, name + ".png"), .12), rot=(R(90 - tilt if rz == 0 else 90 - tilt), 0, R(rz)))


def screen(c, y, x0, x1, h=1.72, z=.02):
    """12폭 병풍, 지그재그"""
    n = 12; w = (x1 - x0) / n; a = R(15)
    g = M()
    for i in range(n):
        s = 1 if i % 2 == 0 else -1; cx = x0 + (i + .5) * w
        W.plane((cx, y, z + h / 2), (w / math.cos(a), h), W.img_mat(os.path.join(W.TEX, f"hk_screen{i}.png"), .10, .8), rot=(R(90), 0, a * s))
        g.box((cx, y + .012, z + h / 2), (w / math.cos(a), .014, h + .02), c["ink"], rz=a * s)
    g.done("hk_screenback")


def ball_shelf(c, x, y, rz=0):
    """사방탁자: 볼링공과 달항아리"""
    g = M(); cols = [(200, 60, 60), (50, 90, 170), (240, 190, 70), (60, 140, 110), (110, 80, 160), (230, 120, 60)]
    for sx in (-.42, .42):
        for sy in (-.17, .17):
            g.box((x + sx, y + sy, .75), (.035, .035, 1.5), c["lat"])
    for z in (.12, .60, 1.06, 1.49):
        g.box((x, y, z), (.90, .40, .03), c["beam"])
    k = 0
    for z in (.135, .615):
        for dx in (-.26, 0, .26):
            g.ball((x + dx, y, z + .118), (.112, .112, .112), W.mat(cols[k], .15, .8), 20); k += 1
    g.ball((x - .16, y, 1.075 + .150), (.155, .155, .148), W.mat((250, 248, 240), .25, .5), 22); g.cyl((x - .16, y, 1.35), (x - .16, y, 1.385), .062, W.mat((250, 248, 240), .25, .5), seg=20)
    g.ball((x + .24, y, 1.075 + .118), (.112, .112, .112), W.mat((36, 38, 46), .12, .8), 20)
    return g.done("hk_shelf")


def area(loc, tgt, size, e, col, size_y=None):
    from mathutils import Vector
    ld = bpy.data.lights.new("hk", "AREA"); ld.size = size; ld.energy = e; ld.color = col
    if size_y:
        ld.shape = "RECTANGLE"; ld.size_y = size_y
    o = bpy.data.objects.new("hk", ld); o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y"); W.coll().objects.link(o)


def eave(c, y0, y1, z0, z1, x0, x1, tm, danch=False):
    """핀 덱 위 처마 (핀세터 가림막 자리). 핀을 가까이 찍을 때는 숨긴다."""
    g = M(); giwa(g, c, x0, x1, y1, z1, y0, z0, tm, c["tile"], lift=.10, sp=.15, r=.045, seg=6)
    n = round((x1 - x0) / .22)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; g.cyl((x, y0 + .05, z0 - .075), (x, y1, z1 - .16), .032, c["green"] if danch else c["raft"], seg=10, capm=c["white"] if danch else None)
    g.box(((x0 + x1) / 2, y0 + .035, z0 - .035), (x1 - x0, .03, .05), c["red"] if danch else c["beam"]); g.box(((x0 + x1) / 2, y1 - .1, z0 - .11), (x1 - x0, .12, .16), c["green"] if danch else c["beam"])
    return g.done("hk_eave")


# ---------------- A. 대청마루 안 ----------------
def hall():
    c = C(); _tex(); cover = []; X, Y0, Y1 = 3.35, -7.2, L + 1.15; PZ = 2.95; RZ = 4.35
    lanes(c, None, c["beamy"]); maru(-X, X, Y0, -.02)
    g = M()
    for x in (-1.0, 1.0):                         # 레인 사이 마루
        g.box((x, L / 2, -.012), (PITCH - LW - .53, L + .4, .05), wood((150, 98, 58), (174, 118, 72), "y", 7, .4, .1))
    for k in (-1, 1):
        g.box((k * (2 + LW / 2 + .265 + (X - 2 - LW / 2 - .265) / 2), L / 2, -.012), (X - 2 - LW / 2 - .265, L + .4, .05), wood((150, 98, 58), (174, 118, 72), "y", 7, .4, .1))
    bays = 11; ys = np.linspace(Y0, Y1, bays + 1); by = ys[1] - ys[0]
    g.box((0, Y0 - .5, .02), (7, .6, .04), c["stone"])
    for k in (-1, 1):                             # 옆벽: 기둥 + 머름 + 창호 + 회벽
        for y in ys:
            g.box((k * X, y, .06), (.42, .42, .12), c["stone"], taper=.86); g.box((k * X, y, PZ / 2 + .1), (.25, .25, PZ - .1), c["post"])
        for a, b in zip(ys, ys[1:]):
            m_ = (a + b) / 2; w = b - a - .25
            g.box((k * (X + .02), m_, .22), (.07, w, .44), c["beamy"])
            for q in (-.33, 0, .33):
                g.box((k * (X - .025), m_ + q * w, .23), (.02, w * .29, .26), c["lat"])
            door(g, c, m_, k * X, .47, w - .02, 1.78, "x", 2, "tti", -k); g.box((k * X, m_, 2.31), (.14, w, .12), c["beamy"]); g.box((k * (X + .03), m_, 2.62), (.05, w, .52), c["plaster"])
        g.cyl((k * X, Y0 - .1, PZ + .06), (k * X, Y1 + .1, PZ + .06), .135, c["beamy"], seg=16)
    for y in ys:                                  # 대들보 + 동자주
        g.cyl((-X - .1, y, PZ + .06), (X + .1, y, PZ + .06), .165, c["beam"], seg=18); g.box((0, y, (PZ + RZ) / 2), (.20, .20, RZ - PZ - .1), c["post"])
        for k in (-1, 1):
            g.box((k * 1.65, y, PZ + .32), (.17, .17, .52), c["post"])
    g.cyl((0, Y0, RZ - .02), (0, Y1, RZ - .02), .13, c["beamy"], seg=16)
    for k in (-1, 1):
        g.cyl((k * 1.65, Y0, PZ + .62), (k * 1.65, Y1, PZ + .62), .11, c["beamy"], seg=14)
        n = round((Y1 - Y0) / .34)
        for i in range(n + 1):
            y = Y0 + (Y1 - Y0) * i / n; g.cyl((k * (X + .15), y, PZ + .16), (0, y, RZ + .12), .055, c["raft"], seg=10)
        g.add([(k * (X + .2), Y0, PZ + .20), (k * (X + .2), Y1, PZ + .20), (0, Y1, RZ + .17), (0, Y0, RZ + .17)], [(0, 1, 2, 3)], c["plaster"])
    # 핀 쪽 벽: 병풍 + 창호 + 현판
    yb = Y1 - .02
    for x in (-X + .1, -1.12, 1.12, X - .1):
        g.box((x, yb, PZ / 2), (.2, .2, PZ), c["post"])
    for a, b in ((-X + .2, -1.22), (-1.02, 1.02), (1.22, X - .2)):
        door(g, c, (a + b) / 2, yb, .1, b - a, 2.15, "y", 4 if b - a > 2.03 else 4, "aja", -1); g.box(((a + b) / 2, yb, 2.33), (b - a, .16, .15), c["beam"]); g.box(((a + b) / 2, yb + .02, 2.68), (b - a, .05, .56), c["plaster"])
    g.add([(-X, yb + .03, PZ), (X, yb + .03, PZ), (0, yb + .03, RZ + .1)], [(0, 1, 2)], c["plaster"])
    # 뒤쪽 벽 (어프로치 뒤)
    yr = Y0 + .02
    for x in (-X + .1, -1.15, 1.15, X - .1):
        g.box((x, yr, PZ / 2), (.22, .22, PZ), c["post"])
    for a, b in ((-X + .2, -1.26), (-1.04, 1.04), (1.26, X - .2)):
        door(g, c, (a + b) / 2, yr, .06, b - a, 2.2, "y", 4, "tti", 1); g.box(((a + b) / 2, yr, 2.34), (b - a, .16, .15), c["beam"]); g.box(((a + b) / 2, yr - .02, 2.68), (b - a, .05, .56), c["plaster"])
    g.add([(-X, yr - .03, PZ), (X, yr - .03, PZ), (0, yr - .03, RZ + .1)], [(0, 1, 2)], c["plaster"])
    for x in (-3.0, -1.0, 1.0, 3.0):              # 핀 덱 칸막이
        g.box((x, L - .1, .30), (.07, 2.0, .60), c["beamy"]); g.box((x, L - .1, .62), (.10, 2.04, .05), c["lat"])
    for y in ys[1:-1]:
        for x in (-2.62, 2.62):
            lantern(g, c, x, y, 2.30)
    for y in (ys[1], ys[3]):
        for x in (-1.0, 1.0):
            lantern(g, c, x, y, 2.46, 1.1)
    g.done("hk_hall"); screen(c, L + .78, -2.94, 2.94)
    sign(c, "hk_sign", (0, yb - .20, 2.66), 1.15); sign(c, "hk_sign", (0, yr + .22, 2.66), 1.25, 180)
    ball_shelf(c, -2.2, Y0 + .42); ball_shelf(c, 2.2, Y0 + .42)
    cover.append(eave(c, L - 1.42, L - .35, 1.16, 1.62, -X + .13, X - .13, c["tile2"]))
    # 빛: 창호로 드는 따뜻한 아침빛 + 천장 아래 은은한 조명
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = W.srgb((255, 236, 210)); bg.inputs[1].default_value = .55
    for y in (-5.2, -1.6, 3.2, 8.0, 12.6, 16.2):
        area((0, y, 3.55), (0, y, 0), 4.6, 175, (1, .95, .87), 3.4)
    for y in (-3.4, 15.4):
        area((-3.0, y, 1.9), (0, y + .6, .4), 1.6, 34, (1, .88, .70))
    return {"cover": cover, "key": 20}


# ---------------- B. 눈 온 한옥 마당 ----------------
def pine(g, c, x, y, s, rnd):
    tr = W.mat((128, 74, 52), .8); lf = snowy((44, 96, 70), .52); p = (x, y, 0); q = (x + .25 * s, y + .1, 1.5 * s); r = (x - .1 * s, y, 2.7 * s)
    g.cyl(p, q, .13 * s, tr, .10 * s); g.cyl(q, r, .10 * s, tr, .06 * s)
    for _ in range(9):
        a = rnd.uniform(0, 6.28); k = rnd.uniform(.2, 1); zz = (1.55 + 1.35 * k) * s; rad = (1.0 - .6 * k) * s
        g.ball((x + rad * math.cos(a), y + rad * math.sin(a), zz), (.62 * s * (1.15 - .4 * k), .62 * s * (1.15 - .4 * k), .20 * s), lf, 14)
    g.ball((x - .1 * s, y, 2.95 * s), (.5 * s, .5 * s, .22 * s), lf, 14)


def house(g, c, x0, x1, yf, depth, z0, zw, zr, sgn, tm):
    """한옥 한 채. yf 는 앞면 y, sgn 은 집 뒤쪽 방향(-1/+1)"""
    yb = yf + sgn * depth; n = round((x1 - x0) / 1.9); w = (x1 - x0) / n; ym = (yf + yb) / 2
    for k in range(3):
        g.box(((x0 + x1) / 2, yf + sgn * (depth / 2) - sgn * (.75 - .28 * k), z0 * (k + .5) / 3), (x1 - x0 + 1.4 - .4 * k, depth + .2, z0 / 3 - .008), (c["stone"], c["stone3"], c["stone"])[k])
    for i in range(n + 1):
        x = x0 + i * w; g.box((x, yf, z0 + .05), (.34, .34, .10), c["stone2"], taper=.85); g.box((x, yf, (z0 + zw) / 2), (.22, .22, zw - z0), c["post"])
    for i in range(n):
        m_ = x0 + (i + .5) * w; door(g, c, m_, yf + sgn * .06, z0 + .30, w - .24, zw - z0 - .72, "y", 2, "tti", -sgn); g.box((m_, yf + sgn * .06, z0 + .15), (w - .22, .08, .30), c["beam"]); g.box((m_, yf + sgn * .06, zw - .20), (w - .22, .06, .40), c["plaster"])
    g.box(((x0 + x1) / 2, yf, zw - .42), (x1 - x0, .14, .12), c["beam"]); g.box(((x0 + x1) / 2, yf, zw + .06), (x1 - x0 + .3, .22, .22), c["beam"])
    ye = yf - sgn * .95; m = round((x1 - x0 + 1.6) / .27)
    for i in range(m + 1):
        x = x0 - .8 + (x1 - x0 + 1.6) * i / m; g.cyl((x, ye + sgn * .06, zw + .10), (x, yf + sgn * .25, zw + .34), .055, c["raft"], seg=10)
    giwa(g, c, x0 - .95, x1 + .95, ym, zr, ye, zw + .20, tm, snowy((70, 74, 82), .45), lift=.30, sp=.24, r=.075, seg=10); giwa(g, c, x0 - .95, x1 + .95, ym, zr, yb + sgn * .95, zw + .20, tm, snowy((70, 74, 82), .45), lift=.30, sp=.24, r=.075, seg=6, ends=False)
    ridge(g, c, x0 - .7, x1 + .7, ym, zr - .02, .26, snowy((58, 62, 70), .8), .30, .22)
    for x in (x0 - .1, x1 + .1):
        g.add([(x, yf, zw), (x, yb, zw), (x, ym, zr)], [(0, 1, 2)], c["plaster"])


def yard():
    c = C(); _tex(); cover = []; rnd = random.Random(4); st = snowy((64, 68, 76), .56)
    lanes(c, None, c["beamy"])
    g = M(); sand = snowy((222, 204, 172), .10)
    g.box((0, 5, -.16), (60, 60, .1), sand)
    for x in (-1.0, 1.0):
        g.box((x, L / 2, -.012), (PITCH - LW - .53, L + .4, .05), wood((150, 98, 58), (174, 118, 72), "y", 7, .4, .1))
    for k in (-1, 1):                             # 레인을 받치는 돌 기단
        yy = -5.35
        while yy < L + 1.5:
            ll = rnd.uniform(.5, .95); g.box((k * 3.02, yy + ll / 2, -.05), (.36, ll - .015, .16), (c["stone"], c["stone3"], c["stone2"])[rnd.randrange(3)]); yy += ll
    maru(-2.84, 2.84, -5.3, -.02)
    g.box((0, -5.48, -.08), (6.4, .34, .13), c["stone"]); g.box((0, -5.85, -.12), (2.6, .42, .12), c["stone3"])
    # 돌담: 막돌 + 기와
    for k in (-1, 1):
        X = 5.0
        for row in range(5):
            yy = -9.0 + rnd.random() * .3
            while yy < 24:
                ll = rnd.uniform(.34, .72); hh = .235; g.box((k * X + rnd.uniform(-.02, .02), yy + ll / 2, .0 + (row + .5) * hh - .08), (.42, ll - .03, hh - .03), (c["stone"], c["stone3"], c["stone2"], c["stone"])[rnd.randrange(4)]); yy += ll
        g.box((k * X, 7.5, .5), (.36, 33, 1.16), W.mat((206, 184, 150), .95)); g.box((k * X, 7.5, 1.14), (.5, 33, .06), c["beamy"])
        n = round(33 / .2)
        for s in (-1, 1):
            g.add([(k * X, -9, 1.40), (k * X, 24, 1.40), (k * X + s * .42, 24, 1.17), (k * X + s * .42, -9, 1.17)], [(0, 1, 2, 3)], snowy((70, 74, 82), .5))
            for i in range(n + 1):
                y = -9 + 33 * i / n; g.cyl((k * X, y, 1.40), (k * X + s * .43, y, 1.18), .045, st, seg=9)
        g.cyl((k * X, -9, 1.45), (k * X, 24, 1.45), .075, st, seg=12)
    for x, y, s in ((-6.6, 12, 1.05), (6.8, 15, 1.2), (-7.0, 21, 1.3), (7.4, 5, 1.0), (-6.8, 3, 1.1), (6.7, 22.5, 1.1)):
        pine(g, c, x, y, s, rnd)
    house(g, c, -5.0, 5.0, -8.2, 4.0, .55, 3.05, 5.3, -1, st)                       # 어프로치 뒤 안채
    # 핀이 있는 단청 정자
    PZ = 2.05; yf, yb = L - 1.55, L + 1.35
    for x in (-3.0, -1.0, 1.0, 3.0):
        for y in (yf, yb):
            g.cyl((x, y, -.08), (x, y, .06), .17, c["stone"], seg=16); g.cyl((x, y, .06), (x, y, PZ), .098, c["red"], seg=16)
            g.cyl((x, y, PZ - .20), (x, y, PZ), .104, c["dgreen"], seg=16); g.cyl((x, y, PZ - .24), (x, y, PZ - .205), .106, c["gold"], seg=16)
        g.box((x, L - .1, .28), (.07, 2.4, .56), c["red"]); g.box((x, L - .1, .58), (.10, 2.44, .045), c["dgreen"])
    for y in (yf, yb):                            # 단청 창방: 초록 바탕, 끝마다 색띠
        g.box((0, y, PZ + .09), (6.5, .16, .20), c["green"]); g.box((0, y - .001, PZ + .215), (6.5, .19, .05), c["red"])
        for x in (-3.0, -1.0, 1.0, 3.0):
            for s in (-1, 1):
                for q, cc in enumerate(("red", "gold", "blue", "white", "red")):
                    if abs(x + s * (.16 + q * .055)) < 3.2:
                        g.box((x + s * (.16 + q * .055), y, PZ + .09), (.045, .166, .204), c[cc])
        for x in (-2.0, 0.0, 2.0):                # 가운데 꽃무늬
            for a in range(8):
                t = a * math.pi / 4; g.cyl((x + .055 * math.cos(t), y - .086, PZ + .09 + .055 * math.sin(t)), (x + .055 * math.cos(t), y - .080, PZ + .09 + .055 * math.sin(t)), .026, c["red" if a % 2 else "gold"], seg=10)
            g.cyl((x, y - .090, PZ + .09), (x, y - .080, PZ + .09), .034, c["white"], seg=12)
    for x in (-3.0, 3.0):
        g.box((x, L - .1, PZ + .09), (.16, 2.9, .20), c["green"])
    # 정자 뒤: 꽃담(낮은 담)과 먼 산
    wl = W.mat((236, 214, 180), .95); g.box((0, yb + .14, .34), (6.2, .12, .68), wl)       # 와편담: 고운 흙벽에 기와 조각으로 물결무늬
    for row in range(4):
        for i in range(30):
            x = -2.95 + i * .204 + (row % 2) * .102
            if x < 2.95:
                for a in range(5):
                    t = math.pi * (a + .5) / 5; g.box((x + .086 * math.cos(t), yb + .072, .10 + row * .135 + .060 * math.sin(t)), (.058, .02, .017), c["tile2"], ry=t - math.pi / 2 if False else math.pi / 2 - t)
    g.box((0, yb + .14, .71), (6.4, .30, .06), c["tile"]); g.cyl((-3.2, yb + .14, .76), (3.2, yb + .14, .76), .085, snowy((64, 68, 76), .85), seg=12)
    for i, (y, top, col) in enumerate(((44, 6.4, (128, 158, 170)), (58, 10.6, (160, 186, 202)), (76, 16.0, (196, 212, 228)))):       # 겹겹 먼 산
        r2 = np.random.default_rng(20 + i); X = np.linspace(-60, 60, 161); z = np.zeros(161)
        for f_, a_ in ((.05, 1), (.11, .55), (.23, .28), (.5, .13), (1.1, .06)):
            z += a_ * np.sin(X * f_ * 2 + r2.uniform(0, 6))
        z = top * (.62 + .30 * z) * (.34 + .66 * np.clip(np.abs(X - 1.5) / (9 + 5 * i), 0, 1) ** 1.2); v = [(x, y, -1) for x in X] + [(x, y, q) for x, q in zip(X, z)]
        g.add(v, [(j, j + 1, 161 + j + 1, 161 + j) for j in range(160)], W.mat(col, .95, emit=.25))
    for k in (-1, 1):                             # 초롱 줄
        P = [(k * (3.02 if j % 2 else 3.02), -4.6 + j * 3.6) for j in range(6)]
        for x, y in P:
            g.cyl((x, y, 0), (x, y, 2.55), .035, c["post"], seg=10); g.box((x - k * .16, y, 2.5), (.42, .035, .035), c["beam"]); lantern(g, c, x - k * .32, y, 1.86 + .22, .95) if False else lantern(g, c, x - k * .32, y, 1.80, .95)
    for k in (-1, 1):                             # 장독대
        for i, (dx, dy, s) in enumerate(((0, 0, .34), (.62, .25, .28), (.2, .72, .24), (.85, .85, .30))):
            x, y = k * (3.75 + dx * .7), -6.6 + dy; j = W.mat((92, 52, 38), .22, .6)
            g.ball((x, y, s * 1.02), (s, s, s * 1.05), j, 20); g.cyl((x, y, s * 1.9), (x, y, s * 2.02), s * .62, j, seg=18); g.cyl((x, y, s * 2.02), (x, y, s * 2.12), s * .74, snowy((92, 52, 38), .8), r2=s * .30, seg=18)
    g.done("hk_yard")
    sign(c, "hk_sign", (0, -8.2 + .26, 2.78), 1.05, 180, 8)
    # 정자 지붕 (핀을 내려다볼 때도 카메라보다 높아서 그대로 둔다)
    r = M(); ym = (yf + yb) / 2; giwa(r, c, -3.75, 3.75, ym, 3.55, yf - .75, PZ + .34, st, snowy((70, 74, 82), .45), lift=.34, sp=.19, r=.058, seg=9); giwa(r, c, -3.75, 3.75, ym, 3.55, yb + .75, PZ + .34, st, snowy((70, 74, 82), .45), lift=.34, sp=.19, r=.058, seg=6)
    ridge(r, c, -3.55, 3.55, ym, 3.53, .30, snowy((58, 62, 70), .8), .24, .18); n = 32
    for i in range(n + 1):
        x = -3.55 + 7.1 * i / n
        for s, ye in ((-1, yf - .70), (1, yb + .70)):
            r.cyl((x, ye, PZ + .27 + .28 * abs(2 * i / n - 1) ** 3.2), (x, (ye + ym) / 2, PZ + .60), .042, c["green"], seg=10, capm=c["white"])
    r.done("hk_pavroof"); sign(c, "hk_sign2", (0, yf - .24, PZ + .06), .92, 0, 8)
    # 하늘과 겨울 아침 해
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
    e = rp.color_ramp.elements; e[0].position = 0; e[0].color = W.srgb((255, 232, 208)); e[1].position = .75; e[1].color = W.srgb((112, 172, 232)); q = e.new(.16); q.color = W.srgb((206, 226, 244)); bg.inputs[1].default_value = 1.0
    s = bpy.data.lights.new("sun", "SUN"); s.energy = 3.3; s.angle = R(4); s.color = (1, .90, .76); so = bpy.data.objects.new("sun", s); so.rotation_mode = "QUATERNION"; from mathutils import Vector; so.rotation_quaternion = Vector((-.62, -.24, .74)).to_track_quat("Z", "Y"); W.coll().objects.link(so)
    area((2.5, 1.5, 5.5), (0, -8.2, 1.6), 5.0, 420, (1, .93, .82))
    area((0, L - 1.2, 1.95), (0, L - .2, 0), 2.6, 26, (1, .93, .84), 1.2)
    e0, e1, e2 = rp.color_ramp.elements[0], rp.color_ramp.elements[1], rp.color_ramp.elements[2]
    SKY = {"day": ((255, 232, 208), (206, 226, 244), (112, 172, 232), 1.0), "dawn": ((255, 196, 160), (240, 204, 214), (132, 152, 206), .80), "gold": ((255, 206, 112), (255, 226, 178), (146, 190, 234), 1.08)}
    rim = bpy.data.lights.new("rim", "SUN"); rim.angle = R(6); rim.color = (1, .74, .36); rim.energy = 0
    ro = bpy.data.objects.new("rim", rim); ro.rotation_mode = "QUATERNION"; ro.rotation_quaternion = Vector((.10, .90, .42)).to_track_quat("Z", "Y"); W.coll().objects.link(ro); ro.visible_glossy = False
    sun_ball = ball_sun()

    def sky(a="day", b="day", k=0.0, rise=None, spin=0.0):
        """하늘색을 a → b 로 k 만큼 섞고, rise(0~1) 만큼 볼링공 해를 띄운다. rise=None 이면 해 없음."""
        A, B_ = SKY[a], SKY[b]
        for el, i in ((e0, 0), (e1, 1), (e2, 2)):
            p, q_ = W.srgb(A[i]), W.srgb(B_[i]); el.color = tuple(p[j] * (1 - k) + q_[j] * k for j in range(4))
        bg.inputs[1].default_value = A[3] * (1 - k) + B_[3] * k
        g_ = 0 if rise is None else max(0.0, min(1.0, rise)); rim.energy = 2.6 * g_; s.energy = 3.3 - .9 * (0 if rise is None else 1 - g_)
        s.color = (1, .90 - .06 * g_, .76 - .16 * g_); sun_ball(rise, spin)
    return {"cover": cover, "key": 50, "sky": sky}


def ball_sun():
    """새해 해 = 볼링공. 스스로 빛나는 주황·금색 소용돌이 공(특정 제품 무늬 아님) + 부드러운 빛무리 + 천천히 도는 햇살."""
    from PIL import Image
    import detail as D
    n = 900; y, x = np.mgrid[0:n, 0:n]; dx, dy = (x - n / 2) / (n / 2), (y - n / 2) / (n / 2); r = np.hypot(dx, dy); a = np.arctan2(dy, dx)
    halo = np.clip(np.exp(-((r - .30) / .20) ** 2 * (r > .30)) * .85 + .25 * np.exp(-r * 3.2), 0, 1) * np.clip((1 - r) / .25, 0, 1)
    w_ = .5 + .5 * np.cos(a * 14); ray = (1 / (1 + np.exp(-(w_ - .5) * 16))) * np.clip((r - .24) / .08, 0, 1) * np.clip(1 - r, 0, 1) ** 1.15 * .62
    for name, al, col in (("hk_halo", halo, (255, 226, 140)), ("hk_rays", ray, (255, 236, 176))):
        im = np.zeros((n, n, 4), "uint8"); im[..., :3] = col; im[..., 3] = (np.clip(al, 0, 1) * 255).astype("uint8"); Image.fromarray(im).save(os.path.join(W.TEX, name + ".png"))
    E = W.empty("ballsun", (0, 100, -30)); bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1); b = bpy.context.object
    for p in b.data.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new("ballsun"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; ln = nt.links.new
    tc = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.05; nz.inputs["Detail"].default_value = 3; nz.inputs["Distortion"].default_value = 2.2
    rp = N("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .32; rp.color_ramp.elements[0].color = W.srgb((255, 96, 24)); rp.color_ramp.elements[1].position = .68; rp.color_ramp.elements[1].color = W.srgb((255, 132, 28))
    for q, cc in ((.44, (255, 140, 30)), (.52, (255, 206, 84)), (.58, (255, 156, 38))):
        rp.color_ramp.elements.new(q).color = W.srgb(cc)
    lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = W.srgb((255, 236, 150))
    em = N("ShaderNodeEmission"); em.inputs[1].default_value = 1.12; ot = N("ShaderNodeOutputMaterial")
    ln(tc.outputs["Object"], nz.inputs["Vector"]); ln(nz.outputs[0], rp.inputs[0]); ln(lw.outputs["Facing"], mx.inputs[0]); ln(rp.outputs[0], mx.inputs[6]); ln(mx.outputs[2], em.inputs[0]); ln(em.outputs[0], ot.inputs[0])
    b.data.materials.append(m); b.parent = E
    from mathutils import Vector
    ca, sa = math.cos(R(24)), math.sin(R(24)); hole = W.mat((92, 26, 8), .9, emit=.35)
    for hx, hz, hr in ((-.155, .40, .115), (.155, .40, .115), (0, -.34, .135)):
        hx, hz = hx * ca + hz * sa, -hx * sa + hz * ca; d = Vector((hx, -math.sqrt(1 - hx * hx - hz * hz), hz))
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=hr, depth=.02, location=d * (1 - hr * hr / 2 + .006)); h = bpy.context.object
        h.rotation_mode = "QUATERNION"; h.rotation_quaternion = d.to_track_quat("Z", "Y"); h.data.materials.append(hole); h.parent = b
    ha = W.plane((0, 0, 0), (2, 2), D.alpha_img_mat(os.path.join(W.TEX, "hk_halo.png"), 1.25), rot=(R(90), 0, 0)); ry = W.plane((0, 0, 0), (2, 2), D.alpha_img_mat(os.path.join(W.TEX, "hk_rays.png"), 1.2), rot=(R(90), 0, 0))
    objs = [b] + list(b.children) + [ha, ry]; RS = 12.0

    def put(rise, spin=0.0):
        for o in objs:
            o.hide_render = rise is None
        if rise is None:
            return
        el = R(-3.6 + 13.1 * rise); c = Vector((0, 100, 1.12 + 105.3 * math.tan(el))); E.location = c; b.scale = (RS,) * 3; b.rotation_euler = (0, 0, R(-16 + 14 * rise))
        ha.location = c + Vector((0, 3, 0)); ha.scale = (RS * 3.0, RS * 3.0, 1); ry.location = c + Vector((0, 4, 0)); q = .55 + .45 * rise; ry.scale = (RS * 4.4 * q, RS * 4.4 * q, 1); ry.rotation_euler = (R(90), R(spin), 0)
    put(None)
    return put


def hanok(kind="hall"):
    return hall() if kind == "hall" else yard()
