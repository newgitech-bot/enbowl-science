"""EP.17 오일 패턴표 읽는 법 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep17.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)
장소: 볼링장 world.alley() 기본값(하얀 톤·천장 7.5m·레인 30개, 주 무대는 x=0 레인) + 연구실 sets.lab(X=90)
등장인물: 앤볼(설명) · rookie(질문하는 동호인)
예시 패턴: Kegel 'Easy Street V2' 패턴 시트(39 ft, 22.4 mL, 12.00:1, 앞 12.8 mL · 뒤 9.6 mL, 브러시 34 ft).
  보드별 오일(컴포지트)은 시트의 로드 표(시작·끝 보드, 로드 수, 50µL)로 직접 계산해 코드로 다시 그린다.
샷: hook(볼링장 패턴표 앞 루키 고개 갸웃, 바닥 광각 → 패턴표 망원 푸시인)
    sheet(연구실 큰 화면에 다시 그린 패턴표, 앤볼이 가리킴 → 화면 망원)
    length(레인 바닥에서 오일이 39 ft 까지 번짐 → 높은 옆 부감 + 39 ft 표지)
    dry(천장 수직 부감, 레인이 세로로 꽉 참: 마른 21 ft 깜빡 + 볼이 마른 구간에서 휨 → 볼 추적 접사)
    volume(연구실 책상 눈금 실린더에 22.4 mL 차오름, 접사 → 루키 놀람)
    graph(파울라인 뒤 바닥: 보드별 막대가 가운데부터 솟음 → 비스듬한 부감)
    ratio(가운데 막대 주황·바깥 파랑 강조, 망원 → 루키 반응)
    sport(막대가 3:1 모양 예시로 낮아짐, 기울인 옆 구도)
    passes(레인 정비기가 앞으로 28 ft 까지 오일 → 39 ft 까지 브러시 → 돌아오며 33~6 ft 오일, 옆 추적 → 부감 타임랩스)
    rule(연구실 화이트보드 '패턴 길이 − 31' → '39 − 31 = 8', 앤볼 손 들기 → 화면 접사)
    apply(천장 부감: 8번 보드 39 ft 표시, 루키 투구가 그 근처로 빠져나가 휨 → 핀 데크 스트라이크)
    summary(둘이 레인 앞, 크레인 다운)
"""
import json
import math
import os
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402
import sets as S   # noqa: E402

R = math.radians
FPS = 24
tl = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], round(s["start"] * FPS), round(s["end"] * FPS)) for s in tl["shots"]]

bpy.ops.wm.read_factory_settings(use_empty=True)
L = W.L
BR = 0.17
HIDE = (0, 0, -6)
FT = 0.3048
X0 = 0.0                       # 주 무대 레인
xs = W.alley()                 # 기본값: 레인 30개, 하얀 톤, 천장 7.5m
CEIL = [o for o in bpy.data.objects if o.type in ("MESH", "FONT") and o.location.z > 2.4 and abs(o.location.x) < 40]
LAB = S.lab(90.0)
LX = 90.0
PINS = W.pin_set(X0, "m")
P0 = {p.name: p.location.copy() for p in PINS}

# ---------------- 패턴 데이터 (Kegel Easy Street V2 시트의 로드 표) ----------------
# (왼쪽 보드, 오른쪽 보드(오른쪽부터 센 번호), 로드 수, 시작 ft, 끝 ft)
FWD = [(2, 2, 2, 0, 3), (10, 10, 4, 3, 13), (11, 11, 2, 13, 18), (13, 13, 4, 18, 28), (2, 2, 0, 28, 33), (2, 2, 0, 33, 39)]
REV = [(2, 2, 0, 34, 33), (14, 14, 2, 33, 28), (13, 13, 4, 28, 18), (12, 12, 4, 18, 10), (11, 11, 2, 10, 6), (2, 2, 0, 6, 0)]
UL = 50
comp = [0] * 40                # 보드 1~39 (인덱스 = 왼쪽부터 보드 번호)
for rows in (FWD, REV):
    for a, b, n, s0, s1 in rows:
        for i in range(a, 40 - b + 1):
            comp[i] += n * UL
CMAX = max(comp)               # 1200 µL (가운데), 바깥 3~7번은 100 µL → 12:1


def bx(board):
    """오른손 볼러 기준 보드 번호(오른쪽 거터 쪽이 1번) → x"""
    return X0 + W.LANE_W / 2 - (board - 0.5) * W.LANE_W / 39


