"""EP.13 원페어 레인커티시 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep13.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100)
환경변수: RW, RH (해상도), SPP (샘플 수)
장소: 볼링장 world.alley(7) (레인 1~7번 = x -6..6, 앤볼 3번 x=-2, 같은 페어 4번 x=0) + 코스믹 볼링장 sets.cosmic(X=-50)
등장인물: 앤볼(3번) · veteran(1번) · rookie(2번) · kid(4번, 같은 페어) · pro(5번) · 동호인 둘(6·7번) · coach(경기임원)
천장 부감 샷에서는 천장·모니터를 숨기고 높이 14m 에서 레인 7개를 한 화면에 내려다본다(바닥 번호·발광판·페어 띠).
샷: hook(바닥 광각 올려다보기, 3·4번이 서로 눈치 → 천장 부감으로 휙, 번호 등장)
    one(부감: 2·4번 빨강, 나머지 초록, 초록 레인 투구 → 3번 등 뒤 바닥 광각)
    two(부감: 1·2·4·5번 빨강 → 왼쪽 위 높은 비스듬한 부감)
    pair(부감: 페어 띠가 차례로 → 3·4번 페어 뒤 망원)
    pair2(부감: 같은 페어 4번 + 1·2·5·6 빨강, 7번 초록 투구 → 7번 레인 바닥 광각)
    consec(4번 아이 어깨 너머, 멈칫 → 부감: 양옆 페어 불이 하나씩 켜진 뒤 아이 투구)
    card(경기임원 망원, 화이트 → 옐로우카드 → 아래서 올려다보기)
    red(레드카드 접사 심도 → 3번 레인 점수 모니터 앞 '0')
    go(코스믹: 양옆 페어 초록, 바로 투구 등 뒤 바닥 광각 → 핀 데크 스트라이크)
    summary(앤볼이 양옆을 살핌, 크레인 다운)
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
xs = W.alley(7, npc=False)          # 레인 1~7번
LX = {i + 1: x for i, x in enumerate(xs)}
# 천장 부감 때 숨길 것: 볼링장 안의 높은 물체(천장·조명 띠·모니터·벽 위쪽)
CEIL = [o for o in bpy.data.objects if o.type in ("MESH", "FONT") and o.location.z > 2.4 and abs(o.location.x) < 20]
CZ = S.cosmic(-50.0)
cx = CZ["lanes"]
PINS = {}
for x in xs + cx:
    PINS[x] = W.pin_set(x, f"p{x}")
P0 = {p.name: p.location.copy() for ps in PINS.values() for p in ps}
S._fill_light((cx[1], -7.5, 2.2), 260, color=(0.85, 0.7, 1.0))

# ---------------- 등장인물 ----------------
G1 = S.person("rookie", HIDE, math.pi, "smile")
G1n = W.character(HIDE, math.pi, "smile", shirt=(60, 190, 150), hair="spike")
G2n = W.character(HIDE, math.pi, "smile", shirt=(255, 120, 150), hair="bob")
CH = {
    "V": S.person("veteran", HIDE, math.pi, "smile"),
    "K": G1,
    "E": S.person("enbowl", HIDE, math.pi, "smile"),
    "D": S.person("kid", HIDE, math.pi, "smile"),
    "P": S.person("pro", HIDE, math.pi, "focus"),
    "G6": G1n,
    "G7": G2n,
    "C": S.person("coach", HIDE, 0, "focus"),
}
FACE = {k: ("focus" if k in ("P", "C") else "smile") for k in CH}
LANE_OF = {"V": 1, "K": 2, "E": 3, "D": 4, "P": 5, "G6": 6, "G7": 7}
BCOL = {"V": (150, 120, 230), "K": (255, 200, 60), "E": W.CHAR, "D": (90, 200, 120), "P": (220, 40, 60),
        "G6": (60, 130, 255), "G7": (255, 140, 40)}
BALL = {k: W.ball(c, slash=W.ORANGE if k == "E" else None) for k, c in BCOL.items()}

# ---------------- 소품 ----------------
M = {"me": W.mat(W.ORANGE, 0.5, emit=2.2), "wait": W.mat((255, 60, 80), 0.5, emit=2.2),
     "go": W.mat((60, 220, 120), 0.5, emit=1.8)}
TILES = {}
for i, x in LX.items():
    TILES[i] = W.box(HIDE, (1.45, 4.3, 0.012), (255, 255, 255), 0.0)
NUMS = {}
FONT = bpy.data.fonts.load(os.path.join(W.ROOT, "fonts/Pretendard-Black.otf"))


def text_obj(body, size, rgb, emit, rot=(0, 0, 0)):
    bpy.ops.object.text_add(location=HIDE, rotation=rot)
    t = bpy.context.object
    t.data.body = body
    t.data.font = FONT
    t.data.size = size
    t.data.extrude = 0.01
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.materials.append(W.mat(rgb, 0.4, emit=emit))
    return t


for i in LX:
    NUMS[i] = text_obj(str(i), 0.95, (255, 255, 255), 3.0)
# 페어 띠 (어프로치 뒤)
PAIRS = [((1, 2), (90, 150, 255)), ((3, 4), W.ORANGE), ((5, 6), (90, 150, 255)), ((7,), (170, 174, 190))]
PBAR = []
for lanes, col in PAIRS:
    x0 = sum(LX[i] for i in lanes) / len(lanes)
    w = 2.0 * len(lanes) - 0.25
    PBAR.append((W.box(HIDE, (w, 0.55, 0.05), col, 0.02, emit=1.6), (x0, -5.55, 0.03)))
# 양옆 페어 확인 불 (consec)
LAMP = {s: W.sphere(HIDE, 0.32, (120, 120, 130), 0.3, 0.2, seg=24) for s in ("L", "R")}
LAMP_M = {"off": W.mat((110, 110, 120), 0.4), "on": W.mat((60, 230, 120), 0.3, emit=5.0)}
# 카드 (경기임원)
CARDS = {k: W.box(HIDE, (0.36, 0.02, 0.5), c, 0.015, emit=0.3 if k != "red" else 0.8)
         for k, c in (("white", (250, 250, 250)), ("yellow", (255, 214, 40)), ("red", (235, 40, 50)))}
# 점수 모니터 앞 '0'
ZERO_BG = W.box(HIDE, (1.4, 0.04, 0.8), (30, 10, 14), 0.02)
ZERO = text_obj("0", 0.75, (255, 60, 70), 6.0, rot=(R(90), 0, 0))
# 코스믹 양옆 초록판
CZT = [W.box(HIDE, (1.45, 4.3, 0.012), (255, 255, 255), 0.0) for _ in range(2)]

W.lights_world()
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


def top(x=0.0, y=-6.0, z=14.0, lens=18, yaw=0.0):
    """천장을 숨기고 수직으로 내려다보기 (화면 위쪽 = 레인 방향 +y)"""
    ceiling(False)
    cam.location = (x, y, z)
    cam.data.lens = lens
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = Quaternion((0, 0, 1), R(yaw))
    cam.data.dof.use_dof = False


def ceiling(on):
    for o in CEIL:
        o.hide_render = not on


def lerpv(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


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


def ball_at_chest(J, b):
    bpy.context.view_layer.update()
    b.location = J["root"].matrix_world @ Vector((0, -0.42, 0.62))


def hand_pos(J):
    bpy.context.view_layer.update()
    sh = J["shR"].matrix_world.translation
    h = J["handR"].matrix_world.translation
    return h + (h - sh).normalized() * (BR * 0.9)


Y0, YF, REL_U, TA, TRAVEL = -4.0, -0.6, 0.86, 1.9, 1.7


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


def path(s, x0, lane_x, out=0.38, end=0.06):
    a = Vector((x0, 0.2, BR))
    m = Vector((lane_x + out, L * 0.6, BR))
    b = Vector((lane_x + end, L - 0.95, BR))
    return (1 - s) ** 2 * a + 2 * (1 - s) * s * m + s * s * b


def pins_reset(lane_x):
    for p in PINS[lane_x]:
        p.rotation_mode = "QUATERNION"
        p.location = P0[p.name].copy()
        p.rotation_quaternion = Quaternion()


def pins_pose(lane_x, t_after, standing=()):
    hit = Vector((lane_x + 0.06, L - 0.86, 0))
    for i, p in enumerate(PINS[lane_x]):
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


def wait_pose(key, x, t, y=Y0):
    J, b = CH[key], BALL[key]
    reset(J, (x, y, 0))
    hold_pose(J)
    J["root"].location.z += 0.012 * abs(math.sin(t * 2.5 + x))
    ball_at_chest(J, b)


def throw(key, lane_x, t, t0, standing=()):
    """t0 에 투구 시작. 반환: 핀에 맞은 뒤 지난 시간(음수면 아직)"""
    J, b = CH[key], BALL[key]
    u = (t - t0) / TA
    if u < 0:
        wait_pose(key, lane_x, t)
        pins_reset(lane_x)
        return -9
    approach(J, lane_x, min(u, 1.0))
    t_rel = t0 + TA * REL_U
    if t < t_rel:
        b.location = hand_pos(J)
        pins_reset(lane_x)
        return -9
    s = (t - t_rel) / TRAVEL
    if s <= 1:
        b.location = path(s, lane_x + 0.25, lane_x)
        b.rotation_euler = (-(s * L) / BR, 0, 0)
    else:
        b.location = HIDE
    after = t - t_rel - TRAVEL
    pins_pose(lane_x, after, standing)
    return after


def lanes(t, waiting=(), throwing=None, me=None, show=True, tiles=None, tile_t=0.0):
    """레인 1~7 볼러 배치. waiting: 기다리는 레인, throwing: {레인: 투구 시작 시각}, tiles: {레인: 상태}"""
    throwing = throwing or {}
    for key, i in LANE_OF.items():
        if not show:
            continue
        x = LX[i]
        if i in throwing:
            throw(key, x, t, throwing[i])
        else:
            wait_pose(key, x, t)
            if i in waiting:
                face(key, "nervous" if key in ("K", "D") else FACE[key])
    for i, st in (tiles or {}).items():
        k = ease_out((tile_t - 0.08 * abs(i - 3)) / 0.35)
        if k <= 0:
            continue
        o = TILES[i]
        o.data.materials[0] = M[st]
        o.location = (LX[i], -2.55, 0.006)
        o.scale = (1, k, 1)


def nums(t_on=9.0):
    for i, o in NUMS.items():
        k = ease_out((t_on - 0.06 * i) / 0.3)
        if k <= 0:
            continue
        o.location = (LX[i], -0.95, 0.015)
        o.scale = (k, k, k)


def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    ceiling(True)
    for k, J in CH.items():
        J["root"].location = HIDE
        face(k, "focus" if k in ("P", "C") else "smile")
    for b in BALL.values():
        b.location = HIDE
        b.rotation_euler = (0, 0, 0)
    for o in list(TILES.values()) + list(NUMS.values()) + list(LAMP.values()) + list(CARDS.values()) + CZT + [ZERO, ZERO_BG]:
        o.location = HIDE
        o.scale = (1, 1, 1)
    for o, _ in PBAR:
        o.location = HIDE
        o.scale = (1, 1, 1)
    for x in PINS:
        pins_reset(x)
    cam.rotation_mode = "QUATERNION"
    cam.data.dof.use_dof = False

    if name == "hook":
        lanes(t)
        E, D = CH["E"], CH["D"]
        k = smooth((t - 1.0) / 0.4)
        E["head"].rotation_euler.z = R(-35) * k * math.sin(min(1, (t - 1.0) / 1.4) * math.pi)
        D["head"].rotation_euler.z = R(35) * k
        face("D", "nervous")
        if t > 1.6:
            face("E", "wow")
        c, tc = cut(t, [2.7])
        if c == 0:   # 바닥 광각 올려다보기: 3·4번이 서로 눈치
            kk = smooth(tc / 2.7)
            look2((-1.0 + 0.1 * kk, -1.6 - 0.2 * kk, 0.22), (-1.0, -4.0, 1.0), 18, roll=-7 + 4 * kk)
        else:        # 천장 부감으로 휙: 레인 7개, 번호
            nums(tc - 0.15)
            kk = ease_out(tc / 0.7)
            top(0, -6.0, 14 - 5 * (1 - kk), 18, yaw=-25 * (1 - kk))
    elif name == "one":
        c, tc = cut(t, [dur * 0.55])
        lanes(t, waiting=(2, 4), throwing={1: 0.3, 3: 0.5, 5: 0.4, 6: 0.6, 7: 0.35},
              tiles={3: "me", 2: "wait", 4: "wait", 1: "go", 5: "go", 6: "go", 7: "go"}, tile_t=t)
        nums()
        if c == 0:   # 1~5번에 가깝게 내려다보기
            top(-2.0, -4.6, 9.0 + 1.0 * smooth(tc / (dur * 0.55)), 18)
        else:        # 3번 등 뒤 바닥 광각: 2·4번 빨간 판 위에서 대기
            look2((-2.9, -5.1, 1.0), (-1.8, -1.5, 0.3), 18, roll=8 + whip(tc, 18))
    elif name == "two":
        c, tc = cut(t, [dur * 0.55])
        lanes(t, waiting=(1, 2, 4, 5), throwing={3: 0.4, 6: 0.5, 7: 0.3},
              tiles={3: "me", 1: "wait", 2: "wait", 4: "wait", 5: "wait", 6: "go", 7: "go"}, tile_t=t)
        nums()
        if c == 0:   # 줌아웃하며 넓어지는 범위
            top(-1.0, -5.6, 9.5 + 4.5 * smooth(tc / (dur * 0.55)), 18)
        else:        # 왼쪽 위 높은 비스듬한 부감
            ceiling(True)
            u = smooth(tc / (dur * 0.45))
            look2((-9.0 + 1.5 * u, -10.5 + u, 4.0), (0.5, -2.8, 0.2), 22, roll=-6 + whip(tc, -20))
    elif name == "pair":
        c, tc = cut(t, [dur * 0.55])
        lanes(t)
        nums()
        for j, (o, loc) in enumerate(PBAR):
            k = ease_out((t - 0.3 - 0.35 * j) / 0.35)
            if k > 0:
                o.location = loc
                o.scale = (k, 1, 1)
        if c == 0:   # 뒤쪽 높은 비스듬한 부감 (천장·뒷벽 숨김)
            ceiling(False)
            u = smooth(tc / (dur * 0.55))
            look2((0.0, -15.5 + u, 9.5), (0.0, -3.0, 0.0), 22, roll=0)
        else:        # 3·4번 페어 뒤 망원: 둘이 한 페어
            face("E", "happy")
            face("D", "happy")
            look2((-1.0, -10.6, 2.3), (-1.0, -4.2, 0.8), 45, roll=whip(tc, 10), focus=6.6, fstop=2.8)
    elif name == "pair2":
        c, tc = cut(t, [dur * 0.5])
        lanes(t, waiting=(1, 2, 4, 5, 6), throwing={3: 0.5, 7: 0.3},
              tiles={3: "me", 4: "wait", 1: "wait", 2: "wait", 5: "wait", 6: "wait", 7: "go"}, tile_t=t)
        nums()
        for o, loc in PBAR:
            o.location = loc
        if c == 0:
            top(yaw=-3 * smooth(t / dur))
        else:        # 7번 레인 바닥 광각: 7번은 같이 던진다
            look2((7.3, -1.4, 0.25), (1.0, -4.2, 0.9), 20, roll=-9 + whip(tc, -18))
    elif name == "consec":
        # 앤볼이 방금 던졌다(3번), 같은 페어 4번 아이가 바로 던지려다 멈칫 → 양옆 페어 한 명씩 던진 뒤 투구
        tL, tR = 0.7, 1.5                  # 2번·5번 투구 시작
        d_go = tR + TA * REL_U + 0.2       # 아이 투구 시작
        lanes(t, throwing={3: -1.2, 2: tL, 5: tR, 4: d_go})
        D = CH["D"]
        if t < d_go:
            face("D", "nervous")
            D["root"].location.y = Y0 + 0.25 * math.sin(min(1, t / 0.5) * math.pi) * (t < 0.6)
        for s, (x0, tt) in (("L", (-5.0, tL + TA * REL_U)), ("R", (3.0, tR + TA * REL_U))):
            LAMP[s].location = (x0, -5.55, 1.8)
            LAMP[s].data.materials[0] = LAMP_M["on" if t > tt else "off"]
        c, tc = cut(t, [dur * 0.42])
        if c == 0:   # 아이 어깨 너머 낮은 망원
            look2((0.5, -7.0, 1.2), (-0.3, 2.0, 0.5), 32, roll=-6)
        else:
            for o, loc in PBAR:
                o.location = loc
            nums()
            for o in LAMP.values():
                o.scale = (2.4, 2.4, 2.4)
            top(0.0, -5.4, 12.0, 18, yaw=whip(tc, 14))
    elif name == "card":
        C = CH["C"]
        reset(C, (-1.0, -5.9, 0), 0)
        face("C", "focus")
        lanes(t, waiting=(1, 2, 3, 4, 5, 6, 7))
        face("D", "nervous")
        up = ease_out((t - 0.3) / 0.35)
        sw = dur * 0.5
        C["shR"].rotation_euler = (0, 0, 0)
        C["shR"].rotation_euler.x = R(-165) * up
        bpy.context.view_layer.update()
        hp = C["handR"].matrix_world.translation
        card = CARDS["white" if t < sw else "yellow"]
        card.location = (hp.x - 0.05, hp.y - 0.06, hp.z + 0.3)
        card.rotation_euler = (0, R(-8), 0)
        c, tc = cut(t, [sw])
        if c == 0:   # 망원 정면
            look2((-0.2, -9.6, 1.9), (-0.9, -5.9, 1.2), 45, roll=4, focus=3.8, fstop=2.0)
        else:        # 아래서 올려다보기 (옐로우카드)
            cl = card.location
            look2((cl.x + 0.35, cl.y - 1.25, 0.45), (cl.x + 0.2, cl.y, cl.z + 0.05), 22, roll=-10 + whip(tc, 22))
    elif name == "red":
        C = CH["C"]
        reset(C, (-1.0, -5.9, 0), 0)
        face("C", "focus")
        C["shR"].rotation_euler.x = R(-165)
        bpy.context.view_layer.update()
        hp = C["handR"].matrix_world.translation
        CARDS["red"].location = (hp.x - 0.05, hp.y - 0.06, hp.z + 0.3)
        lanes(t, waiting=(1, 2, 3, 4, 5, 6, 7))
        face("E", "wow")
        c, tc = cut(t, [1.5])
        if c == 0:   # 레드카드 접사
            cl = CARDS["red"].location
            look2((cl.x + 0.5, cl.y - 1.3, cl.z - 0.1), (cl.x, cl.y, cl.z), 50, roll=9, focus=1.4, fstop=1.6)
        else:        # 3번 레인 점수 모니터 앞 '0'
            k = ease_out((tc - 0.15) / 0.3)
            ZERO_BG.location = (LX[3], -0.8, 3.1)
            ZERO.location = (LX[3], -0.83, 3.1)
            ZERO.scale = (k, k, k)
            look2((-1.2, -4.6, 1.5), (LX[3], -0.8, 3.0), 30, roll=whip(tc, -12))
    elif name == "go":
        lx = cx[1]
        for i, x in enumerate((cx[0], cx[2])):
            k = ease_out((t - 0.1) / 0.3)
            CZT[i].data.materials[0] = M["go"]
            CZT[i].location = (x, -2.55, 0.006)
            CZT[i].scale = (1, k, 1)
        after = throw("E", lx, t, 0.5)
        face("E", "focus" if after < 0.3 else "happy")
        c, tc = cut(t, [dur * 0.62])
        if c == 0:   # 등 뒤 바닥 광각, 양옆 초록
            u = smooth(tc / (dur * 0.62))
            look2((lx + 0.6, -6.6 + 2.2 * u, 0.22), (lx, 2.0 + 4 * u, 0.9), 18, roll=-10 + whip(tc, -22, 0.3))
        else:        # 핀 데크
            look2((lx - 0.5, L - 3.4, 0.75), (lx, L - 0.6, 0.3), 40, roll=-4)
    else:  # summary: 앤볼이 양옆을 살핀다
        lanes(t, waiting=(1, 2, 4, 5, 6, 7))
        E = CH["E"]
        E["head"].rotation_euler.z = R(45) * math.sin(t * 1.6)
        face("E", "focus")
        C = CH["C"]
        reset(C, (-3.0, -6.0, 0), R(-150))
        k2 = smooth(t / 3.5)
        look2((0.2 - 0.3 * k2, -1.3 - 0.4 * k2, 2.8 - 1.4 * k2), (-2.3, -4.4, 0.9), 22)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료: bg.png(원페어 상태 부감) + face.png(놀란 앤볼, 배경 투명)"""
    frame(0)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    if os.environ.get("ONLY_FACE"):
        sc.render.filepath = ""
    for k, J in CH.items():
        J["root"].location = HIDE
    lanes(0.0, waiting=(1, 2, 4, 5, 6), tiles={3: "me", 4: "wait", 1: "wait", 2: "wait", 5: "wait", 6: "wait", 7: "go"},
          tile_t=5.0)
    nums()
    for o, loc in PBAR:
        o.location = loc
    top(0.0, -7.2, 12.5, 18)
    if not os.environ.get("ONLY_FACE"):
        sc.render.filepath = os.path.join(OUT, "bg.png")
        bpy.ops.render.render(write_still=True)
    ceiling(True)
    for k, J in CH.items():
        J["root"].location = HIDE
    for b in BALL.values():
        b.location = HIDE
    E = CH["E"]
    reset(E, (200.0, 0.0, 0), R(-15))           # 빈 곳에서 혼자 (배경 투명)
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
