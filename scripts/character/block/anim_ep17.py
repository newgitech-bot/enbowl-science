"""EP.17 케겔 정비표 읽기 (대한볼링협회 2026 KBA 40) 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep17.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)

형식(2026-12-13 준서님 기획): 원본 정비표(assets/kba40/kegel_kba40.png, Kegel FLEX 시트)를 거대한 종이처럼
바닥에 깔고, 학사모를 쓴 작은 앤볼이 노란 손가락 지시봉을 들고 위에서부터 숫자를 짚는다.
카메라는 앤볼을 따라가며 걸을 땐 줌아웃, 짚을 땐 줌인. 중간에 실제 레인 컷 2번.
장소: 정비표 스튜디오(X=200) + 볼링장 world.alley() 기본값(하얀 톤·천장 7.5m·레인 30개, 주 무대 x=0 레인)
레인 위 오일 지도는 시트의 로드 표(시작·끝 보드, 로드 수, 50µL, 시작·끝 ft)로 계산해 그린다.
샷: hook(종이 전체 부감 → 앤볼이 뛰어내려 맨 위로)
    distance(Oil Pattern Distance 40)  dry(레인 컷 ①: 오일 40 ft, 마른 20 ft, 볼이 휨)
    volume(Forward 18.3 · Reverse 9.8 · Volume 28.1)  brush(Oil Per Board 50 · Reverse Brush Drop 36)
    row1(앞으로 표 1번 줄)  stop(앞으로 표 6~8번 줄 → 레인 컷 ②: 정비기가 33.5 ft 에서 오일을 멈추고 40 ft 까지)
    reverse(레인: 돌아오며 36 ft 부터 브러시, 28~3.3 ft 오일 → 돌아오며 표)  map(오른쪽 레인 그림)
    ratio(Track Zone Ratio 4.29 / 4.8)  bars(맨 아래 막대그래프)  summary(정리 카드 옆 앤볼)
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
X0 = 0.0
xs = W.alley()
CEIL = [o for o in bpy.data.objects if o.type in ("MESH", "FONT") and o.location.z > 2.4 and abs(o.location.x) < 40]
PINS = W.pin_set(X0, "m")
P0 = {p.name: p.location.copy() for p in PINS}

# ---------------- 정비표 스튜디오 ----------------
SX, SY = 200.0, 0.0
IMG = os.path.join(W.ROOT, "assets/kba40/kegel_kba40.png")
PW, PH = 6.37, 8.25            # 시트 크기(m). 축소 이미지 637x825 px 기준 1px = 1cm
W.box((SX, SY, -0.06), (60, 60, 0.1), (150, 160, 182), 0.0, 0.8)          # 바닥(책상)
SHEET = W.plane((SX, SY, 0.002), (PW, PH), W.img_mat(IMG, 0.12, 0.8))
W.box((SX + 0.06, SY - 0.06, -0.004), (PW + 0.02, PH + 0.02, 0.008), (190, 194, 204), 0.0)   # 종이 그림자
for i, (dx, dy) in enumerate(((-3, -3), (3, -3), (-3, 4), (3, 4))):
    ld = bpy.data.lights.new("st", "AREA"); ld.size = 5; ld.energy = 160
    o = bpy.data.objects.new("st", ld); o.location = (SX + dx, SY + dy, 6.0); W.coll().objects.link(o)


def P(x, y):
    """시트 축소 이미지 픽셀 (x, y) → 바닥 좌표"""
    return Vector((SX - PW / 2 + x / 100.0, SY + PH / 2 - y / 100.0, 0.0))


F = {"title": (330, 33), "dist": (213, 70), "brushd": (387, 70), "opb": (605, 70),
     "fwd": (200, 86), "rev": (380, 86), "vol": (605, 86),
     "row1": (165, 139), "loads0": (120, 201), "end": (262, 201),
     "revtab": (235, 332), "map": (505, 400), "mapb": (505, 640),
     "ratioR": (395, 665), "ratioL": (85, 665), "barsL": (110, 760), "barsC": (330, 735), "barsR": (560, 760)}
# 주황 테두리 (숫자 강조): 4변을 매 프레임 크기에 맞춰 놓는다
M_HL = W.mat((255, 100, 0), 0.3, emit=1.6)


class Frame:
    def __init__(self):
        self.e = [W.box(HIDE, (1.0, 1.0, 0.012), None, 0.0, m=M_HL) for _ in range(4)]
        self.location = HIDE
        self.scale = (1, 1, 1)

    def set(self, cx, cy, w, h, th=0.022):
        if w <= 0.001 or h <= 0.001:
            return
        for i, o in enumerate(self.e):
            if i < 2:
                o.location = (cx, cy + (h / 2 if i == 0 else -h / 2), 0.009)
                o.scale = (w + th, th, 1)
            else:
                o.location = (cx + (w / 2 if i == 2 else -w / 2), cy, 0.009)
                o.scale = (th, h + th, 1)

    def hide(self):
        for o in self.e:
            o.location = HIDE


HL, HL2 = Frame(), Frame()

# ---------------- 앤볼 (작게, 학사모 + 노란 손가락 지시봉) ----------------
SC = 0.36
E = S.person("enbowl", HIDE, 0, "smile", scale=SC)
hz = E["hz"]
CAP = W.empty("cap", (0, 0.0, hz + 0.33), E["head"])
W.box((0, 0, 0.0), (0.5, 0.5, 0.14), (24, 24, 28), 0.01, P=CAP)                  # 모자 몸통
W.box((0, 0, 0.09), (0.7, 0.7, 0.035), (24, 24, 28), 0.006, P=CAP, rot=(0, 0, R(8)))  # 사각 판
W.box((0, 0, 0.115), (0.07, 0.07, 0.03), W.ORANGE, 0.005, P=CAP)                  # 단추
W.box((0.16, -0.16, 0.105), (0.34, 0.025, 0.012), W.ORANGE, 0.0, P=CAP, rot=(0, 0, R(-37)))  # 술 끈
W.box((0.29, -0.29, -0.02), (0.05, 0.05, 0.24), W.ORANGE, 0.01, P=CAP)            # 술
YEL = (255, 214, 40)
PTR = W.empty("ptr", (0, 0, 0), E["handR"])
W.box((0, 0, -0.55), (0.06, 0.06, 1.0), YEL, 0.01, P=PTR)                         # 막대
W.box((0, 0, -1.12), (0.2, 0.14, 0.2), YEL, 0.03, P=PTR)                           # 주먹
W.box((0, 0, -1.3), (0.06, 0.06, 0.2), YEL, 0.02, P=PTR)                           # 검지
W.box((0.08, 0, -1.08), (0.05, 0.06, 0.1), YEL, 0.015, P=PTR)                      # 엄지
FACE = {"E": "smile"}

# ---------------- 레인 소품 ----------------
FWD = [(2, 2, 2, 0, 1.9), (4, 3, 2, 1.9, 7.0), (7, 6, 2, 7.0, 12.1), (7, 7, 3, 12.1, 19.7), (11, 11, 3, 19.7, 27.3),
       (13, 13, 2, 27.3, 33.5), (2, 2, 0, 33.5, 36.0), (2, 2, 0, 36.0, 40.0)]
REV = [(2, 2, 0, 40.0, 28.0), (14, 12, 3, 28.0, 20.4), (12, 11, 3, 20.4, 12.8), (10, 8, 3, 12.8, 5.2), (6, 7, 1, 5.2, 3.3),
       (2, 2, 0, 3.3, 0.0)]
UL = 50


def oilmap(rows, name):
    from PIL import Image
    im = Image.new("RGBA", (390, 600), (0, 0, 0, 0))
    px = im.load()
    dens = [[0.0] * 600 for _ in range(40)]       # 0.1 ft 단위
    for a, b, n, s0, s1 in rows:
        lo, hi = sorted((s0, s1))
        if n == 0 or hi <= lo:
            continue
        for i in range(a, 40 - b + 1):            # i: 왼쪽부터 센 보드
            for r in range(int(lo * 10), int(hi * 10)):
                dens[i][r] += n * UL / (hi - lo)
    for i in range(1, 40):
        for r in range(600):
            v = min(1.0, dens[i][r] / 300.0)
            if v <= 0:
                continue
            a = int(70 + 170 * v)
            for xx in range((i - 1) * 10, i * 10 - 1):
                px[xx, 599 - r] = (40, 140, 255, a)
    p = os.path.join(W.TEX, name + ".png"); im.save(p); return p


OIL = {}
for k, rows in (("fwd", FWD), ("rev", REV), ("all", FWD + REV)):
    path = oilmap(rows, "ep17k_oil_" + k)
    m = bpy.data.materials.new(k); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Emission Strength"].default_value = 0.7; b.inputs["Roughness"].default_value = 0.08
    e = W.empty("oil_" + k, HIDE)
    W.plane((0, L / 2, 0), (W.LANE_W, L), m, P=e)
    OIL[k] = e
DRY = W.box(HIDE, (W.LANE_W, 20 * FT, 0.004), (255, 190, 90), 0.0, emit=1.0)
LINE = {k: W.box(HIDE, (W.LANE_W + 0.4, 0.05, 0.01), (255, 114, 0), 0, emit=3.0) for k in ("a", "b")}


def ftsign(text, name):
    path = S.tex_sign("ep17k_" + name, text, (255, 255, 255), fg=(255, 114, 0), w=560, h=240, size=140)
    e = W.empty("sg_" + name, HIDE)
    W.box((0, 0.02, 0), (1.2, 0.03, 0.52), (40, 44, 60), 0.03, P=e)
    W.plane((0, -0.001, 0), (1.12, 0.48), W.img_mat(path, 1.0), rot=(R(90), 0, 0), P=e)
    return e


SIGN = {k: ftsign(t, k) for k, t in (("ft40", "40 ft"), ("ft20", "20 ft"), ("ft335", "33.5 ft"), ("ft36", "36 ft"),
                                       ("ft28", "28 ft"))}
BALL = W.ball((255, 200, 60), slash=None)
MACH = W.empty("mach", HIDE)
W.box((0, 0, 0.22), (W.LANE_W + 0.2, 0.75, 0.38), (205, 210, 220), 0.04, P=MACH)
W.box((0, -0.38, 0.22), (W.LANE_W + 0.22, 0.03, 0.12), (255, 114, 0), 0.01, emit=1.0, P=MACH)
W.box((0, 0.1, 0.46), (0.5, 0.3, 0.1), (60, 64, 80), 0.02, P=MACH)
BRUSH = W.box(HIDE, (W.LANE_W, 0.12, 0.08), (60, 230, 120), 0.01, emit=2.0)      # 브러시 켜짐 표시
for k in (-1, 1):
    W.box((0.42 * k, 0.1, 0.52), (0.06, 0.06, 0.04), (60, 230, 120), 0, emit=4.0, P=MACH)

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


def face(kind):
    if FACE["E"] != kind:
        W.set_face(E, kind)
        FACE["E"] = kind


def bx(board):
    return X0 + W.LANE_W / 2 - (board - 0.5) * W.LANE_W / 39


def oil(name, top_ft=60.0, bot_ft=0.0):
    e = OIL[name]
    if top_ft <= bot_ft + 0.01:
        return
    e.location = (X0, bot_ft * FT, 0.004 + 0.001 * (name == "rev"))
    e.scale = (1, (top_ft - bot_ft) / 60.0, 1)
    pl = e.children[0]
    pl.data.uv_layers.active.data.foreach_set("uv", [c for v in ((0, bot_ft / 60), (1, bot_ft / 60), (1, top_ft / 60),
                                                                  (0, top_ft / 60)) for c in v])


def sign(k, loc, s=1.0, rz=0.0, flat=False):
    e = SIGN[k]
    e.location = loc
    e.scale = (s, s, s)
    e.rotation_euler = (R(-90) if flat else 0, 0, rz)


# ---- 앤볼 동작 ----
STAND = 0.56          # 짚는 숫자에서 오른쪽(화면 오른쪽)으로 떨어져 서는 거리


def spot(key, dx=0.0, dy=0.0):
    x, y = F[key]
    p = P(x, y)
    return Vector((p.x + STAND + dx, p.y - 0.1 + dy, 0.0))


def pose_e(pos, t, walk=0.0, aim=0.0, rz=0.0, hop=0.0):
    """walk: 0~1 걸음 세기, aim: 0~1 지시봉 들기(왼쪽 = 화면 왼쪽 숫자 쪽), rz: 몸 회전"""
    J = E
    J["root"].location = (pos.x, pos.y, pos.z + hop)
    J["root"].rotation_euler = (0, 0, rz)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)
    ph = t * 9.0
    J["legL"].rotation_euler.x = R(30) * walk * math.sin(ph)
    J["legR"].rotation_euler.x = -R(30) * walk * math.sin(ph)
    J["shL"].rotation_euler.x = -R(25) * walk * math.sin(ph)
    J["root"].location.z += 0.02 * walk * abs(math.sin(ph))
    # 오른팔(화면 왼쪽)을 옆으로 들어 지시봉으로 짚는다
    tap = 0.06 * math.sin(t * 10) * aim
    J["shR"].rotation_euler = (R(-10) * aim, R(72) * aim + tap, 0)
    J["head"].rotation_euler.z = R(-25) * aim


def walk_between(a, b, t, t0, t1):
    """t0~t1 동안 a → b 걷기. 반환 (위치, 걸음 세기)"""
    u = smooth((t - t0) / max(0.01, t1 - t0))
    pos = a.lerp(b, u)
    moving = 1.0 if t0 < t < t1 else 0.0
    return pos, moving


def hl(key, k, w=0.62, h=0.26, obj=None, dx=0.0):
    o = obj or HL
    x, y = F[key]
    p = P(x, y)
    kk = ease_out(k)
    o.set(p.x + dx, p.y, w * kk, h * kk)


def hlxy(px, py, k, w, h, obj=None):
    o = obj or HL
    p = P(px, py)
    kk = ease_out(k)
    o.set(p.x, p.y, w * kk, h * kk)


def follow(pos, t, zoom, el=32.0, lens=35, side=0.0, roll=0.0, look_dx=-0.3):
    """앤볼을 따라가는 카메라. zoom: 0(넓게) ~ 1(접사). 앤볼 왼쪽(숫자 쪽)을 조금 더 보게 look_dx"""
    d = 5.8 - 4.2 * zoom
    tgt = Vector((pos.x + look_dx, pos.y + 0.05, 0.12))
    e_ = R(el)
    loc = tgt + Vector((side, -d * math.cos(e_), d * math.sin(e_)))
    look2(loc, tgt, lens, roll=roll)


def tap_k(t, t_on):
    return ease_out((t - t_on) / 0.25)


# ---- 레인 ----
def ball_path(s, b0=12.0, bexit=9.0, exit_ft=40.0, bpocket=17.5):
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


def machine_forward(t, t0, t1):
    """t0~t1 에 0 → 40 ft. 오일은 33.5 ft 까지."""
    ft = smooth((t - t0) / (t1 - t0)) * 40.0
    oil("fwd", min(ft, 33.5))
    MACH.location = (X0, ft * FT + 0.38, 0)
    MACH.rotation_euler = (0, 0, 0)
    return ft


def machine_reverse(t, t0, t1):
    """t0~t1 에 40 → 0 ft. 36 ft 부터 브러시 켜짐, 28 → 3.3 ft 오일."""
    ft = 40.0 - smooth((t - t0) / (t1 - t0)) * 40.0
    oil("fwd", 33.5)
    if ft < 28.0:
        oil("rev", 28.0, max(ft, 3.3))
    MACH.location = (X0, ft * FT - 0.38, 0)
    MACH.rotation_euler = (0, 0, R(180))
    if ft <= 36.0:
        BRUSH.location = (X0, ft * FT - 0.05, 0.05)
    return ft


# ---------------- 프레임 ----------------
def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    ceiling(True)
    E["root"].location = HIDE
    face("smile")
    BALL.location = HIDE
    HL.hide(); HL2.hide()
    for o in [DRY, MACH, BRUSH] + list(OIL.values()) + list(SIGN.values()) + list(LINE.values()):
        o.location = HIDE
        o.scale = (1, 1, 1)
        o.rotation_euler = (0, 0, 0)
    pins_reset()
    cam.rotation_mode = "QUATERNION"
    cam.data.dof.use_dof = False

    if name == "hook":
        # 종이 전체 부감에서 시작 → 앤볼이 위에서 뛰어내려 맨 위 줄 옆에 착지 → 줌인
        land = spot("dist", dx=-0.1, dy=0.25)
        k = smooth((t - 0.6) / 0.7)
        hop = max(0.0, 2.5 * (1 - k) - 0.0) if t < 1.3 else 0.12 * abs(math.sin((t - 1.3) * 6)) * (t < 1.8)
        pose_e(land, t, hop=hop)
        face("happy")
        if t > 1.3:
            E["shL"].rotation_euler = (0, R(-150), 0)      # 손 흔들기
            E["shL"].rotation_euler.y = R(-150) + R(20) * math.sin(t * 9)
        c, tc = cut(t, [1.2])
        if c == 0:   # 종이 전체가 보이는 높은 부감
            look2((SX, SY - 4.5, 10.0), (SX, SY + 0.6, 0), 30)
        else:        # 앤볼에게 줌인
            u = smooth(tc / (dur - 1.2))
            follow(land, t, 0.2 + 0.6 * u, el=41, lens=35, roll=whip(tc, 12))
    elif name == "distance":
        a, b = spot("dist", dx=-0.1, dy=0.25), spot("dist")
        pos, wk = walk_between(a, b, t, 0.0, 0.5)
        aim = smooth((t - 0.5) / 0.3)
        pose_e(pos, t, wk, aim)
        hl("dist", tap_k(t, 0.7), 0.42, 0.2)
        follow(pos, t, 0.55 + 0.35 * smooth((t - 0.4) / 1.0), el=36, lens=35)
    elif name == "dry":
        # 레인 컷 ①: 오일 40 ft, 마른 20 ft 깜빡, 볼이 마른 구간에서 휜다
        oil("all", 40)
        LINE["a"].location = (X0, 40 * FT, 0.008)
        bl = 0.6 + 0.4 * math.sin(t * 7)
        DRY.location = (X0, 40 * FT + 10 * FT, 0.003)
        DRY.data.materials[0] = W.mat((255, 190, 90), 0.0, emit=round(0.4 + 1.1 * bl, 1))
        s = max(0.0, (t - 0.4) / max(1.0, dur - 1.0))
        if s <= 1:
            BALL.location = ball_path(s)
            BALL.rotation_euler = (-(BALL.location.y) / BR, 0, 0)
        after = (t - 0.4) - max(1.0, dur - 1.0)
        pins_pose(after, X0 + 0.06)
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 천장 수직 부감, 레인이 세로로
            sign("ft40", (X0 - 1.6, 40 * FT, 0.03), 1.8 * ease_out((tc - 0.2) / 0.3), flat=True)
            sign("ft20", (X0 - 1.6, 50 * FT + 0.8, 0.03), 1.8 * ease_out((tc - 0.5) / 0.3), flat=True)
            top(X0, 9.4, 12.0, 24)
        else:        # 볼 추적 낮은 접사
            bl_ = BALL.location if BALL.location.z > 0 else Vector((bx(15), L - 2.5, BR))
            look2((bl_.x - 1.0, bl_.y - 2.4, 0.45), (bl_.x, bl_.y + 1.0, 0.15), 30, roll=-10 + whip(tc, -18))
    elif name == "volume":
        # 앞으로 18.3 → 돌아오며 9.8 → 합계 28.1 (같은 줄 왼쪽에서 오른쪽으로 걷기)
        p1, p2, p3 = spot("fwd"), spot("rev"), spot("vol", dx=-0.05)
        tA, tB = dur * 0.33, dur * 0.62
        if t < tA:
            pos, wk = walk_between(spot("dist"), p1, t, 0.0, 0.35)
            on = "fwd"
            ta = 0.4
        elif t < tB:
            pos, wk = walk_between(p1, p2, t, tA, tA + 0.5)
            on = "rev"
            ta = tA + 0.55
        else:
            pos, wk = walk_between(p2, p3, t, tB, tB + 0.6)
            on = "vol"
            ta = tB + 0.65
        aim = smooth((t - ta + 0.15) / 0.25) * (1 - wk)
        pose_e(pos, t, wk, aim)
        hl(on, tap_k(t, ta), 0.62, 0.2)
        follow(pos, t, 0.45 + 0.25 * aim, el=38, lens=32, roll=-4)
    elif name == "brush":
        # 오른쪽 위 Oil Per Board 50 → 가운데 Reverse Brush Drop 36
        p1, p2 = spot("opb", dx=-0.05), spot("brushd")
        tA = dur * 0.45
        if t < tA:
            pos, wk = walk_between(spot("vol", dx=-0.05), p1, t, 0.0, 0.35)
            on, ta = "opb", 0.4
        else:
            pos, wk = walk_between(p1, p2, t, tA, tA + 0.7)
            on, ta = "brushd", tA + 0.75
        aim = smooth((t - ta + 0.15) / 0.25) * (1 - wk)
        pose_e(pos, t, wk, aim)
        hl(on, tap_k(t, ta), 0.5, 0.2)
        follow(pos, t, 0.5 + 0.3 * aim, el=46, lens=32, side=0.4, roll=5)
    elif name == "row1":
        # 앞으로 표 1번 줄을 따라 왼쪽 → 오른쪽으로 걸으며 짚기
        x0, x1 = P(45, 139).x, P(320, 139).x
        y = P(0, 139).y
        u = smooth((t - 0.4) / (dur - 1.2))
        pos = Vector((x0 + (x1 - x0) * u + STAND, y - 0.12, 0))
        if t < 0.4:   # 위에서 내려오기
            pos = spot("brushd").lerp(Vector((x0 + STAND, y - 0.12, 0)), smooth(t / 0.4))
        wk = 1.0 if t < 0.4 or 0.4 < t < dur - 0.8 else 0.0
        pose_e(pos, t, wk * 0.6, 0.85)
        hlxy(182, 139, tap_k(t, 0.3), 2.85, 0.16)
        # 줄 오른쪽 끝(CROSSED 74 · T.OIL 3700) 강조
        if t > dur * 0.6:
            hl("row1", tap_k(t, dur * 0.6), 0.9, 0.2, obj=HL2, dx=1.1)
        follow(pos, t, 0.62, el=34, lens=30, roll=-6 + whip(t, -14))
    elif name == "stop":
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 표 6~8번 줄: LOADS 0, END 33.5 / 36.0 / 40.0
            a, b = spot("row1", dx=1.4), spot("loads0")
            pos, wk = walk_between(a, b, t, 0.0, 0.5)
            aim = smooth((t - 0.5) / 0.25)
            pose_e(pos, t, wk, aim)
            hlxy(182, 201, tap_k(t, 0.6), 2.85, 0.42)
            follow(pos, t, 0.7, el=41, lens=32, roll=4)
        else:        # 레인 컷 ②: 정비기가 앞으로, 33.5 ft 에서 오일 멈춤 → 40 ft 까지 브러시만
            ft = machine_forward(tc, 0.0, dur * 0.5 - 0.2)
            LINE["a"].location = (X0, 33.5 * FT, 0.008)
            if ft > 30:
                sign("ft335", (X0 - 1.35, 33.5 * FT, 0.6), ease_out((ft - 30) / 3.0), R(-90) + R(40))
            my = MACH.location.y
            look2((X0 - 2.2, my - 2.6, 1.3), (X0, my + 0.6, 0.2), 22, roll=10 + whip(tc, 16))
    elif name == "reverse":
        c, tc = cut(t, [dur * 0.55])
        if c == 0:   # 레인: 돌아오며 36 ft 부터 브러시, 28 → 3.3 ft 오일 (부감 타임랩스)
            ft = machine_reverse(tc, 0.1, dur * 0.55 - 0.1)
            if ft < 37:
                sign("ft36", (X0 - 1.7, 36 * FT, 0.03), 1.5 * ease_out((37 - ft) / 2.0), flat=True)
            if ft < 29:
                sign("ft28", (X0 + 1.7, 28 * FT, 0.03), 1.5 * ease_out((29 - ft) / 2.0), flat=True)
            top(X0, 6.4, 9.5, 24, yaw=whip(tc, 12))
        else:        # 돌아오며 표: 2번 줄 START 28.0
            a, b = spot("revtab", dy=0.7), spot("revtab")
            pos, wk = walk_between(a, b, tc, 0.0, 0.4)
            aim = smooth((tc - 0.4) / 0.25)
            pose_e(pos, tc, wk, aim)
            hlxy(182, 346, tap_k(tc, 0.5), 2.85, 0.75)
            follow(pos, tc, 0.55, el=38, lens=30, roll=-5 + whip(tc, -14))
    elif name == "map":
        # 오른쪽 세로 레인 그림을 따라 위에서 아래로 걷기
        top_p, bot_p = spot("map", dx=0.35), spot("mapb", dx=0.35)
        pos, wk = walk_between(spot("revtab"), top_p, t, 0.0, 0.6) if t < 0.6 else walk_between(top_p, bot_p, t, 0.6, dur - 0.4)
        aim = 0.8 * (1 - wk * 0.3)
        pose_e(pos, t, wk * 0.7, aim)
        # 남색(앞뒤 모두) 부분 강조
        hlxy(505, 560, tap_k(t, dur * 0.5), 0.95, 2.5)
        u = smooth(t / dur)
        follow(pos, t, 0.25 + 0.15 * u, el=58, lens=28, side=0.3, roll=8, look_dx=-0.5)
    elif name == "ratio":
        # Track Zone Ratio: 오른쪽 4.29 짚기 → 왼쪽 4.8 로 달려가기
        p1, p2 = spot("ratioR"), spot("ratioL")
        tA = dur * 0.55
        if t < tA:
            pos, wk = walk_between(spot("mapb", dx=0.35), p1, t, 0.0, 0.5)
            on, ta = "ratioR", 0.55
        else:
            pos, wk = walk_between(p1, p2, t, tA, tA + 0.8)
            on, ta = "ratioL", tA + 0.85
        aim = smooth((t - ta + 0.15) / 0.25) * (1 - wk)
        pose_e(pos, t, min(1.0, wk * 1.4), aim)
        if wk > 0:
            face("wow")
        hl(on, tap_k(t, ta), 0.62, 0.22)
        follow(pos, t, 0.55 + 0.25 * aim, el=41, lens=30, roll=-6)
    elif name == "bars":
        # 맨 아래 막대그래프: 왼쪽 바깥 → 가운데로 계단 오르듯 → 오른쪽 바깥
        xL, xC = P(110, 790).x, P(330, 790).x
        y = P(0, 800).y
        u = smooth(t / (dur - 0.4))
        x = xL + (xC - xL) * u * 1.0
        pos = Vector((x + STAND * 0.3, y, 0))
        pose_e(pos, t, 0.7 if u < 0.99 else 0.0, 0.5)
        E["root"].location.z += 0.05 * abs(math.sin(t * 9)) * (u < 0.99)
        hlxy(330, 750, tap_k(t, dur * 0.45), 5.6, 1.35)
        hl("barsL", tap_k(t, dur * 0.7), 0.9, 0.5, obj=HL2, dx=-0.3)
        follow(pos, t, 0.35, el=34, lens=28, roll=4, look_dx=-0.6)
    else:  # summary: 정리 카드 옆, 종이 위 앤볼이 지시봉을 들고 섬
        pos = Vector((P(330, 760).x + 0.4, P(0, 760).y - 0.6, 0))
        pose_e(pos, t, 0.0, 0.0)
        face("happy")
        E["shR"].rotation_euler = (0, R(150), 0)
        k2 = smooth(t / 3.0)
        follow(pos, t, 0.7 - 0.3 * k2, el=32, lens=30, look_dx=0.0)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료: bg.png(정비표 위 학사모 앤볼이 40 을 짚는 장면, 조금 넓게)"""
    pos = spot("dist")
    pose_e(pos, 0.0, 0.0, 1.0)
    face("wow")
    hl("dist", 1.0, 0.42, 0.2)
    follow(pos, 0.0, 0.62, el=36, lens=32)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and sys.argv[3] == "thumb":
    thumb()
elif __name__ == "__main__":
    for f in parse(sys.argv[3]):
        frame(f)
        sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", f, flush=True)