# ---------------- 텍스처 ----------------
def _tex():
    from PIL import Image, ImageDraw
    os.makedirs(W.TEX, exist_ok=True)
    f = S._font
    NAV, ORG, BLU, GRY = (32, 36, 72), (255, 114, 0), (40, 130, 230), (120, 126, 140)
    out = {}

    def sheet(hl):
        w, h = 1280, 700
        im = Image.new("RGB", (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, 86), fill=NAV)
        d.text((40, 43), "EASY STREET V2", font=f("Black", 50), fill=(255, 255, 255), anchor="lm")
        d.text((w - 40, 43), "KEGEL · 하우스 패턴", font=f("Bold", 34), fill=(255, 200, 150), anchor="rm")
        cells = [("length", "길이", "39 ft"), ("volume", "총 오일량", "22.4 mL"), ("ratio", "비율", "12.00:1"),
                 ("passes", "앞으로", "12.8 mL"), ("passes", "돌아오며", "9.6 mL"), ("brush", "브러시", "34 ft")]
        cw = (w - 80) / 6
        for i, (k, lab, val) in enumerate(cells):
            x0 = 40 + i * cw
            on = k == hl
            d.rounded_rectangle((x0 + 6, 110, x0 + cw - 6, 250), 18, fill=(255, 240, 225) if on else (244, 246, 250),
                                outline=ORG if on else (220, 224, 232), width=7 if on else 2)
            d.text((x0 + cw / 2, 148), lab, font=f("Bold", 30), fill=GRY, anchor="mm")
            d.text((x0 + cw / 2, 208), val, font=f("Black", 44), fill=ORG if on else NAV, anchor="mm")
        # 보드별 그래프 (시트 숫자로 계산)
        gx0, gx1, gy0, gy1 = 70, w - 70, 300, 640
        on = hl in ("graph", "ratio")
        d.rounded_rectangle((40, 280, w - 40, 680), 18, outline=ORG if on else (220, 224, 232), width=7 if on else 2)
        d.text((60, 310), "보드별 오일", font=f("Bold", 30), fill=GRY, anchor="lm")
        bw = (gx1 - gx0) / 39
        for i in range(1, 40):
            v = comp[i] / CMAX
            hh = (gy1 - gy0 - 50) * v
            c = ORG if (on and 14 <= i <= 26) else (BLU if (on and (i <= 9 or i >= 31)) else (90, 100, 130))
            d.rectangle((gx0 + (i - 1) * bw + 3, gy1 - hh, gx0 + i * bw - 3, gy1), fill=c)
        d.line((gx0, gy1, gx1, gy1), fill=NAV, width=3)
        for b, lab in ((1, "1"), (20, "20"), (39, "39")):
            d.text((gx0 + (b - 0.5) * bw, gy1 + 22), lab, font=f("Bold", 24), fill=GRY, anchor="mm")
        p = os.path.join(W.TEX, f"ep17_sheet_{hl}.png"); im.save(p); return p

    for hl in ("none", "length", "volume", "graph", "ratio", "passes"):
        out["sheet_" + hl] = sheet(hl)

    # 세로 포스터(볼링장 안내판)
    im = Image.new("RGB", (600, 840), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 600, 120), fill=NAV)
    d.text((300, 60), "오늘의 오일 패턴", font=f("Black", 54), fill=(255, 255, 255), anchor="mm")
    d.text((300, 175), "EASY STREET V2", font=f("Black", 50), fill=NAV, anchor="mm")
    for j, (lab, val) in enumerate((("길이", "39 ft"), ("총량", "22.4 mL"), ("비율", "12.00:1"))):
        d.text((90, 260 + j * 80), lab, font=f("Bold", 40), fill=GRY, anchor="lm")
        d.text((510, 260 + j * 80), val, font=f("Black", 46), fill=ORG, anchor="rm")
    gx0, bw = 50, 500 / 39
    for i in range(1, 40):
        hh = 300 * comp[i] / CMAX
        d.rectangle((gx0 + (i - 1) * bw + 2, 790 - hh, gx0 + i * bw - 2, 790), fill=(90, 100, 130))
    out["poster"] = os.path.join(W.TEX, "ep17_poster.png"); im.save(out["poster"])

    # 레인 오일 지도: 가로 = 보드 39개, 세로 = 0~60 ft (ft 당 10px). 앞·뒤 패스 따로.
    def oilmap(rows, name, col):
        im = Image.new("RGBA", (390, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        dens = [[0.0] * 60 for _ in range(40)]
        for a, b, n, s0, s1 in rows:
            lo, hi = sorted((s0, s1))
            if n == 0 or hi <= lo:
                continue
            for i in range(a, 40 - b + 1):
                for ft in range(lo, hi):
                    dens[i][ft] += n * UL / (hi - lo)
        for i in range(1, 40):
            for ft in range(60):
                v = min(1.0, dens[i][ft] / 60.0)
                if v <= 0:
                    continue
                # 이미지 x: 왼쪽 = 왼쪽 거터 쪽(보드 39 → 화면 왼쪽). 오른손 기준 보드 1 은 오른쪽.
                xx = (39 - i) * 10
                d.rectangle((xx, 599 - (ft + 1) * 10, xx + 9, 599 - ft * 10), fill=col + (int(60 + 170 * v),))
        p = os.path.join(W.TEX, name + ".png"); im.save(p); return p

    out["oil_fwd"] = oilmap(FWD, "ep17_oil_fwd", (40, 140, 255))
    out["oil_rev"] = oilmap(REV, "ep17_oil_rev", (40, 140, 255))
    out["oil_all"] = oilmap(FWD + REV, "ep17_oil_all", (40, 140, 255))

    def board(name, lines, size=110):
        im = Image.new("RGB", (1280, 700), (252, 252, 250)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 1280, 18), fill=ORG)
        y = 350 - (len(lines) - 1) * size * 0.65
        for parts in lines:
            tw = sum(d.textlength(t, font=f("Black", size)) for t, _ in parts)
            x = 640 - tw / 2
            for t, c in parts:
                d.text((x, y), t, font=f("Black", size), fill=c, anchor="lm")
                x += d.textlength(t, font=f("Black", size))
            y += size * 1.3
        p = os.path.join(W.TEX, name + ".png"); im.save(p); return p

    out["rule1"] = board("ep17_rule1", [[("31 법칙", ORG)], [("패턴 길이 − 31", NAV)], [("= 빠져나갈 보드", GRY)]], 104)
    out["rule2"] = board("ep17_rule2", [[("39 − 31 = ", NAV), ("8", ORG)], [("8번 보드쯤", GRY)]], 150)
    out["ml"] = board("ep17_ml", [[("22.4 mL", ORG)]], 220)
    for t, nm in (("39 ft", "ft39"), ("21 ft", "ft21"), ("28 ft", "ft28"), ("8번", "b8"), ("12배", "x12"), ("3:1", "r3")):
        out[nm] = S.tex_sign("ep17_" + nm, t, (255, 255, 255), fg=ORG if nm in ("ft39", "b8", "x12") else NAV,
                             w=520, h=240, size=150)
    return out


T = _tex()

# ---------------- 등장인물 ----------------
CH = {"E": S.person("enbowl", HIDE, 0, "smile"), "K": S.person("rookie", HIDE, 0, "smile")}
FACE = {"E": "smile", "K": "smile"}
BALL = W.ball((255, 200, 60), slash=None)
BALL_E = W.ball(W.CHAR)

# ---------------- 소품 ----------------
# 볼링장 안내판 (어프로치 옆 이젤)
EASEL = W.empty("easel", HIDE)
W.box((0, 0, 1.3), (1.15, 0.06, 1.6), (40, 44, 60), 0.02, P=EASEL)
W.plane((0, -0.035, 1.3), (1.0, 1.4), W.img_mat(T["poster"], 0.6), rot=(R(90), 0, 0), P=EASEL)
for k in (-1, 1):
    W.box((0.45 * k, 0.05, 0.3), (0.05, 0.05, 0.6), (40, 44, 60), 0, P=EASEL)
# 연구실 큰 화면 위 패턴 시트 (재질을 샷마다 바꿈)
SCREEN = W.plane(HIDE, (3.2, 1.75), W.img_mat(T["sheet_none"], 0.8), rot=(R(90), 0, 0))
SHEET_M = {k[6:]: W.img_mat(v, 0.8) for k, v in T.items() if k.startswith("sheet_")}
BOARD_M = {k: W.img_mat(T[k], 0.8) for k in ("rule1", "rule2", "ml")}
# 오일 지도 (레인 위 얇은 판, 아래 끝이 파울라인이 되게 empty 에 붙임)
OIL = {}
for k in ("oil_fwd", "oil_rev", "oil_all"):
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(T[k])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Emission Strength"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.08
    e = W.empty(k + "_e", HIDE)
    W.plane((0, L / 2, 0), (W.LANE_W, L), m, P=e)
    OIL[k] = e
# 마른 구간 표시
DRY = W.box(HIDE, (W.LANE_W, 21 * FT, 0.004), (255, 190, 90), 0.0, emit=1.2)
# 표지판 (거리·배수)
SIGN = {}
for k in ("ft39", "ft21", "ft28", "b8", "x12", "r3"):
    e = W.empty("sg_" + k, HIDE)
    W.box((0, 0.02, 0), (1.12, 0.03, 0.52), (40, 44, 60), 0.03, P=e)
    W.plane((0, -0.001, 0), (1.04, 0.48), W.img_mat(T[k], 1.0), rot=(R(90), 0, 0), P=e)
    SIGN[k] = e
# 보드 표시줄 (39 ft, 8번 보드)
LINE39 = W.box(HIDE, (W.LANE_W + 0.4, 0.05, 0.01), (255, 114, 0), 0, emit=3.0)
MARK8 = W.box(HIDE, (W.LANE_W / 39 * 1.6, 0.5, 0.012), (255, 114, 0), 0, emit=4.0)
# 보드별 막대 (컴포지트)
BARS = []
M_BAR = {"n": W.mat((70, 100, 190), 0.35, emit=0.2), "c": W.mat((255, 114, 0), 0.35, emit=1.4),
         "o": W.mat((40, 150, 255), 0.35, emit=1.4)}
for i in range(1, 40):
    o = W.box(HIDE, (W.LANE_W / 39 * 0.7, 0.12, 1.0), None, 0.004, m=M_BAR["n"])
    BARS.append(o)
# 눈금 실린더
CYL = W.empty("cyl", HIDE)
W.box((0, 0, 0.02), (0.36, 0.36, 0.04), (60, 64, 80), 0.01, P=CYL)
for kx, ky in ((-1, 0), (1, 0), (0, 1)):
    W.box((0.15 * kx, 0.15 * ky, 0.42), (0.02 if kx else 0.3, 0.02 if not kx else 0.3, 0.8), (200, 225, 245), 0.0,
          rough=0.05, P=CYL)
for j in range(8):
    W.box((0.1, -0.152, 0.12 + j * 0.09), (0.08, 0.004, 0.008), (40, 44, 60), 0, P=CYL)
LIQ = W.box(HIDE, (0.28, 0.28, 1.0), (240, 190, 60), 0.0, rough=0.1, emit=0.5)
LIQ_TOP = 0.72
# 레인 정비기
MACH = W.empty("mach", HIDE)
W.box((0, 0, 0.22), (W.LANE_W + 0.2, 0.75, 0.38), (205, 210, 220), 0.04, P=MACH)
W.box((0, -0.38, 0.22), (W.LANE_W + 0.22, 0.03, 0.12), (255, 114, 0), 0.01, emit=1.0, P=MACH)
W.box((0, 0.1, 0.46), (0.5, 0.3, 0.1), (60, 64, 80), 0.02, P=MACH)
for k in (-1, 1):
    W.box((0.42 * k, 0.1, 0.52), (0.06, 0.06, 0.04), (60, 230, 120), 0, emit=4.0, P=MACH)
# 하트·반짝 대신 쓸 큰 화살표 (8번 보드)
ARROW = W.empty("arrow", HIDE)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.16, depth=0.3, location=(0, 0, 0), rotation=(R(180), 0, 0))
a = bpy.context.object
a.data.materials.append(W.mat((255, 114, 0), 0.4, emit=3.0))
a.parent = ARROW

