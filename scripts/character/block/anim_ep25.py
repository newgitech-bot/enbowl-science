"""EP.25 깔끔한 스트라이크의 핀 연쇄와 들어가는 각도 (Hooper 2025, Physics Today) 릴스 애니메이션. 샷 타이밍은 timeline.json(초)을 따른다.
사용법: python anim_ep25.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)
장소: 볼링장 world.alley() 기본(하얀 톤·레인 30개, 레인 x=0) · 프로샵 sets.proshop(60) (바닥에 4배 크기 헤드핀·볼 모형)
등장인물: 앤볼(enbowl) · 코치(coach, 설명 역) · 베테랑(veteran, 10번 핀을 남기는 볼러)
핀 연쇄 색: 볼이 직접 맞히는 핀 = 주황 고리, 1→2→4→7 초록, 3→6→10 빨강, 5→8 파랑, 9 노랑 (원문 그림 1의 순서를 코드로 다시 그림)
샷: hook(베테랑 투구 뒤 낮은 광각 → 핀 덱 망원: 10번 핀만 남음 → 베테랑 얼굴 망원)
    four(핀 덱 수직 부감: 1·3·5·9 에 주황 고리 → 핀 높이 낮은 망원)
    path(슬로모션: 볼 뒤를 따라가는 낮은 카메라 → 옆 망원, 볼 지나간 길이 점으로 남음)
    chain(슬로모션 수직 부감, 초록 화살표 1→2→4→7)
    chain2(슬로모션 앞쪽 낮은 광각, 빨강 3→6→10 · 파랑 5→8 · 노랑 9)
    spot(프로샵 바닥 모형: 바닥 낮은 광각 → 수직 부감, 6.5cm 옆 · 각도 선)
    wide(수직 부감: 95% 띠 2.6cm → 핀 앞 낮은 망원)
    narrow(돌리 줌: 각도 선이 6도 → 2도, 띠가 절반으로)
    ten(볼링장 핀 덱 슬로모션: 3번이 6번을 옆으로 쳐내고 6번이 10번 앞을 지나감, 앞쪽 낮은 망원 → 수직 부감)
    spin(레인 높은 뒤 망원: 회전 없는 회색 직선 vs 꺾이는 주황 길 → 핀 앞 수직 부감)
    lefty(왼손 거울: 1·2·5·8 파란 고리, 수직 부감 roll)
    tip(앤볼 투구 뒤 낮은 광각 → 핀 덱 망원 스트라이크 → 앤볼 얼굴)
    limit(핀이 제자리에서 조금씩 흔들리는 수직 부감 → 프로샵 코치 망원)
    summary(앤볼 크레인 다운)
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W   # noqa: E402
import sets as S    # noqa: E402
import detail as D  # noqa: E402

R = math.radians
FPS = 24
tl = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], round(s["start"] * FPS), round(s["end"] * FPS)) for s in tl["shots"]]

bpy.ops.wm.read_factory_settings(use_empty=True)
L = W.L
BR = 0.17
HIDE = (0, 0, -9)
LX = 0.0
Y0 = -4.0
xs = W.alley()
PINS = W.pin_set(LX, "m")
P0 = {p.name: p.location.copy() for p in PINS}
PP = [P0[p.name] for p in PINS]          # 0 = 1번 핀 ... 9 = 10번 핀
SHX = 60.0
SHOP = S.proshop(SHX)


def _cover():
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        xs_ = [v.x for v in bb]; ys_ = [v.y for v in bb]; zs_ = [v.z for v in bb]
        if min(xs_) < 0.9 and max(xs_) > -0.9 and min(ys_) < 18.8 and max(ys_) > 16.9 and max(zs_) > 0.5 and min(zs_) < 6:
            out.append(o)
    return out


DECK_COVER = _cover()          # 핀세터 후드·스위퍼 바 (핀 덱을 위에서 볼 때 숨김)
SHOP_CEIL = [o for o in bpy.data.objects if o.type in ("MESH", "LIGHT") and o.location.z > 3.3 and abs(o.location.x - SHX) < 6]


def emit_mat(rgb, s):
    return W.mat(rgb, 0.4, emit=s)


ORG = (255, 140, 30)
GRN = (60, 224, 122)
RED = (255, 70, 70)
BLU = (70, 150, 255)
YEL = (255, 214, 60)
GRY = (180, 184, 196)

# ---------------- 핀 고리 · 화살표 · 점 ----------------
RINGS = {}
for col_name, rgb in (("org", ORG), ("grn", GRN), ("red", RED), ("blu", BLU), ("yel", YEL)):
    row = []
    for i in range(10):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.014, location=HIDE)
        o = bpy.context.object
        o.data.materials.append(emit_mat(rgb, 8.0))
        row.append(o)
    RINGS[col_name] = row


def ring(col, i, k, mirror=False):
    if k <= 0.01:
        return
    o = RINGS[col][i]
    p = PP[i]
    o.location = (p.x, p.y, 0.012)
    s = 0.3 + 0.7 * k
    o.scale = (s, s, s)


class Arrow:
    def __init__(self, rgb):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.016, depth=1.0, location=HIDE)
        self.o = bpy.context.object
        self.o.data.materials.append(emit_mat(rgb, 10.0))
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.045, depth=0.09, location=HIDE)
        self.h = bpy.context.object
        self.h.data.materials.append(emit_mat(rgb, 10.0))

    def hide(self):
        self.o.location = HIDE
        self.h.location = HIDE

    def set(self, a, b, k, z=0.42):
        if k <= 0.01:
            self.hide()
            return
        a, b = Vector((a.x, a.y, z)), Vector((b.x, b.y, z))
        d = b - a
        a2 = a + d.normalized() * 0.07
        e = a2 + (d - d.normalized() * 0.14) * k
        dd = e - a2
        if dd.length < 1e-3:
            self.hide()
            return
        q = dd.to_track_quat("Z", "Y")
        self.o.location = (a2 + e) / 2
        self.o.rotation_mode = "QUATERNION"
        self.o.rotation_quaternion = q
        self.o.scale = (1, 1, dd.length)
        self.h.location = e
        self.h.rotation_mode = "QUATERNION"
        self.h.rotation_quaternion = q


CHAIN = {"grn": [(0, 1), (1, 3), (3, 6)], "red": [(2, 5), (5, 9)], "blu": [(4, 7)]}
ARROWS = {}
for col, pairs in CHAIN.items():
    rgb = {"grn": GRN, "red": RED, "blu": BLU}[col]
    for pr in pairs:
        ARROWS[pr] = Arrow(rgb)
ARROW_TEN = Arrow(RED)     # ten 장면: 3번이 6번을 옆으로

NDOT = 70
DOTS = {}
for key, rgb in (("org", ORG), ("gry", GRY), ("blu", BLU)):
    lst = []
    for i in range(NDOT):
        o = W.sphere(HIDE, 0.03, rgb, 0.4, 0.0, seg=10)
        o.data.materials[0] = emit_mat(rgb, 6.0)
        lst.append(o)
    DOTS[key] = lst

# ---------------- 등장인물 · 볼 ----------------
CH = {
    "E": S.person("enbowl", HIDE, math.pi, "smile"),
    "C": S.person("coach", HIDE, 0, "smile"),
    "V": S.person("veteran", HIDE, math.pi, "focus"),
}
FACE = {k: None for k in CH}
BALL_E = W.ball(W.CHAR)
BALL_V = W.ball((120, 70, 200))
BALLS = (BALL_E, BALL_V)

# ---------------- 프로샵 바닥 모형 (4배) ----------------
K = 4.0
MX, MY = SHX - 0.3, 2.3          # 큰 헤드핀 자리
BIGPIN = D.pin_hd(MX, MY, s=K, name="bigpin")
BIGBALL = W.ball((120, 70, 200), r=0.108 * K)
PIN_R = 0.0605 * K
BALL_R = 0.108 * K


def strip(rgb, s, w=0.02):
    o = W.box((0, 0, 0), (1, 1, 1), rgb, 0.0, emit=s)
    o.location = HIDE
    return o


AX_LINE = strip((240, 240, 250), 2.5)       # 핀 가운데 선
PATH_LINE = strip(ORG, 6.0)                 # 볼 중심이 지나가는 선
BAND = strip(GRN, 2.2)                      # 95% 넘는 띠
BAND2 = strip(RED, 2.2)
OFF_BAR = strip(YEL, 6.0)                   # 6.5cm 옆 표시


def floor_strip(o, center, length, width, ang):
    """바닥 위 얇은 띠. ang = +y 축에서 반시계로 돈 각(라디안)"""
    o.location = (center[0], center[1], 0.006)
    o.rotation_euler = (0, 0, ang)
    o.scale = (width, length, 0.004)


def model(theta_deg, band_lo, band_hi, k_band=1.0, roll_in=1.0, show_path=True, band_obj=None, k_off=0.0):
    """theta: 들어오는 각도(도). band: 볼 중심 선이 핀 가운데에서 떨어진 거리 범위(실제 cm)."""
    th = R(theta_deg)
    fwd = Vector((-math.sin(th), math.cos(th), 0))      # 볼이 나아가는 방향 (오른쪽에서 왼쪽 앞으로)
    side = Vector((math.cos(th), math.sin(th), 0))       # 진행 방향의 오른쪽
    off = 0.065 * K
    pc = Vector((MX, MY, 0))
    # 접촉할 때 볼 중심: 핀 가운데에서 옆으로 off, 뒤로 sqrt((Rb+Rp)^2 - off^2)
    back = math.sqrt((BALL_R + PIN_R) ** 2 - off ** 2)
    contact = pc + side * off - fwd * back
    floor_strip(AX_LINE, (MX, MY - 2.2), 4.4, 0.012, 0.0)
    if show_path:
        floor_strip(PATH_LINE, contact - fwd * 2.4, 4.8, 0.016, th)
    if k_band > 0.01:
        bo = band_obj or BAND
        lo, hi = band_lo * K / 100, band_hi * K / 100
        mid = (lo + hi) / 2
        cen = pc + side * mid - fwd * (back + 2.0)
        floor_strip(bo, cen, 4.6 * k_band, (hi - lo), th)
    if k_off > 0.01:
        floor_strip(OFF_BAR, pc + side * (off / 2) - fwd * 0.9, 0.03, off * k_off, th)
        OFF_BAR.scale = (off * k_off, 0.03, 0.006)
    # 볼: roll_in 0 → 2.5 m 뒤, 1 → 접촉
    pos = contact - fwd * (2.5 * (1 - roll_in))
    BIGBALL.location = (pos.x, pos.y, BALL_R)
    BIGBALL.rotation_euler = (-(2.5 * roll_in) / BALL_R, 0, th)
    return contact


def model_hide():
    for o in (AX_LINE, PATH_LINE, BAND, BAND2, OFF_BAR, BIGBALL):
        o.location = HIDE
    BIGPIN.rotation_euler = (0, 0, 0)


W.lights_world()
for o in bpy.data.objects:          # 볼링장 노출 낮추기 (하얀 톤은 그대로)
    if o.type == "LIGHT" and o.data.type == "SUN":
        o.data.energy = 1.5
    elif o.type == "LIGHT" and o.name.startswith("a") and o.data.type == "AREA":
        o.data.energy *= 0.8
bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.36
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


def deck_cover(on):
    for o in DECK_COVER:
        o.hide_render = not on


def top_down(loc, lens, roll=0.0):
    """바로 아래를 내려다본다. 화면 위쪽 = +y(핀 쪽). 핀 덱 위 핀세터는 숨긴다."""
    deck_cover(False)
    cam.location = loc
    cam.data.lens = lens
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = Quaternion((0, 0, 1), R(roll))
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


def reset(J, loc, rz=math.pi):
    J["root"].location = loc
    J["root"].rotation_euler = (0, 0, rz)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)


def hold_pose(J):
    J["shR"].rotation_euler = (R(-35), 0, R(8))
    J["shL"].rotation_euler = (R(-35), 0, R(-8))


def ball_at_chest(J, b, fwd=0.42, up=0.62):
    bpy.context.view_layer.update()
    b.location = J["root"].matrix_world @ Vector((0, -fwd, up))


def hand_pos(J, side="R"):
    bpy.context.view_layer.update()
    sh = J["sh" + side].matrix_world.translation
    h = J["hand" + side].matrix_world.translation
    return h + (h - sh).normalized() * (BR * 0.9)


def eye(J):
    bpy.context.view_layer.update()
    return J["head"].matrix_world @ Vector((0, -0.32, J["hz"] + 0.02))


def stance(J, x, y=-3.2, rz=math.pi):
    reset(J, (x, y, 0), rz)
    hold_pose(J)


YF, REL_U, TA, TRAVEL = -0.6, 0.86, 1.9, 1.75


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


# ---------------- 핀 덱 시뮬레이션 (코드로 만든 그림) ----------------
def nv(x, y):
    return Vector((x, y, 0)).normalized()


Y1 = PP[0].y
SIM = {
    # 볼: 접촉점, 들어오는 각도(도), 접촉 뒤 지나가는 점들 / 핀: (번호-1, 맞는 시각, 방향, 미끄러지는 거리)
    "strike": {
        "contact": (0.11, Y1 - 0.18), "angle": 6.0,
        "after": [(0.11, Y1 - 0.18), (0.06, Y1 + 0.45), (0.03, Y1 + 1.0), (0.03, Y1 + 1.9)],
        "pins": [(0, 0.0, nv(-0.5, 0.866), 0.34), (2, 0.08, nv(0.5, 0.866), 0.34), (4, 0.6, nv(-0.5, 0.866), 0.34),
                 (8, 0.88, nv(0.3, 1), 0.5), (1, 0.38, nv(-0.5, 0.866), 0.34), (3, 0.76, nv(-0.5, 0.866), 0.34),
                 (6, 1.14, nv(-0.2, 1), 0.4), (5, 0.46, nv(0.5, 0.866), 0.34), (9, 0.84, nv(0.2, 1), 0.4),
                 (7, 0.98, nv(-0.1, 1), 0.4)],
    },
    "ten": {
        "contact": (0.15, Y1 - 0.18), "angle": 2.0,
        "after": [(0.15, Y1 - 0.18), (0.02, Y1 + 0.45), (-0.03, Y1 + 1.0), (-0.03, Y1 + 1.9)],
        "pins": [(0, 0.0, nv(-0.5, 0.866), 0.34), (2, 0.06, nv(1.0, 0.25), 0.3), (5, 0.42, nv(1.0, 0.1), 0.95),
                 (1, 0.38, nv(-0.5, 0.866), 0.34), (3, 0.76, nv(-0.5, 0.866), 0.34), (6, 1.14, nv(-0.2, 1), 0.4),
                 (4, 0.62, nv(-0.4, 0.9), 0.34), (7, 1.0, nv(-0.1, 1), 0.4), (8, 0.92, nv(0.35, 1), 0.45)],
        "wobble": 9,
    },
}
MIRROR = [0, 2, 1, 5, 4, 3, 9, 8, 7, 6]     # 왼손: 핀 번호 거울
SIM["lefty"] = {
    "contact": (-0.11, Y1 - 0.18), "angle": -6.0,
    "after": [(-x, y) for x, y in SIM["strike"]["after"]],
    "pins": [(MIRROR[i], th, Vector((-d.x, d.y, 0)), ds) for i, th, d, ds in SIM["strike"]["pins"]],
}
V_AFTER = 1.0     # 접촉 뒤 볼 속도 (시뮬레이션 단위 m/s)


def polyline(pts, s):
    """pts 위를 거리 s 만큼 간 점"""
    for a, b in zip(pts, pts[1:]):
        a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
        seg = (b - a).length
        if s <= seg:
            return a + (b - a) * (s / seg)
        s -= seg
    return Vector((pts[-1][0], pts[-1][1], 0))


def topple(p, base, ta, d, dist):
    if ta <= 0:
        return
    k = smooth(ta / 0.42)
    slide = dist * k + 0.18 * min(1.0, max(0.0, ta - 0.42) / 0.8) * (dist / 0.34)
    p.rotation_mode = "QUATERNION"
    p.rotation_quaternion = Quaternion(Vector((0, 0, 1)).cross(d).normalized(), math.pi / 2 * k)
    p.location = base + d * slide + Vector((0, 0, 0.05 * math.sin(math.pi * k)))


def ball_deck_pos(mode, ts):
    """시뮬레이션 시각 ts(접촉 = 0)의 볼 위치. 음수면 접촉 전 직선."""
    m = SIM[mode]
    cx, cy = m["contact"]
    th = R(m["angle"])
    if ts < 0:
        back = Vector((math.sin(th), -math.cos(th), 0))
        return Vector((cx, cy, 0)) + back * (-ts * V_AFTER * 1.6)
    return polyline(m["after"], ts * V_AFTER)


def deck(mode, ts, ball=None, trail=None, trail_from=-1.2):
    """핀과 볼을 시뮬레이션 시각 ts 로 둔다."""
    m = SIM[mode]
    for i, th, d, dist in m["pins"]:
        topple(PINS[i], PP[i], ts - th, d, dist)
    if m.get("wobble") is not None and ts > 0.7:
        p = PINS[m["wobble"]]
        a = R(7) * math.sin((ts - 0.7) * 14) * math.exp(-(ts - 0.7) * 2.2)
        p.rotation_mode = "QUATERNION"
        p.rotation_quaternion = Quaternion((0, 1, 0), a)
    if ball is not None:
        pos = ball_deck_pos(mode, ts)
        if pos.y < L + 0.7:
            ball.location = (pos.x, pos.y, BR)
            ball.rotation_euler = (-(ts * 1.6) / BR * 3, 0, 0)
    if trail:
        dots = DOTS[trail]
        n = 0
        for j in range(NDOT):
            tj = trail_from + j * 0.035
            if tj > ts:
                break
            pos = ball_deck_pos(mode, tj)
            dots[j].location = (pos.x, pos.y, 0.02)
            n += 1


def pins_reset():
    for p in PINS:
        p.rotation_mode = "QUATERNION"
        p.location = P0[p.name].copy()
        p.rotation_quaternion = Quaternion()


def lane_path(s, x0, mode, hook=True):
    """레인 위 투구 길: 손을 떠난 곳 → 접촉점. 끝 방향이 그 모드의 각도와 맞게 2차 베지어."""
    m = SIM[mode]
    cx, cy = m["contact"]
    th = R(m["angle"])
    b = Vector((cx, cy, BR))
    a = Vector((x0, 0.2, BR))
    back = Vector((math.sin(th), -math.cos(th), 0))
    ctrl = b + back * (cy * 0.42)
    return (1 - s) ** 2 * a + 2 * (1 - s) * s * ctrl + s * s * b


def throw(J, b, t, x, mode, slow_after=2.2, trail=None):
    """approach → 손에서 떠남 → 레인 → 핀 덱 시뮬레이션. 반환: 접촉 뒤 시뮬레이션 시각(접촉 전이면 음수)"""
    u = t / TA
    approach(J, x, min(u, 1.0))
    t_rel = TA * REL_U
    if t < t_rel:
        b.location = hand_pos(J)
        return -9.0
    s = (t - t_rel) / TRAVEL
    if s <= 1:
        b.location = lane_path(s, x + 0.25, mode)
        b.rotation_euler = (-(s * L) / BR, 0, 0)
        return (s - 1) * 1.0
    ts = (t - t_rel - TRAVEL) * slow_after
    deck(mode, ts, ball=b, trail=trail)
    return ts


def lane_trail(key, x0, mode, upto, straight=False):
    dots = DOTS[key]
    for j in range(NDOT):
        s = j / (NDOT - 1)
        if s > upto:
            break
        if straight:
            cx, cy = SIM[mode]["contact"]
            p = Vector((x0 + (cx + 0.55 - x0) * s, 0.2 + (cy - 0.2) * s, 0))
        else:
            p = lane_path(s, x0, mode)
        dots[j].location = (p.x, p.y, 0.02)


def shop_ceiling(on):
    for o in SHOP_CEIL:
        o.hide_render = not on


DECK = Vector((LX, Y1 + 0.4, 0))


def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    for k, J in CH.items():
        J["root"].location = HIDE
        face(k, "smile")
    for b in BALLS:
        b.location = HIDE
        b.rotation_euler = (0, 0, 0)
    for row in RINGS.values():
        for o in row:
            o.location = HIDE
    for a in list(ARROWS.values()) + [ARROW_TEN]:
        a.hide()
    for lst in DOTS.values():
        for o in lst:
            o.location = HIDE
            o.scale = (1, 1, 1)
    model_hide()
    shop_ceiling(True)
    deck_cover(True)
    pins_reset()
    cam.rotation_mode = "QUATERNION"
    cam.data.dof.use_dof = False
    E, C, V = CH["E"], CH["C"], CH["V"]

    if name == "hook":
        c, tc = cut(t, [dur * 0.5, dur * 0.78])
        ts = throw(V, BALL_V, t + 0.2, LX + 0.15, "ten", slow_after=1.6)
        face("V", "nervous" if c == 2 else "focus")
        if c == 0:   # 뒤 낮은 광각: 볼을 따라 고개를 듦
            u = smooth(tc / (dur * 0.5))
            look2((LX + 0.8, Y0 - 1.6 + 0.6 * u, 0.4), (LX + 0.1, 6.0 + 8.0 * u, 0.6 - 0.3 * u), 20, roll=-7 + 4 * u)
        elif c == 1:  # 핀 덱 망원: 10번 핀만 남음
            look2((LX + 0.9, Y1 - 4.2, 0.5), (LX + 0.1, Y1 + 0.45, 0.2), 70, roll=3 + whip(tc, -12), focus=4.4, fstop=3.2)
        else:        # 베테랑 얼굴 망원 (레인 쪽에서)
            V["head"].rotation_euler.z = R(8) * math.sin(tc * 3)
            e = eye(V)
            look2((e.x - 0.7, e.y + 3.6, e.z + 0.2), (e.x, e.y, e.z - 0.1), 80, roll=-4 + whip(tc, 14), focus=3.7, fstop=2.2)
    elif name == "four":
        k = [smooth((t - 0.3 - 0.35 * j) / 0.3) for j in range(4)]
        for j, i in enumerate((0, 2, 4, 8)):
            ring("org", i, k[j])
        deck("strike", -1.2, trail="org")
        for j in range(NDOT):     # 지나갈 길을 옅게 미리 보여 줌
            pos = ball_deck_pos("strike", -0.9 + j * 0.03)
            if j % 2 == 0 and smooth((t - 1.4) / 0.6) > j / NDOT:
                DOTS["org"][j].location = (pos.x, pos.y, 0.02)
        c, tc = cut(t, [dur * 0.55])
        if c == 0:   # 수직 부감
            top_down((LX + 0.05, Y1 + 0.42, 2.9 - 0.25 * smooth(tc / (dur * 0.55))), 30, whip(tc, -18))
        else:        # 핀 높이 낮은 망원 (볼 쪽에서)
            look2((LX + 0.35, Y1 - 2.4, 0.22), (LX + 0.05, Y1 + 0.5, 0.15), 62, roll=4 + whip(tc, 14), focus=2.5, fstop=2.0)
    elif name == "path":
        ts = -1.0 + t * 0.55
        deck("strike", ts, ball=BALL_E, trail="org", trail_from=-1.0)
        hit = {0: 0.0, 2: 0.08, 4: 0.6, 8: 0.88}
        for i, th in hit.items():
            ring("org", i, smooth((ts - th) / 0.15))
        c, tc = cut(t, [dur * 0.55])
        bp = BALL_E.location
        if c == 0:   # 볼 뒤를 따라가는 낮은 카메라
            yy = min(bp.y, Y1 + 0.2) if bp.z > -1 else Y1
            look2((LX + 0.45, yy - 1.5, 0.35), (LX + 0.05, yy + 1.2, 0.18), 24, roll=-8 + 3 * smooth(tc / 2))
        else:        # 옆 망원
            deck_cover(False)
            look2((LX + 0.75, Y1 - 0.5, 1.1), (LX + 0.0, Y1 + 0.5, 0.12), 30, roll=whip(tc, 12))
    elif name == "chain":
        ts = -0.4 + t * 0.45
        deck("strike", ts, ball=BALL_E, trail="org", trail_from=-1.0)
        for pr, th in (((0, 1), 0.0), ((1, 3), 0.38), ((3, 6), 0.76)):
            ARROWS[pr].set(PP[pr[0]], PP[pr[1]], smooth((ts - th) / 0.3))
        for i, th in ((0, 0.0), (1, 0.38), (3, 0.76), (6, 1.14)):
            ring("grn", i, smooth((ts - th) / 0.2))
        c, tc = cut(t, [dur * 0.5])
        if c == 0:
            top_down((LX - 0.05, Y1 + 0.42, 2.7), 30, 0 + whip(tc, 16))
        else:        # 왼쪽 뒤에서 내려다보는 기울인 광각
            look2((LX - 1.4, Y1 - 1.0, 1.4), (LX - 0.15, Y1 + 0.45, 0.1), 26, roll=10 + whip(tc, -14))
    elif name == "chain2":
        ts = -0.3 + t * 0.42
        deck("strike", ts, ball=BALL_E, trail="org", trail_from=-1.0)
        for pr, th in (((2, 5), 0.08), ((5, 9), 0.46), ((4, 7), 0.6)):
            ARROWS[pr].set(PP[pr[0]], PP[pr[1]], smooth((ts - th) / 0.3))
        for i, th in ((2, 0.08), (5, 0.46), (9, 0.84)):
            ring("red", i, smooth((ts - th) / 0.2))
        for i, th in ((4, 0.6), (7, 0.98)):
            ring("blu", i, smooth((ts - th) / 0.2))
        ring("yel", 8, smooth((ts - 0.88) / 0.2))
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 오른쪽 앞 높은 곳에서 비스듬히 내려다보는 광각 (핀세터 숨김)
            deck_cover(False)
            look2((LX + 0.95, Y1 - 0.75, 1.5), (LX - 0.05, Y1 + 0.5, 0.05), 26, roll=-6 + whip(tc, 16))
        else:        # 수직 부감, 돌려서
            top_down((LX + 0.05, Y1 + 0.45, 2.6), 32, -90 + whip(tc, 20))
    elif name in ("spot", "wide", "narrow"):
        shop_ceiling(name == "spot" and t < dur * 0.45)
        reset(C, (MX - 1.6, MY + 0.9, 0), R(-120)); face("C", "smile")
        C["shR"].rotation_euler = (R(-80), 0, R(-15))
        if name == "spot":
            roll_in = ease_out(t / (dur * 0.5))
            contact = model(6.0, 0, 0, k_band=0.0, roll_in=roll_in, k_off=smooth((t - dur * 0.55) / 0.5))
            if roll_in > 0.99:
                BIGPIN.rotation_euler = (R(4) * math.sin(min(1, (t - dur * 0.5) / 0.5) * math.pi), 0, 0)
            c, tc = cut(t, [dur * 0.45])
            if c == 0:   # 바닥 낮은 광각: 큰 볼이 굴러 들어옴
                look2((MX + 1.4, MY - 3.2, 0.3), (MX - 0.1, MY, 0.45), 20, roll=-8 + 4 * smooth(tc / 2))
            else:        # 수직 부감
                shop_ceiling(False)
                top_down((MX + 0.2, MY - 0.6, 3.0 - 0.2 * smooth(tc / 2)), 26, whip(tc, -16))
        elif name == "wide":
            shop_ceiling(False)
            kb = smooth((t - 0.2) / 0.8)
            model(6.0, 5.0, 7.6, k_band=kb, roll_in=1.0)
            c, tc = cut(t, [dur * 0.55])
            if c == 0:
                top_down((MX + 0.25, MY - 0.7, 3.0), 26, whip(tc, 14))
            else:        # 핀 앞쪽 낮은 망원: 띠를 따라 볼 쪽으로
                shop_ceiling(True)
                look2((MX + 1.5, MY - 3.2, 1.7), (MX + 0.05, MY - 0.4, 0.15), 28, roll=6 + whip(tc, -12))
        else:  # narrow
            shop_ceiling(False)
            k = smooth((t - 0.3) / (dur * 0.45))
            th = 6.0 - 4.0 * k
            lo = 5.0 + (5.7 - 5.0) * k
            hi = 7.6 + (7.0 - 7.6) * k
            model(th, lo, hi, k_band=1.0, roll_in=1.0, band_obj=BAND if k < 0.5 else BAND2)
            u = smooth(t / dur)
            lens = 22 + 30 * u                       # 돌리 줌: 멀어지며 망원
            h = 3.0 * lens / 22
            top_down((MX + 0.2, MY - 0.8, h), lens, 8 * u)
    elif name == "ten":
        ts = -0.9 + t * 0.5
        deck("ten", ts, ball=BALL_V, trail="org", trail_from=-0.9)
        ARROW_TEN.set(PP[2], PP[5] + Vector((0.6, 0.05, 0)), smooth((ts - 0.1) / 0.3))
        ring("red", 9, smooth((ts - 1.0) / 0.3))
        c, tc = cut(t, [dur * 0.55])
        if c == 0:   # 왼쪽 앞에서 비스듬히 내려다보는 망원 (핀세터 숨김)
            deck_cover(False)
            look2((LX - 0.9, Y1 - 1.3, 1.3), (LX + 0.2, Y1 + 0.45, 0.08), 34, roll=5 + whip(tc, -14))
        else:        # 수직 부감
            top_down((LX + 0.15, Y1 + 0.42, 2.6 - 0.2 * smooth(tc / 2)), 30, whip(tc, 18))
    elif name == "spin":
        c, tc = cut(t, [dur * 0.55])
        k = smooth((t - 0.2) / (dur * 0.5))
        lane_trail("gry", 0.6, "ten", k, straight=True)
        lane_trail("org", 0.35, "strike", k)
        for key in ("gry", "org"):
            for o in DOTS[key]:
                o.scale = (2.6, 2.6, 1.0)
        if c == 0:   # 레인 뒤 높은 곳에서 길게 내려다보는 망원
            look2((LX + 0.35, -2.5, 2.4), (LX + 0.35, 11.0, 0.0), 30, roll=whip(tc, -10))
        else:        # 핀 앞 수직 부감: 꺾여 들어오는 각도 차이
            top_down((LX + 0.25, Y1 - 2.2, 4.8), 26, whip(tc, 16))
    elif name == "lefty":
        ts = -1.0 + t * 0.55
        deck("lefty", ts, ball=BALL_E, trail="blu", trail_from=-1.0)
        for i, th in ((0, 0.0), (1, 0.08), (4, 0.6), (7, 0.88)):
            ring("blu", i, smooth((ts - th) / 0.15))
        c, tc = cut(t, [dur * 0.5])
        if c == 0:
            top_down((LX - 0.05, Y1 + 0.4, 2.8), 30, 6 + whip(tc, -16))
        else:        # 왼쪽 뒤 낮은 광각
            look2((LX - 0.55, Y1 - 1.6, 0.35), (LX - 0.05, Y1 + 0.8, 0.18), 24, roll=8 + whip(tc, -12))
    elif name == "tip":
        c, tc = cut(t, [dur * 0.5, dur * 0.78])
        ts = throw(E, BALL_E, t + 0.4, LX + 0.15, "strike", slow_after=1.6)
        face("E", "happy" if c == 2 else "focus")
        if c == 0:   # 뒤 낮은 광각, 볼을 따라 높이를 올림
            u = smooth(tc / (dur * 0.5))
            look2((LX - 0.7, Y0 - 1.5 + 0.8 * u, 0.3 + 0.9 * u), (LX + 0.1, 5.0 + 9.0 * u, 0.4), 22, roll=6 - 4 * u)
        elif c == 1:  # 핀 덱 망원
            look2((LX - 0.8, Y1 - 4.0, 0.55), (LX + 0.05, Y1 + 0.45, 0.2), 70, roll=-3 + whip(tc, 12), focus=4.2, fstop=3.2)
        else:        # 앤볼 얼굴 망원
            e = eye(E)
            E["shL"].rotation_euler = (0, R(-150), 0)
            look2((e.x + 0.6, e.y + 3.4, e.z + 0.15), (e.x, e.y, e.z - 0.15), 75, roll=3 + whip(tc, -12), focus=3.5, fstop=2.2)
    elif name == "limit":
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 핀이 제자리에서 조금씩 다르게 놓임
            rnd = random.Random(int(t * 3))
            for i, p in enumerate(PINS):
                ph = t * 2.2 + i
                p.location = PP[i] + Vector((0.025 * math.sin(ph * 1.7), 0.025 * math.cos(ph * 1.3), 0))
            top_down((LX + 0.02, Y1 + 0.42, 2.3), 34, -4 + whip(tc, 14))
        else:        # 프로샵 코치 망원: 어깨 으쓱
            reset(C, (SHX + 0.6, 1.6, 0), R(-15)); face("C", "nervous")
            sh = R(-25) * math.sin(min(tc, 1.2) / 1.2 * math.pi)
            C["shL"].rotation_euler = (sh, R(-30), 0)
            C["shR"].rotation_euler = (sh, R(30), 0)
            C["head"].rotation_euler.y = R(10) * math.sin(min(tc, 1.2) / 1.2 * math.pi)
            look2((SHX + 0.1, -2.4, 1.4), (SHX + 0.6, 1.6, 1.15), 70, roll=-3, focus=4.1, fstop=2.4)
    else:  # summary
        stance(E, LX, Y0 + 0.4); face("E", "happy"); ball_at_chest(E, BALL_E)
        k2 = smooth(t / 3.5)
        look2((LX + 0.9 - 0.3 * k2, -1.2 - 0.4 * k2, 2.6 - 1.4 * k2), (LX, Y0 + 0.4, 0.9), 24)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료: bg.png(10번 핀 하나만 남은 핀 덱, 빨간 고리) + face.png(놀란 앤볼, 배경 투명)"""
    for k, J in CH.items():
        J["root"].location = HIDE
    for b in BALLS:
        b.location = HIDE
    deck("ten", 3.0)
    ring("red", 9, 1.0)
    deck_cover(False)
    look2((LX - 0.7, Y1 - 1.9, 1.5), (LX + 0.25, Y1 + 0.05, -0.3), 30, roll=3)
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
