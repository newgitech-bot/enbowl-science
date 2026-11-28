"""EP.09 우레탄 볼 경도 규정 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep09.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100)
환경변수: RW, RH (해상도), SPP (샘플 수)
v2 (2026-11-29 준서님 요청: 뻔한 구도 탈피) 장면마다 2~3컷, 극단 렌즈·기울기·심도.
샷: hook(볼 표면 접사 → 바닥 앵글로 확 빠짐) · why(천장 수직 레인 도면 + 궤적 선 → 핀 앞 망원)
    soak(수면 높이 올려다보기 → 시계·조명 타임랩스) · recover(세 각도 휙 컷) · rule(컨베이어·78D 게이트·승인 도장)
    field(천장 다이브 → 빨간 볼 돌리 줌) · meaning(파울라인 정면 → 핀 뒤 바닥) · summary(캐릭터 궤도)
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402

random.seed(9)
R = math.radians
FPS = 24
tl = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], round(s["start"] * FPS), round(s["end"] * FPS)) for s in tl["shots"]]

bpy.ops.wm.read_factory_settings(use_empty=True)
xs = W.alley(5)
L = W.L
PINS = W.pin_set(0)
PINS_C = W.pin_set(-W.PITCH, "c")
for x in xs:
    if x not in (0, -W.PITCH):
        W.pin_set(x, f"o{x}")
P0 = {p.name: p.location.copy() for p in PINS + PINS_C}
BR = 0.17
GRAY = (120, 126, 142)

# ---------------- 경도 검사대 (x=0, y=-9.6) ----------------
TY = -9.6
W.box((0, TY, 0.75), (1.5, 0.75, 0.06), (245, 245, 248), 0.01)
for kx in (-1, 1):
    for ky in (-1, 1):
        W.box((0.68 * kx, TY + 0.3 * ky, 0.37), (0.05, 0.05, 0.74), (110, 110, 120), 0)
W.box((0, TY, 0.82), (0.5, 0.5, 0.08), (54, 58, 70), 0.01)                  # 받침
W.box((0, TY, 0.875), (0.2, 0.2, 0.03), (180, 184, 196), 0.005)            # 볼 컵
W.box((0, TY - 0.2, 1.24), (0.09, 0.09, 0.78), (190, 194, 206), 0.01)      # 기둥
W.box((0, TY - 0.1, 1.62), (0.09, 0.26, 0.08), (190, 194, 206), 0.01)      # 팔
W.box((0.17, TY + 0.252, 0.83), (0.14, 0.01, 0.05), (90, 255, 150), 0.003, emit=3.0)   # 화면
HEAD = W.empty("head_t", (0, TY, 1.42))
W.box((0, 0, 0.09), (0.15, 0.15, 0.2), (255, 114, 0), 0.015, P=HEAD)
W.box((0, 0, -0.04), (0.025, 0.025, 0.08), (40, 40, 44), 0.004, P=HEAD)
LED = W.box((0, 0.077, 0.13), (0.05, 0.01, 0.05), (255, 60, 60), 0.004, emit=4.0, P=HEAD)
BALL_Z = 0.89 + BR

# ---------------- 용제 통 (x=-2, y=-9.6) ----------------
BX = -W.PITCH
W.box((BX, TY, 0.75), (1.2, 0.75, 0.06), (245, 245, 248), 0.01)
for kx in (-1, 1):
    for ky in (-1, 1):
        W.box((BX + 0.55 * kx, TY + 0.3 * ky, 0.37), (0.05, 0.05, 0.74), (110, 110, 120), 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.3, depth=0.46, location=(BX, TY, 0.78 + 0.23))
bpy.context.object.data.materials.append(W.mat((235, 238, 244), 0.35, 0.3))
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.27, depth=0.01, location=(BX, TY, 1.245))
bpy.context.object.data.materials.append(W.mat((40, 200, 255), 0.05, 0.8, emit=1.2))
bpy.ops.object.shade_smooth()
BUBBLES = [W.sphere((BX, TY, -5), 0.025 + 0.01 * (i % 3), (190, 230, 255), 0.05, 0.5, seg=12) for i in range(7)]
# 통 옆 시계 (15시간)
W.box((BX + 0.48, TY, 1.0), (0.26, 0.08, 0.26), (250, 250, 250), 0.02)
HAND_C = W.empty("clock_h", (BX + 0.48, TY + 0.045, 1.0))
W.box((0, 0, 0.05), (0.015, 0.01, 0.1), (30, 30, 34), 0, P=HAND_C)

# ---------------- 볼 100개 격자 (어프로치, 레인 0 ~ -2 사이) ----------------
GRID = []
PLAT = W.box((-1.0, -3.2, 0.06), (4.1, 4.1, 0.12), (245, 245, 248), 0.03)
cols = [(60, 70, 90), (70, 90, 120), (50, 60, 80), (90, 100, 130)]
for i in range(10):
    for j in range(10):
        red = (i, j) == (6, 3)
        c = (255, 50, 50) if red else random.choice(cols)
        o = W.sphere((-1.0 - 1.71 + i * 0.38, -4.9 + j * 0.38, 0.25), 0.13, c, 0.25, 0.6, seg=20)
        if red:
            RED = o
        GRID.append(o)
GLOW = W.box((-2.71 + 6 * 0.38, -4.9 + 3 * 0.38, 0.125), (0.34, 0.34, 0.01), (255, 80, 60), 0.0, emit=6.0)
GRID_OBJS = GRID + [GLOW, PLAT]


def grid_show(on):
    for o in GRID_OBJS:
        o.hide_render = not on


# ---------------- 캐릭터 ----------------
A = W.character((0.75, -9.2, 0), math.pi + 0.64, "smile")
O = W.character((-0.5, -10.2, 0), math.pi - 0.3, "smile", shirt=GRAY, hair="cap")
FACE = {"A": "smile"}
BALL = W.ball()                                   # 앤볼 볼(검사·투구)
SOFT = W.ball(rgb=(0, 170, 190), slash=None)      # 무른 볼
HARD = W.ball(rgb=(60, 64, 80), slash=None)       # 단단한 볼
SOAKB = W.ball(rgb=(150, 90, 220), slash=None)    # 용제에 담글 볼
W.lights_world()
cam = W.camera()
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))
Y0, YF, REL_U = -4.0, -0.6, 0.86
HIDE = (0, 0, -6)

# ---------------- v2 추가 소품 ----------------
# 궤적 선 (why: 위에서 본 레인 도면)
NTR = 70
TR_SOFT, TR_HARD = [], []
for i in range(NTR):
    TR_SOFT.append(W.box(HIDE, (0.06, 0.27, 0.006), (0, 220, 235), 0, emit=4.0))
    TR_HARD.append(W.box(HIDE, (0.06, 0.27, 0.006), (200, 205, 235), 0, emit=3.0))
# 용제 튀는 방울
DROPS = [W.sphere(HIDE, 0.03, (120, 220, 255), 0.05, 0.6, seg=12) for _ in range(10)]
# 컨베이어 + 78D 검사 게이트 + 승인 도장 (x 2.6~7.6, y -9.8)
CY, CZ = -9.8, 0.72
W.box((5.1, CY, CZ - 0.05), (5.2, 0.55, 0.1), (46, 48, 58), 0.01)
for x in (2.8, 4.1, 5.4, 6.7, 7.5):
    W.box((x, CY, (CZ - 0.1) / 2), (0.08, 0.4, CZ - 0.1), (110, 110, 120), 0)
for k in (-1, 1):
    W.box((5.1, CY + 0.3 * k, CZ + 0.04), (5.2, 0.04, 0.08), (200, 204, 214), 0.005)
BELT = [W.box((2.6 + i * 0.25, CY, CZ + 0.005), (0.12, 0.5, 0.01), (70, 72, 84), 0) for i in range(21)]
GX = 5.0
for k in (-1, 1):
    W.box((GX, CY + 0.42 * k, CZ + 0.45), (0.12, 0.1, 0.9), (255, 114, 0), 0.02)
W.box((GX, CY, CZ + 0.95), (0.16, 0.95, 0.14), (255, 114, 0), 0.02)
bpy.ops.object.text_add(location=(GX + 0.085, CY, CZ + 0.95), rotation=(R(90), 0, R(90)))
_t = bpy.context.object
_t.data.body = "78D"
_t.data.font = bpy.data.fonts.load(os.path.join(W.ROOT, "fonts/Pretendard-Black.otf"))
_t.data.size = 0.13
_t.data.align_x = "CENTER"
_t.data.align_y = "CENTER"
_t.data.materials.append(W.mat((255, 255, 255), 0.3, emit=3.0))
SCAN = W.box((GX, CY, CZ + 0.86), (0.05, 0.8, 0.02), (90, 255, 150), 0, emit=6.0)
STAMP = W.empty("stamp", (GX + 0.75, CY, CZ + 0.85))
W.box((0, 0, 0.25), (0.06, 0.06, 0.5), (190, 194, 206), 0.005, P=STAMP)
W.box((0, 0, 0), (0.2, 0.2, 0.09), (30, 160, 90), 0.02, P=STAMP)
CBALLS = [W.ball(rgb=c, slash=None) for c in [(255, 90, 90), (60, 130, 255), (255, 200, 60), (90, 200, 120), (180, 110, 240), (255, 140, 40)]]
BADGES = [W.box(HIDE, (0.1, 0.1, 0.012), (30, 200, 110), 0.004, emit=1.5) for _ in CBALLS]
SUN = bpy.data.objects.get("sun")
AREAS = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA"]
AREA_E = [o.data.energy for o in AREAS]
WBG = bpy.context.scene.world.node_tree.nodes["Background"]


def look2(loc, target, lens, roll=0.0, focus=None, fstop=None):
    """roll(도) 기울임 + 피사계 심도"""
    W.look(cam, loc, target, lens)
    if roll:
        d = (Vector(target) - Vector(loc)).normalized()
        cam.rotation_quaternion = Quaternion(d, R(roll)) @ cam.rotation_quaternion
    cam.data.dof.use_dof = focus is not None
    if focus is not None:
        cam.data.dof.focus_distance = focus
        cam.data.dof.aperture_fstop = fstop or 2.8


def lerpv(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def whip(t, amt=25.0, d=0.18):
    """컷 시작에 카메라가 휙 돌아 들어오는 각도(도)"""
    return amt * (1 - smooth(t / d))


def cut(t, bounds):
    """bounds=[b1,b2,...] 초. (컷 번호, 컷 안 시간)"""
    t0 = 0.0
    for i, b in enumerate(bounds):
        if t < b:
            return i, t - t0
        t0 = b
    return len(bounds), t - t0


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def keys(u, pts):
    if u <= pts[0][0]:
        return pts[0][1]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u <= u1:
            return v0 + (v1 - v0) * smooth((u - u0) / (u1 - u0))
    return pts[-1][1]


def face(J, key, kind):
    if FACE[key] != kind:
        W.set_face(J, kind)
        FACE[key] = kind


def reset(J, loc, rz):
    J["root"].location = loc
    J["root"].rotation_euler = (0, 0, rz)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)
    J["root"].scale = (1, 1, 1)


def hold(J):
    J["shR"].rotation_euler = (R(-35), 0, R(8))
    J["shL"].rotation_euler = (R(-35), 0, R(-8))


def ball_at_chest(J, ball):
    bpy.context.view_layer.update()
    ball.location = J["root"].matrix_world @ Vector((0, -0.42, 0.62))


def hand_pos(J):
    bpy.context.view_layer.update()
    sh = J["shR"].matrix_world.translation
    h = J["handR"].matrix_world.translation
    return h + (h - sh).normalized() * (BR * 0.9)


def breathe(J, t, sp=2.5):
    J["root"].location.z = 0.012 * abs(math.sin(t * sp))
    J["head"].rotation_euler = (0.04 * math.sin(t * 1.3), 0, 0.1 * math.sin(t * 0.9))


def press(t, period=1.6, phase=0.0):
    """검사기 머리가 내려와 볼을 누르는 주기 동작. 0=위, 1=누름"""
    u = ((t - phase) % period) / period
    return keys(u, [(0, 0), (0.25, 1), (0.6, 1), (0.85, 0), (1, 0)])


def set_press(k):
    HEAD.location.z = 1.42 - 0.17 * k
    LED.data.materials[0] = W.mat((90, 255, 150) if k > 0.95 else (255, 60, 60), 0.7, emit=4.0)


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


def path(s, x0, lane_x=0.0, bp=0.62, out=0.42, end=0.06):
    a = Vector((x0, 0.4, BR))
    m = Vector((lane_x + out, L * bp, BR))
    b = Vector((lane_x + end, L - 0.95, BR))
    return (1 - s) ** 2 * a + 2 * (1 - s) * s * m + s * s * b


def pins_pose(pins, t_after, lane_x=0.0, standing=(), hit_x=0.06):
    hit = Vector((lane_x + hit_x, L - 0.86, 0))
    for i, p in enumerate(pins):
        base = P0[p.name]
        p.rotation_mode = "QUATERNION"
        p.location = base.copy()
        p.rotation_quaternion = Quaternion()
        if i in standing or t_after <= 0:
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


A_HOME = ((0.7, -9.35, 0), math.pi + 0.9)
O_HOME = ((-0.5, -10.2, 0), math.pi - 0.3)


SOFT_P = dict(bp=0.48, out=0.40, end=0.06)
HARD_P = dict(bp=0.78, out=0.42, end=0.22)


def daylight(k):
    """0=평소, 1=밤 (타임랩스)"""
    SUN.data.energy = 2.0 * (1 - 0.8 * k)
    for o, e in zip(AREAS, AREA_E):
        o.data.energy = e * (1 - 0.6 * k)
    WBG.inputs["Strength"].default_value = 0.45 * (1 - 0.7 * k)


def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    reset(A, *A_HOME)
    reset(O, *O_HOME)
    face(A, "A", "smile")
    for b in [BALL, SOFT, HARD, SOAKB] + CBALLS:
        b.location = HIDE
        b.rotation_euler = (0, 0, 0)
    for o in BUBBLES + DROPS + TR_SOFT + TR_HARD + BADGES:
        o.location = HIDE
    pins_pose(PINS, 0)
    pins_pose(PINS_C, 0, -W.PITCH)
    grid_show(False)
    set_press(0)
    daylight(0)
    STAMP.location.z = CZ + 0.85
    SCAN.data.materials[0] = W.mat((90, 255, 150), 0, emit=6.0)
    HAND_C.rotation_euler = (0, 0, 0)
    cam.rotation_mode = "QUATERNION"
    O["shL"].rotation_euler = (R(-70), 0, R(-25))
    if name == "hook":
        BALL.location = (0, TY, BALL_Z)
        BALL.rotation_euler = (0, 0, R(-90))
        set_press(press(t, 2.4, 0.3))
        breathe(A, t)
        breathe(O, t + 1)
        A["head"].rotation_euler.z = R(-25)
        c, tc = cut(t, [2.3])
        if c == 0:   # 볼 표면 접사: 바늘이 꾹
            look2((-0.26, TY + 0.44, 1.33 - 0.03 * tc), (0.0, TY, 1.24), 42, roll=-6, focus=0.68, fstop=2.0)
        else:        # 한 번에 확 빠지며 전체 공개 (바닥 낮은 앵글)
            k = 1 - (1 - min(1, tc / 0.45)) ** 3
            loc = lerpv((-0.26, TY + 0.44, 1.33), (-1.25, -7.65, 0.45), k)
            look2(loc, (0.1, TY, 1.15), 42 + (20 - 42) * k, roll=8 * k)
    elif name == "why":
        A["root"].location.z = -6
        O["root"].location.z = -6
        hit_t = dur * 0.78
        s = min(1.0, t / hit_t)
        SOFT.location = path(s, 0.3, 0.0, **SOFT_P)
        HARD.location = path(s, 0.3 - W.PITCH, -W.PITCH, **HARD_P)
        SOFT.rotation_euler = (-f * 0.5, 0, 0)
        HARD.rotation_euler = (-f * 0.5, 0, 0)
        for i in range(NTR):   # 지나간 자리만 빛나는 궤적
            si = i / (NTR - 1)
            if si <= s:
                TR_SOFT[i].location = path(si, 0.3, 0.0, **SOFT_P).to_tuple()[:2] + (0.004,)
                TR_HARD[i].location = path(si, 0.3 - W.PITCH, -W.PITCH, **HARD_P).to_tuple()[:2] + (0.004,)
        if t >= hit_t:
            dt = t - hit_t
            SOFT.location = Vector((0.06 - 0.1 * dt, L - 0.95 + 1.6 * dt, BR))
            HARD.location = Vector((-W.PITCH + 0.22 + 0.05 * dt, L - 0.95 + 1.6 * dt, BR))
            pins_pose(PINS, dt)
            pins_pose(PINS_C, dt, -W.PITCH, standing=(2, 5, 9), hit_x=0.22)
        c, tc = cut(t, [dur * 0.55])
        if c == 0:   # 천장에서 수직으로 본 레인 도면
            y = min(SOFT.location.y + 1.6, L - 3.6)
            cam.rotation_mode = "XYZ"
            cam.location = (-1.0, y, 3.85)
            cam.rotation_euler = (0, 0, 0)
            cam.data.lens = 18
            cam.data.dof.use_dof = False
        else:        # 핀 앞 망원: 무른 볼 스트라이크 vs 단단한 볼 남은 핀
            look2((-1.0 + 0.15 * tc, L - 6.5, 0.6), (-1.0, L - 0.5, 0.22), 30, roll=whip(tc, 12), focus=5.8, fstop=4)
    elif name == "soak":
        reset(A, (BX - 0.6, TY - 0.55, 0), math.pi - 0.5)
        face(A, "A", "wow")
        breathe(A, t, 4)
        A["shL"].rotation_euler = (R(-40), 0, R(-10))
        A["shR"].rotation_euler = (R(-40), 0, R(10))
        k = smooth((t - 0.3) / 1.1)
        SOAKB.location = (BX, TY, 1.75 - 0.75 * k)
        SOAKB.rotation_euler = (0, 0, R(30) * k)
        te = t - 1.15   # 첨벙
        if 0 < te < 0.8:
            for i, d in enumerate(DROPS):
                a = i * 2 * math.pi / len(DROPS)
                v = 0.9 + 0.3 * (i % 3)
                DROPS[i].location = (BX + 0.22 * math.cos(a) * (0.6 + te), TY + 0.22 * math.sin(a) * (0.6 + te),
                                     1.25 + v * te - 4.9 * te * te)
        if t > 1.3:
            for i, b in enumerate(BUBBLES):
                u = ((t * 0.8 + i * 0.37) % 1)
                b.location = (BX + 0.17 * math.cos(i * 2.1), TY + 0.17 * math.sin(i * 2.1), 1.25 + 0.25 * u)
                b.scale = (1 - u,) * 3
        c, tc = cut(t, [2.3])
        if c == 0:   # 수면 높이에서 올려다보기
            look2((BX + 0.55, TY + 0.55, 1.3), (BX, TY, 1.55), 22, roll=-10, focus=0.75, fstop=2.8)
        else:        # 타임랩스: 시계 빨리 돌고 밤낮이 바뀜
            u = smooth(tc / (dur - 2.3))
            HAND_C.rotation_euler = (0, -u * 2 * math.pi * 15 / 12 * 12, 0)
            daylight(0.5 - 0.5 * math.cos(u * 2 * math.pi * 1.25))
            a = R(-50) + R(70) * u
            look2((BX + 1.6 * math.sin(a), TY + 1.6 * math.cos(a), 2.6), (BX + 0.15, TY - 0.1, 1.0), 26)
    elif name == "recover":
        SOAKB.location = (0, TY, BALL_Z)
        SOAKB.rotation_euler = (0, 0, R(-60))
        per = (dur - 0.6) / 3
        set_press(press(t, per, 0.2) if t < dur - 0.4 else 0)
        breathe(O, t)
        breathe(A, t + 0.5)
        A["head"].rotation_euler.z = R(-30)
        c, tc = cut(t, [0.2 + per, 0.2 + 2 * per])
        if c == 0:
            look2((-1.45, -8.55, 1.45), (0.0, TY, 0.98), 34, roll=whip(tc, -15))
        elif c == 1:
            look2((-1.15, -8.25, 2.3), (0.05, TY, 0.75), 30, roll=8 + whip(tc, 20))
        else:
            look2((0.6, -10.75, 1.05), (0.05, TY, 0.85), 26, roll=-6 + whip(tc, -20), focus=1.25, fstop=3.2)
    elif name == "rule":
        A["root"].location.z = -6
        O["root"].location.z = -6
        sp = 0.55   # 벨트 속도 m/s
        for i, b in enumerate(CBALLS):
            x = 2.4 + sp * t - i * 0.9 + 1.4
            if 2.5 < x < 7.7:
                b.location = (x, CY, CZ + 0.01 + BR)
                b.rotation_euler = (0, -x / BR, 0)
                if x > GX + 0.75:
                    BADGES[i].location = (x, CY, CZ + 0.01 + 2 * BR + 0.004)
            # 도장: 볼이 도장 밑을 지날 때 내려찍기
            dx = x - (GX + 0.75)
            if -0.12 < dx < 0.12:
                STAMP.location.z = CZ + 0.85 - (0.85 - 2 * BR - 0.06) * (1 - abs(dx) / 0.12)
            if -0.25 < x - GX < 0.25:
                SCAN.data.materials[0] = W.mat((255, 255, 255), 0, emit=9.0)
        for j, o in enumerate(BELT):
            o.location.x = 2.6 + ((j * 0.25 + sp * t) % 5.2)
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 벨트 옆 트래킹
            x = 3.8 + 0.4 * tc
            look2((x, -8.55, 1.05), (x + 0.3, CY, 0.95), 32)
        else:        # 게이트 아래 낮은 앵글
            look2((GX + 1.0, CY + 0.95, CZ + 0.12), (GX + 0.2, CY, CZ + 0.75), 18, roll=10 + whip(tc, 18))
    elif name == "field":
        grid_show(True)
        A["root"].location.z = -6
        O["root"].location.z = -6
        gx, gy = -2.71 + 6 * 0.38, -4.9 + 3 * 0.38
        GLOW.scale = (1 + 0.15 * math.sin(t * 6),) * 3
        c, tc = cut(t, [2.4])
        if c == 0:   # 천장에서 격자로 다이브
            k = smooth(tc / 2.4)
            cam.rotation_mode = "XYZ"
            cam.location = (gx + 0.35 * (1 - k), gy - 0.2, 3.85 - 2.6 * k)
            cam.rotation_euler = (R(8) * k, 0, R(25) * k)
            cam.data.lens = 22
            cam.data.dof.use_dof = False
        else:        # 빨간 볼에 고정한 채 뒤로 빠지는 줌(배경이 늘어남)
            k = smooth(tc / (dur - 2.4))
            d = 1.0 + 3.0 * k
            lens = 22 * d / 1.0
            dirv = Vector((0.35, -1.0, 0.55)).normalized()
            loc = Vector((gx, gy, 0.25)) + dirv * d
            look2(loc.to_tuple(), (gx, gy, 0.25), min(lens, 90), focus=d, fstop=2.2)
    elif name == "meaning":
        O["root"].location.z = -6
        face(A, "A", "focus")
        tr = dur * 0.36
        if t < tr:
            approach(A, 0.18, t / tr * REL_U)
            BALL.location = hand_pos(A)
        else:
            approach(A, 0.18, REL_U)
            p0 = hand_pos(A)
            approach(A, 0.18, min(1.0, REL_U + (t - tr) / 0.5 * (1 - REL_U)))
            hit_t = dur * 0.82
            s = min(1.0, (t - tr) / (hit_t - tr))
            BALL.location = path(s, p0.x, 0.0, bp=0.62, out=0.42, end=0.06)
            BALL.rotation_euler = (-f * 0.5, 0, 0)
            if t >= hit_t:
                dt = t - hit_t
                BALL.location = Vector((0.06 - 0.1 * dt, L - 0.95 + 1.6 * dt, BR))
                pins_pose(PINS, dt)
        c, tc = cut(t, [tr + 0.45])
        if c == 0:   # 파울라인에서 투구자를 정면으로
            look2((0.85, 0.7, 0.45), (0.2, -2.4, 0.75), 22, roll=-6)
        else:        # 핀 뒤 바닥: 볼이 화면 쪽으로, 핀이 카메라로
            look2((0.45, L + 0.45, 0.62), (0.0, L - 6.0, 0.08), 26, roll=whip(tc, -14), focus=6.5, fstop=5.6)
    else:  # summary: 캐릭터 주위를 도는 컷
        face(A, "A", "happy")
        reset(A, (0.55, -8.85, 0), math.pi + 0.35)
        hold(A)
        breathe(A, t)
        breathe(O, t + 1)
        SOAKB.location = (0, TY, BALL_Z)
        O["shR"].rotation_euler = (0, R(150), 0)
        a = R(-35) + R(150) * smooth(t / dur)
        cx, cy = 0.55, -8.85
        look2((cx + 2.0 * math.sin(a), cy + 2.0 * math.cos(a), 1.55), (cx - 0.15, cy - 0.3, 0.95), 28)
    if name == "summary":
        ball_at_chest(A, BALL)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


if __name__ == "__main__":
    for f in parse(sys.argv[3]):
        frame(f)
        sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", f, flush=True)