W.lights_world()
S._fill_light((X0, -3.0, 3.5), 300)
cam = W.camera()
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))


# ---------------- 도구 ----------------
def look2(loc, target, lens, roll=0.0, focus=None, fstop=None):
    W.look(cam, loc, target, lens)
    if roll:
        d = (Vector(target) - Vector(loc)).normalized()
        cam.rotation_quaternion = Quaternion(d, R(roll)) @ cam.rotation_quaternion
    cam.data.dof.use_dof = focus is not None
    if focus is not None:
        cam.data.dof.focus_distance = focus
        cam.data.dof.aperture_fstop = fstop or 2.8


def ceiling(on):
    for o in CEIL:
        o.hide_render = not on


def top(x, y, z, lens=18, yaw=0.0):
    """천장을 숨기고 수직으로 내려다보기 (화면 위쪽 = 레인 방향 +y)"""
    ceiling(False)
    cam.location = (x, y, z)
    cam.data.lens = lens
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = Quaternion((0, 0, 1), R(yaw))
    cam.data.dof.use_dof = False


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def whip(t, amt=25.0, d=0.18):
    return amt * (1 - smooth(t / d))


def cut(t, bounds):
    t0 = 0.0
    for i, b in enumerate(bounds):
        if t < b:
            return i, t - t0
        t0 = b
    return len(bounds), t - t0


def keys(u, pts):
    if u <= pts[0][0]:
        return pts[0][1]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u <= u1:
            return v0 + (v1 - v0) * smooth((u - u0) / (u1 - u0))
    return pts[-1][1]


def face(key, kind):
    if FACE[key] != kind:
        W.set_face(CH[key], kind)
        FACE[key] = kind


def reset(J, loc, rz=0.0):
    J["root"].location = loc
    J["root"].rotation_euler = (0, 0, rz)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)


def idle(J, t, ph=0.0):
    J["root"].location.z += 0.01 * abs(math.sin(t * 2.2 + ph))


def point(J, k=1.0, side="R"):
    """팔을 앞·위로 들어 가리킴"""
    J["sh" + side].rotation_euler = (R(-120) * k, 0, R(10 if side == "R" else -10) * k)


def oil(name, top_ft=60.0, bot_ft=0.0):
    """오일 지도를 bot_ft~top_ft 구간만 보이게 (y 방향으로 잘라 늘림)"""
    e = OIL[name]
    if top_ft <= bot_ft:
        return
    e.location = (X0, bot_ft * FT, 0.004 + 0.001 * ("rev" in name))
    pl = e.children[0]
    # 판은 0~60 ft 전체 그림이라 보이는 부분만 남기려면 UV 대신 높이를 줄인다: 아래부터 top_ft 까지
    sy = (top_ft - bot_ft) / 60.0
    e.scale = (1, sy, 1)
    pl.data.uv_layers.active.data.foreach_set("uv", [c for v in ((0, bot_ft / 60), (1, bot_ft / 60), (1, top_ft / 60),
                                                                  (0, top_ft / 60)) for c in v])


def sign(k, loc, s=1.0, rz=0.0):
    e = SIGN[k]
    e.location = loc
    e.scale = (s, s, s)
    e.rotation_euler = (0, 0, rz)


def bars(t_on, mode="n", flat=0.0, z0=0.0, y=1.2):
    """보드별 막대를 가운데부터 차례로 세운다. flat: 0 → 실제 12:1, 1 → 3:1 모양 예시"""
    for i, o in enumerate(BARS, start=1):
        k = ease_out((t_on - 0.025 * abs(i - 20)) / 0.4)
        if k <= 0:
            continue
        v = comp[i] / CMAX
        if flat:
            v3 = 1 / 3 + (2 / 3) * max(0.0, 1 - abs(i - 20) / 14) ** 0.7 if 2 <= i <= 38 else 0.0
            v = v + (v3 - v) * smooth(flat)
        h = max(0.02, 1.25 * v) * k
        o.location = (bx(i), y, z0 + h / 2)
        o.scale = (1, 1, h)
        st = "n"
        if mode == "ratio":
            st = "c" if 14 <= i <= 26 else ("o" if (i <= 9 or i >= 31) else "n")
        o.data.materials[0] = M_BAR[st]


def pins_reset():
    for p in PINS:
        p.rotation_mode = "QUATERNION"
        p.location = P0[p.name].copy()
        p.rotation_quaternion = Quaternion()


def pins_pose(t_after, hit_x):
    hit = Vector((hit_x, L - 0.86, 0))
    for i, p in enumerate(PINS):
        base = P0[p.name]
        p.rotation_mode = "QUATERNION"
        p.location = base.copy()
        p.rotation_quaternion = Quaternion()
        if t_after <= 0:
            continue
        d = base - hit
        d.z = 0
        dist = d.length
        d = (d.normalized() if dist > 1e-3 else Vector((0, 1, 0))) + Vector((0, 0.6, 0))
        d.normalize()
        k = smooth((t_after - dist / 3.0) / 0.35)
        if k <= 0:
            continue
        p.rotation_quaternion = Quaternion(Vector((0, 0, 1)).cross(d).normalized(), math.pi / 2 * k + 0.25 * k * (i % 3))
        p.location = base + d * 0.4 * k + Vector((0, 0, 0.08 * math.sin(math.pi * k)))


def ball_path(s, b0=12.0, bexit=8.0, exit_ft=39.0, bpocket=17.5):
    """오일 구간에서는 거의 곧게(보드 b0 → bexit), 39 ft 를 지나 마른 구간에서 포켓으로 휜다."""
    yend = L - 0.95
    y = s * yend
    ye = exit_ft * FT
    if y <= ye:
        u = y / ye
        b = b0 + (bexit - b0) * (1 - (1 - u) ** 1.6)
    else:
        u = (y - ye) / (yend - ye)
        b = bexit + (bpocket - bexit) * u ** 1.7
    return Vector((bx(b), y, BR))


Y0, YF, REL_U, TA, TRAVEL = -4.0, -0.6, 0.86, 1.9, 2.2


def approach(J, x, u):
    reset(J, (x, Y0, 0), math.pi)
    y = Y0 + (YF - Y0) * min(1, u / 0.9) ** 1.2
    J["root"].location = (x, y, -0.03 * smooth((u - 0.7) / 0.2))
    J["hips"].rotation_euler.x = R(-20) * smooth((u - 0.6) / 0.3)
    ph = min(u, 0.75) / 0.75 * 4 * math.pi
    amp = R(26) * (1 - smooth((u - 0.7) / 0.1))
    k = smooth((u - 0.7) / 0.2)
    J["legL"].rotation_euler.x = amp * math.sin(ph) + R(35) * k
    J["legR"].rotation_euler.x = -amp * math.sin(ph) - R(55) * k
    a = keys(u, [(0, 35), (0.18, 50), (0.38, -5), (0.62, -75), (0.82, 5), (REL_U, 35), (1.0, 125)])
    J["shR"].rotation_euler = (R(a), 0, 0)
    J["shL"].rotation_euler = (R(-20) * (1 - smooth((u - 0.3) / 0.3)), R(-75) * smooth((u - 0.3) / 0.4), 0)


def hand_pos(J):
    bpy.context.view_layer.update()
    sh = J["shR"].matrix_world.translation
    h = J["handR"].matrix_world.translation
    return h + (h - sh).normalized() * (BR * 0.9)


def throw(key, b, t, t0, x=X0 + 0.25, **kw):
    """t0 에 투구 시작. 반환: 핀에 맞은 뒤 지난 시간(음수면 아직)"""
    J = CH[key]
    u = (t - t0) / TA
    if u < 0:
        reset(J, (x, Y0, 0), math.pi)
        J["shR"].rotation_euler = (R(-35), 0, R(8))
        J["shL"].rotation_euler = (R(-35), 0, R(-8))
        bpy.context.view_layer.update()
        b.location = J["root"].matrix_world @ Vector((0, -0.42, 0.62))
        return -9
    approach(J, x, min(u, 1.0))
    t_rel = t0 + TA * REL_U
    if t < t_rel:
        b.location = hand_pos(J)
        return -9
    s = (t - t_rel) / TRAVEL
    if s <= 1:
        p = ball_path(s, **kw)
        b.location = p
        b.rotation_euler = (-(p.y) / BR, 0, 0)
    else:
        b.location = HIDE
    return t - t_rel - TRAVEL


def on_lab_screen(mkey):
    SCREEN.location = (LX, 6.30, 1.75)
    SCREEN.data.materials[0] = mkey


# ---------------- 프레임 ----------------
def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    ceiling(True)
    for k, J in CH.items():
        J["root"].location = HIDE
        face(k, "smile")
    for b in (BALL, BALL_E):
        b.location = HIDE
        b.rotation_euler = (0, 0, 0)
    SCREEN.location = HIDE
    for o in [EASEL, DRY, LINE39, MARK8, CYL, LIQ, MACH, ARROW] + BARS + list(OIL.values()) + list(SIGN.values()):
        o.location = HIDE
        o.scale = (1, 1, 1)
        o.rotation_euler = (0, 0, 0)
    pins_reset()
    cam.rotation_mode = "QUATERNION"
    cam.data.dof.use_dof = False
    E, K = CH["E"], CH["K"]

    if name == "hook":
        # 어프로치 위 이젤의 패턴표 앞, 루키가 고개를 갸웃
        EASEL.location = (X0 + 1.05, -1.9, 0)
        EASEL.rotation_euler = (0, 0, R(-8))           # 판 앞면이 어프로치 뒤쪽(-y)을 보게
        reset(K, (X0 + 0.55, -3.3, 0), R(180) - R(12))
        reset(E, (X0 + 1.75, -3.5, 0), R(180) + R(25))
        idle(K, t); idle(E, t, 1.0)
        tilt = smooth((t - 0.6) / 0.5)
        K["head"].rotation_euler.y = R(16) * tilt
        K["shR"].rotation_euler = (R(-150) * tilt, 0, R(20) * tilt)   # 머리 긁기
        face("K", "nervous" if t > 0.6 else "smile")
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 이젤 옆 바닥 광각: 판 너머로 둘의 얼굴
            u = smooth(tc / (dur * 0.5))
            look2((X0 - 0.3 + 0.2 * u, -1.0, 0.35), (X0 + 1.0, -3.4, 1.15), 18, roll=8 - 3 * u)
        else:        # 루키 어깨 너머 망원 → 패턴표로 푸시인
            u = smooth(tc / (dur * 0.5))
            look2((X0 + 1.6, -5.4 + 1.4 * u, 1.75), (X0 + 1.05, -1.9, 1.35), 45 + 25 * u, roll=whip(tc, -14),
                  focus=3.5 - 1.3 * u, fstop=2.8)
    elif name == "sheet":
        on_lab_screen(SHEET_M["none"])
        reset(E, (LX + 1.9, 4.9, 0), R(-30))
        reset(K, (LX - 1.2, 3.3, 0), R(200))
        idle(E, t); idle(K, t, 1.0)
        point(E, ease_out((t - 0.2) / 0.35), "L")
        E["head"].rotation_euler.z = R(-35)
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 바닥 가까이 광각, 화면과 둘
            look2((LX + 2.8, 1.0, 0.4), (LX - 0.2, 6.0, 1.6), 18, roll=-6 + whip(tc, -16))
        else:        # 화면 정면 망원
            u = smooth(tc / (dur * 0.5))
            look2((LX, 0.8 - 0.6 * u, 1.75), (LX, 6.3, 1.75), 32, roll=0)
    elif name == "length":
        k = smooth((t - 0.3) / 2.2)
        oil("oil_all", 39 * k)
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 파울라인 바닥에서 레인 따라 (오일 번지는 광택)
            look2((X0 + 0.25, -0.6, 0.22), (X0, 12.0, 0.0), 20, roll=-5)
        else:        # 높은 옆 부감 + 39 ft 표지
            LINE39.location = (X0, 39 * FT, 0.008)
            sign("ft39", (X0 - 1.5, 39 * FT, 0.9), 1.7 * ease_out((tc - 0.1) / 0.3), R(-90) + R(40))
            u = smooth(tc / (dur * 0.5))
            look2((X0 - 4.6, 4.0 + 2.0 * u, 3.6), (X0, 10.0, 0.0), 22, roll=whip(tc, 18))
    elif name == "dry":
        oil("oil_all", 39)
        LINE39.location = (X0, 39 * FT, 0.008)
        bl = 0.6 + 0.4 * math.sin(t * 7)
        DRY.location = (X0, 39 * FT + 21 * FT / 2, 0.003)
        DRY.scale = (1, 1, 1) if bl > 0.25 else (1, 1, 1)
        DRY.data.materials[0] = W.mat((255, 190, 90), 0.0, emit=round(0.4 + 1.2 * bl, 1))
        s = max(0.0, (t - 0.4) / (dur - 1.0))
        if s <= 1:
            BALL.location = ball_path(s)
            BALL.rotation_euler = (-(BALL.location.y) / BR, 0, 0)
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 천장 수직 부감: 레인이 세로로 화면을 채움
            sign("ft21", (X0 - 1.9, 50 * FT, 0.03), 2.4 * ease_out((tc - 0.3) / 0.3))
            SIGN["ft21"].rotation_euler = (R(-90), 0, 0)   # 바닥에 눕혀 위에서 읽히게
            top(X0, 9.4, 12.0, 24)
        else:        # 볼 추적 낮은 접사: 마른 구간에서 휘는 순간
            bl_ = BALL.location if BALL.location.z > 0 else Vector((bx(14), L - 3, BR))
            look2((bl_.x - 1.0, bl_.y - 2.4, 0.45), (bl_.x, bl_.y + 1.0, 0.15), 30, roll=-10 + whip(tc, -18))
    elif name == "volume":
        dx, dy = LX + 3.4, 4.2
        CYL.location = (dx - 0.35, dy - 0.15, 0.81)
        k = ease_out((t - 0.2) / 2.2)
        h = max(0.005, LIQ_TOP * 0.82 * k)
        LIQ.location = (dx - 0.35, dy - 0.15, 0.85 + h / 2)
        LIQ.scale = (1, 1, h)
        on_lab_screen(BOARD_M["ml"])
        reset(K, (dx + 0.55, dy - 1.0, 0), R(-20))
        face("K", "wow" if t > dur * 0.55 else "smile")
        K["hips"].rotation_euler.x = R(10)
        c, tc = cut(t, [dur * 0.55])
        if c == 0:   # 실린더 접사, 낮은 각도
            look2((dx - 0.35 - 0.25, dy - 1.25, 1.0), (dx - 0.35, dy - 0.15, 1.15), 40, roll=6, focus=1.15, fstop=2.0)
        else:        # 루키 놀람, 실린더 너머
            look2((dx - 1.4, dy - 3.3, 1.5), (dx + 0.15, dy - 0.8, 1.15), 30, roll=whip(tc, 12))
    elif name == "graph":
        oil("oil_all", 39)
        bars(t - 0.2)
        c, tc = cut(t, [dur * 0.55])
        if c == 0:   # 파울라인 뒤 바닥: 막대가 스카이라인처럼
            look2((X0 + 0.1, -0.9, 0.75), (X0, 1.2, 0.45), 24, roll=4)
        else:        # 비스듬한 부감
            u = smooth(tc / (dur * 0.45))
            look2((X0 + 2.4 - 0.6 * u, -1.0, 2.4), (X0, 1.4, 0.3), 26, roll=-8 + whip(tc, -20))
    elif name == "ratio":
        oil("oil_all", 39)
        bars(9.0, "ratio")
        c, tc = cut(t, [dur * 0.6])
        if c == 0:   # 정면 망원, 가운데 주황 vs 바깥 파랑 + 12배
            sign("x12", (X0, 1.5, 1.85), ease_out((tc - 0.4) / 0.3))
            look2((X0, -3.4, 1.05), (X0, 1.2, 0.85), 40, roll=0)
        else:        # 루키 반응 (레인 뒤에서 막대를 봄)
            reset(K, (X0 + 0.6, -1.3, 0), R(180) + R(15))
            reset(E, (X0 - 0.6, -1.5, 0), R(180) - R(15))
            face("K", "wow")
            point(E, 0.8, "R")
            look2((X0 + 1.3, 2.4, 1.0), (X0 + 0.1, -1.4, 1.1), 26, roll=whip(tc, 14))
    elif name == "sport":
        oil("oil_all", 39)
        fl = smooth((t - 0.3) / 1.0)
        bars(9.0, "ratio", flat=fl)
        sign("r3", (X0 - 0.2, 1.5, 1.85), ease_out((t - 1.0) / 0.3))
        look2((X0 - 1.2, -2.6, 1.6), (X0, 1.2, 0.7), 30, roll=8 + whip(t, -12))
    elif name == "passes":
        # 앞으로: 0.05~0.45 dur 에 0 → 39 ft (오일은 28 ft 까지), 돌아옴: 0.5~0.95 dur 에 34 → 0 ft (오일 33 → 6 ft)
        tb = dur * 0.5
        fwd = smooth((t - dur * 0.05) / (dur * 0.4)) * 39
        back = 34 - smooth((t - tb) / (dur * 0.45)) * 34
        if t < tb:
            my = fwd
            oil("oil_fwd", min(fwd, 28.0))
        else:
            my = back
            oil("oil_fwd", 28.0)
            oil("oil_rev", 33.0, max(back, 6.0) if back < 33 else 33.0)
        MACH.location = (X0, my * FT + 0.38 * (1 if t < tb else -1), 0)
        MACH.rotation_euler = (0, 0, 0 if t < tb else R(180))
        if dur * 0.28 < t < dur * 0.55:
            sign("ft28", (X0 - 1.25, 28 * FT, 0.55), ease_out((t - dur * 0.28) / 0.3), R(-90) + R(40))
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 정비기 옆 추적
            my_ = MACH.location.y
            look2((X0 - 2.0, my_ - 2.2, 1.1), (X0, my_ + 0.8, 0.2), 22, roll=10)
        else:        # 부감 타임랩스
            top(X0, 6.0, 9.0, 24, yaw=whip(tc, 12))
    elif name == "rule":
        on_lab_screen(BOARD_M["rule1" if t < dur * 0.55 else "rule2"])
        reset(E, (LX - 1.9, 4.6, 0), R(30))
        reset(K, (LX + 1.6, 3.0, 0), R(160))
        idle(E, t); idle(K, t, 1.0)
        up = ease_out((t - 0.3) / 0.4)
        E["shR"].rotation_euler = (R(-165) * up, 0, R(-10) * up)
        face("E", "happy" if t > dur * 0.55 else "smile")
        face("K", "focus" if t < dur * 0.55 else "wow")
        c, tc = cut(t, [dur * 0.38, dur * 0.55])
        if c == 0:   # 낮은 광각, 손 든 앤볼과 화면
            look2((LX - 0.6, 1.2, 0.45), (LX - 0.8, 6.0, 1.7), 20, roll=7)
        elif c == 1:  # 루키 얼굴 망원
            look2((LX + 0.7, 5.4, 1.35), (LX + 1.6, 3.0, 1.2), 45, roll=-4, focus=2.5, fstop=2.0)
        else:        # 화면 접사 '39 − 31 = 8'
            u = smooth(tc / (dur * 0.45))
            look2((LX + 0.2, 2.2 + 0.8 * u, 1.75), (LX, 6.3, 1.75), 30, roll=whip(tc, -10))
    elif name == "apply":
        oil("oil_all", 39)
        LINE39.location = (X0, 39 * FT, 0.008)
        k8 = ease_out((t - 0.2) / 0.4)
        MARK8.location = (bx(8), 39 * FT, 0.009)
        MARK8.scale = (1, k8, 1)
        ARROW.location = (bx(8), 39 * FT, 0.55 + 0.08 * math.sin(t * 6))
        ARROW.scale = (k8 * 3.0, k8 * 3.0, k8 * 3.0)
        ARROW.location.z = 0.9 + 0.12 * math.sin(t * 6)
        sign("b8", (bx(8) + 2.0, 39 * FT, 0.03), 2.2 * k8)
        SIGN["b8"].rotation_euler = (R(-90), 0, 0)
        after = throw("K", BALL, t, 0.4)
        pins_pose(after, X0 + 0.06)
        face("K", "happy" if after > 0 else "focus")
        c, tc = cut(t, [dur * 0.68])
        if c == 0:   # 천장 수직 부감 (레인 세로)
            top(X0 + 0.3, 7.6, 12.5, 24)
        else:        # 핀 데크 스트라이크
            look2((X0 - 0.5, L - 3.4, 0.75), (X0, L - 0.6, 0.3), 40, roll=-4)
    else:  # summary: 둘이 레인 앞, 크레인 다운
        oil("oil_all", 39)
        reset(K, (X0 + 0.5, -3.2, 0), R(180) + R(20))
        reset(E, (X0 - 0.6, -3.4, 0), R(180) - R(20))
        face("K", "happy"); face("E", "happy")
        point(K, 0.6 * (0.5 + 0.5 * math.sin(t * 2.0)), "R")
        k2 = smooth(t / 3.5)
        look2((X0 + 0.3, 0.6 - 0.4 * k2, 3.2 - 1.6 * k2), (X0, -3.3, 0.35), 24)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료: bg.png(레인 위 오일 막대 정면) + face.png(놀란 앤볼, 배경 투명)"""
    ceiling(True)
    for J in CH.values():
        J["root"].location = HIDE
    for o in (BALL, BALL_E, SCREEN, EASEL, MACH, CYL, LIQ, DRY, LINE39, MARK8, ARROW):
        o.location = HIDE
    oil("oil_all", 39)
    bars(9.0, "ratio")
    look2((X0, -3.0, 1.0), (X0, 1.2, 0.95), 34)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    bpy.ops.render.render(write_still=True)
    E = CH["E"]
    reset(E, (200.0, 0.0, 0), R(-15))
    face("E", "wow")
    E["shL"].rotation_euler = (0, R(-150), 0)
    E["shR"].rotation_euler = (0, R(150), 0)
    sc.render.film_transparent = True
    look2((199.7, -2.6, 1.15), (200.0, 0.0, 0.95), 40)
    sc.render.filepath = os.path.join(OUT, "face.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and sys.argv[3] == "thumb":
    thumb()
elif __name__ == "__main__":
    for f in parse(sys.argv[3]):
        frame(f)
        sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", f, flush=True)
