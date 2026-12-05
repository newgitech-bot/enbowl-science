"""EP.13 레인 커티시(옆 레인과 투구 순서) 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep13.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100)
환경변수: RW, RH (해상도), SPP (샘플 수)
장소: 볼링장 world.alley() (앤볼 레인 x=0, 오른쪽 레인 x=2) + 코스믹 볼링장 sets.cosmic(X=-50)
등장인물: 앤볼(주인공) · veteran(오른쪽 레인 볼러) · rookie(어프로치 수다·스페어 남김) · kid(세리머니) · coach(정리)
샷: hook(바닥 광각 올려다보기, 둘이 동시에 올라서 서로 쳐다봄 → 천장 수직 부감으로 휙)
    first(뒤쪽 높은 망원, 먼저 선 쪽 바닥 발광 → 투구하는 베테랑 등 뒤 낮은 트래킹)
    right(천장 부감, 오른쪽 레인 바닥 화살표 → 베테랑 얼굴 돌리 줌)
    wait(앤볼 어깨 너머 망원, 옆 레인 볼 → 옆 레인 핀 접사 → 파울라인에서 앤볼 투구 정면 광각)
    go(코스믹: 볼 접사 심도 → 휙 돌아 등 뒤 바닥 광각 → 핀 데크 스트라이크)
    chat(코스믹: 높은 부감 회전, 말풍선 → 파울라인 바닥에서 둘이 내려가는 뒷모습)
    step(코스믹: 핀 데크 망원 7·10 남음 → 높은 크레인, 루키가 내려가고 앤볼이 올라섬)
    cheer(볼링장: 핀 데크 스트라이크 → 아이 세리머니, 내 레인 경계선 발광, 크레인 업)
    summary(코치와 앤볼, 양옆 보기, 크레인 다운)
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
xs = W.alley(5)
CZ = S.cosmic(-50.0)
cx = CZ["lanes"]                    # [-52, -50, -48]
PINS = {}
for x in xs + cx:
    PINS[x] = W.pin_set(x, f"p{x}")
P0 = {p.name: p.location.copy() for ps in PINS.values() for p in ps}
S._fill_light((cx[1], -7.5, 2.2), 260, color=(0.85, 0.7, 1.0))

# ---------------- 등장인물 ----------------
E = S.person("enbowl", (0, -4, 0), math.pi, "smile")
V = S.person("veteran", (2, -4, 0), math.pi, "smile")
K = S.person("rookie", HIDE, math.pi, "smile")
D = S.person("kid", HIDE, math.pi, "happy")
C = S.person("coach", HIDE, 0, "smile")
CH = {"E": E, "V": V, "K": K, "D": D, "C": C}
FACE = {"E": "smile", "V": "smile", "K": "smile", "D": "happy", "C": "smile"}
BALL = {"E": W.ball(), "V": W.ball((150, 120, 230), slash=None), "K": W.ball((255, 200, 60), slash=None),
        "D": W.ball((90, 200, 120), r=0.15, slash=None)}

# ---------------- 소품 ----------------
# 먼저 올라선 쪽 바닥 발광판
TILE = W.box(HIDE, (1.3, 0.9, 0.012), (255, 150, 40), 0.0, emit=3.0)
TILE2 = W.box(HIDE, (1.3, 0.9, 0.012), (120, 130, 160), 0.0, emit=0.6)
# 오른쪽 레인 화살표 (바닥 꺾쇠 4개)
CHEV = []
for i in range(4):
    g = W.empty(f"chev{i}", HIDE)
    for k in (-1, 1):
        W.box((0.17 * k, 0, 0), (0.42, 0.1, 0.012), (255, 214, 60), 0.0, emit=4.0, P=g, rot=(0, 0, R(-35 * k)))
    CHEV.append(g)
# 말풍선 (chat)
BUB = []
for i in range(2):
    g = W.empty(f"bub{i}", HIDE)
    W.box((0, 0, 0), (0.62, 0.12, 0.4), (255, 255, 255), 0.08, emit=0.6, P=g)
    W.box((0.12 * (1 if i else -1), 0, -0.24), (0.12, 0.1, 0.14), (255, 255, 255), 0.03, emit=0.6, P=g,
          rot=(0, R(35 if i else -35), 0))
    for j in range(3):
        W.sphere((-0.15 + j * 0.15, -0.07, 0), 0.04, (40, 40, 46), 0.4, 0.0, P=g, seg=12)
    BUB.append(g)
# 내 레인 경계선 (cheer): 어프로치 양옆
EDGE = [W.box(HIDE, (0.05, 4.6, 0.02), (255, 214, 60), 0.0, emit=5.0) for _ in range(2)]

W.lights_world()
cam = W.camera()
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))
WBG = bpy.context.scene.world.node_tree.nodes["Background"]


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


def top(x, y, z, lens, yaw=0.0):
    """천장에서 거의 수직으로 내려다보기 (화면 위쪽 = +y 방향, yaw 로 회전)"""
    cam.location = (x, y, z)
    cam.data.lens = lens
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = Quaternion((0, 0, 1), R(yaw))
    cam.data.dof.use_dof = False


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


def gone(J):
    J["root"].location = HIDE


def breathe(J, t, sp=2.5):
    J["root"].location.z += 0.012 * abs(math.sin(t * sp))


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


def walk(J, a, b, t, t0, t1, rz=math.pi, carry=None):
    """a→b 로 걷기 (t0~t1). carry: 가슴에 든 볼"""
    u = smooth((t - t0) / max(t1 - t0, 1e-3))
    reset(J, lerpv(a, b, u), rz)
    moving = t0 < t < t1
    ph = (t - t0) * 9.0
    if moving:
        J["legL"].rotation_euler.x = R(28) * math.sin(ph)
        J["legR"].rotation_euler.x = -R(28) * math.sin(ph)
        J["root"].location.z += 0.03 * abs(math.sin(ph))
    if carry is not None:
        hold_pose(J)
        ball_at_chest(J, carry)
    elif moving:
        J["shL"].rotation_euler.x = -R(22) * math.sin(ph)
        J["shR"].rotation_euler.x = R(22) * math.sin(ph)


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


def throw(key, lane_x, t, t0, standing=()):
    """t0 에 투구 시작. 반환: 핀에 맞은 뒤 지난 시간(음수면 아직)"""
    J, b = CH[key], BALL[key]
    u = (t - t0) / TA
    if u < 0:
        reset(J, (lane_x, Y0, 0))
        hold_pose(J)
        ball_at_chest(J, b)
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
        b.location = path(1, lane_x + 0.25, lane_x) + Vector((0, 0.6 * min(1, s - 1) * 3, 0))
        if s > 1.25:
            b.location = HIDE
    after = t - t_rel - TRAVEL
    pins_pose(lane_x, after, standing)
    return after


def chev(on_t, lane_x):
    for i, g in enumerate(CHEV):
        k = ease_out((on_t - 0.18 * i) / 0.3)
        if k <= 0:
            g.location = HIDE
            continue
        g.location = (lane_x, -3.0 + 0.45 * i, 0.012)
        g.scale = (k, k, 1)


def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    for k in CH:
        gone(CH[k])
        face(k, "smile")
    face("D", "happy")
    for b in BALL.values():
        b.location = HIDE
        b.rotation_euler = (0, 0, 0)
    for o in [TILE, TILE2] + CHEV + BUB + EDGE:
        o.location = HIDE
        o.scale = (1, 1, 1)
    for x in PINS:
        pins_reset(x)
    cam.rotation_mode = "QUATERNION"

    if name == "hook":
        # 둘이 동시에 뒤에서 걸어 올라와 어프로치에 선다 → 서로 쳐다봄
        walk(E, (0, -6.4, 0), (0, Y0, 0), t, 0.2, 1.8, carry=BALL["E"])
        walk(V, (2, -6.4, 0), (2, Y0, 0), t, 0.2, 1.8, carry=BALL["V"])
        k = smooth((t - 2.0) / 0.4)
        E["head"].rotation_euler.z = R(-40) * k
        V["head"].rotation_euler.z = R(40) * k
        if t > 2.2:
            face("E", "wow")
            face("V", "wow")
        c, tc = cut(t, [2.6])
        if c == 0:   # 바닥 광각 올려다보기: 둘이 동시에 걸어 들어와 서로 쳐다봄
            kk = smooth(tc / 2.6)
            look2((1.0 + 0.15 * kk, -1.5 - 0.25 * kk, 0.22), (1.0, -4.0, 1.0), 18, roll=-8 + 4 * kk)
        else:        # 천장 수직 부감으로 휙: 두 레인에 나란히 선 두 사람
            kk = smooth(tc / max(dur - 2.6, 0.1))
            top(1.0, -5.3 + 0.3 * kk, 3.9 - 0.4 * kk, 15, yaw=-12 + 12 * kk + whip(tc, 20, 0.3))
    elif name == "first":
        # 베테랑이 먼저 올라서고(발광판), 앤볼은 늦게 → 베테랑 투구
        c, tc = cut(t, [dur * 0.42])
        if c == 0:
            walk(V, (2, -6.2, 0), (2, Y0, 0), t, 0.0, 1.1, carry=BALL["V"])
            walk(E, (0, -7.0, 0), (0, Y0, 0), t, 0.9, 2.4, carry=BALL["E"])
            ko = ease_out((t - 1.1) / 0.35)
            if ko > 0:
                TILE.location = (2, Y0, 0.01)
                TILE.scale = (ko, ko, 1)
            if t > 2.4:
                TILE2.location = (0, Y0, 0.01)
            if t > 1.6:
                E["head"].rotation_euler.z = R(-35)
            look2((-1.6, -11.0, 3.6), (1.0, -4.6, 0.55), 62, roll=4)
        else:        # 베테랑 투구, 등 뒤 낮은 트래킹
            TILE.location = (2, Y0, 0.01)
            reset(E, (0, Y0, 0))
            hold_pose(E)
            ball_at_chest(E, BALL["E"])
            E["head"].rotation_euler.z = R(-30)
            throw("V", 2, tc, 0.15)
            u = smooth(tc / (dur * 0.58))
            look2((2.6, -6.4 + 2.4 * u, 0.4), (2.0, 1.5 + 4 * u, 0.6), 22, roll=6 + whip(tc, 20))
    elif name == "right":
        # 동시에 섰을 때: 오른쪽 레인(베테랑) 바닥에 화살표
        reset(E, (0, Y0, 0))
        reset(V, (2, Y0, 0))
        for J, key in ((E, "E"), (V, "V")):
            hold_pose(J)
            breathe(J, t)
            ball_at_chest(J, BALL[key])
        chev(t - 0.6, 2)
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 천장 부감, 살짝 회전
            top(1.0, -4.6, 3.85, 16, yaw=-10 + 14 * smooth(tc / (dur * 0.5)))
        else:        # 베테랑 얼굴 돌리 줌, 앤볼은 손으로 '먼저 하세요'
            face("V", "happy")
            E["head"].rotation_euler.z = R(-40)
            E["shL"].rotation_euler = (R(-70), 0, R(-35))
            kk = smooth(tc / (dur * 0.5))
            d = 1.3 + 2.4 * kk
            dirv = Vector((-0.45, 1.0, 0.1)).normalized()
            tgt = Vector((1.55, Y0, 1.2))
            look2((tgt + dirv * d).to_tuple(), tgt.to_tuple(), min(16 * d / 1.3, 46), focus=d, fstop=2.4)
    elif name == "wait":
        # 베테랑 투구(1초 앞에서 시작)를 기다렸다가 앤볼이 던진다
        throw("V", 2, t + 1.0, 0.0)
        c, tc = cut(t, [1.5, 3.0])
        if c < 2:
            reset(E, (0, Y0, 0))
            hold_pose(E)
            breathe(E, t)
            ball_at_chest(E, BALL["E"])
            E["head"].rotation_euler.z = R(-25)
        if c == 0:   # 앤볼 어깨 너머 망원: 옆 레인 볼러와 굴러가는 볼
            look2((-0.5, -7.2, 1.75), (1.6, 2.0, 0.4), 50, roll=-5, focus=4.2, fstop=2.0)
        elif c == 1:  # 옆 레인 핀 데크 바닥 접사
            look2((2.55, L - 2.6, 0.12), (2.0, L - 0.6, 0.25), 34, roll=8 + whip(tc, -14))
        else:        # 앤볼 차례: 파울라인에서 정면 광각
            reset(V, (2.3, -2.6, 0), 0)
            face("E", "focus")
            throw("E", 0, tc, 0.1)
            look2((0.35, 0.9, 0.35), (0.0, -3.0, 0.95), 20, roll=-6 + whip(tc, 16))
    elif name == "go":
        # 코스믹: 준비 끝 → 바로 투구
        lx = cx[2]
        D["root"].location = (cx[1] - 0.3, -6.6, 0)
        D["root"].rotation_euler = (0, 0, 0.3)
        face("E", "focus")
        c, tc = cut(t, [1.3, dur * 0.72])
        if c == 0:   # 볼을 든 손 접사, 네온 보케
            reset(E, (lx, Y0, 0))
            hold_pose(E)
            breathe(E, t)
            ball_at_chest(E, BALL["E"])
            bpy.context.view_layer.update()
            bl = BALL["E"].location
            look2((bl.x + 0.75, bl.y + 1.25, bl.z + 0.2), (bl.x, bl.y, bl.z + 0.05), 45, roll=10, focus=1.45, fstop=1.8)
        else:
            after = throw("E", lx, t, 1.3)
            if c == 1:   # 휙 돌아 등 뒤 바닥 광각
                u = smooth(tc / (dur * 0.72 - 1.3))
                look2((lx + 0.7, -6.0 + 2.0 * u, 0.2), (lx, 2.0 + 4 * u, 0.8), 18, roll=-12 + whip(tc, -28, 0.3))
            else:        # 핀 데크 정면 망원
                look2((lx - 0.5, L - 3.4, 0.75), (lx, L - 0.6, 0.3), 40, roll=-4)
                if after > 0.4:
                    face("E", "happy")
    elif name == "chat":
        # 루키와 아이가 어프로치에서 수다 → 뒤쪽 자리로 내려간다. 앤볼은 오른쪽 레인에서 대기
        lx = cx[1]
        reset(E, (cx[2], Y0, 0))
        hold_pose(E)
        breathe(E, t)
        ball_at_chest(E, BALL["E"])
        c, tc = cut(t, [dur * 0.5])
        if c == 0:
            reset(K, (lx - 0.25, -3.4, 0), math.pi / 2 + 0.2)
            reset(D, (lx + 0.35, -3.5, 0), -math.pi / 2 - 0.2)
            for J, ph in ((K, 0), (D, 1.1)):
                J["head"].rotation_euler.x = 0.12 * math.sin(t * 6 + ph)
                J["shR"].rotation_euler = (R(-40) + R(25) * math.sin(t * 5 + ph), 0, 0)
            face("K", "happy")
            face("E", "nervous")
            E["head"].rotation_euler.z = R(35)
            for i, (J, ph) in enumerate(((K, 0.0), (D, 0.5))):
                k = ease_out(((t - 0.3 - ph) % 1.0) / 0.25)
                bpy.context.view_layer.update()
                hp = J["head"].matrix_world.translation
                BUB[i].location = (hp.x + (-0.25 if i == 0 else 0.25), hp.y, hp.z + 0.95)
                BUB[i].scale = (k, k, k)
            a = R(-25) + R(30) * smooth(tc / (dur * 0.5))
            top_x, top_y = lx + 0.5, -3.6
            look2((top_x + 2.6 * math.sin(a), top_y - 2.6 * math.cos(a), 3.7), (top_x, top_y + 0.2, 0.5), 20, roll=-10)
        else:       # 파울라인 바닥에서 본 뒷모습: 둘이 뒤쪽 자리로
            walk(K, (lx - 0.25, -3.4, 0), (lx - 0.5, -6.8, 0), tc, 0.1, 2.4, rz=0)
            walk(D, (lx + 0.35, -3.5, 0), (lx + 0.3, -6.9, 0), tc, 0.3, 2.6, rz=0)
            face("E", "smile")
            u = smooth(tc / (dur * 0.5))
            look2((lx + 0.8, -1.6, 0.18), (lx + 0.1, -5.5, 0.9), 19, roll=7 + whip(tc, 20))
    elif name == "step":
        # 루키 투구, 7·10 핀이 남음 → 어프로치에서 내려가고 앤볼이 올라선다
        lx = cx[1]
        c, tc = cut(t, [dur * 0.45])
        if c == 0:
            reset(E, (cx[2], -5.6, 0))
            hold_pose(E)
            ball_at_chest(E, BALL["E"])
            after = throw("K", lx, t + TA * REL_U + TRAVEL - 0.5, 0.0, standing=(6, 9))
            look2((lx + 0.5, L - 5.0, 0.55), (lx, L - 0.7, 0.3), 70, roll=5, focus=4.3, fstop=2.4)
            if after > 0.8:
                face("K", "nervous")
        else:
            pins_pose(lx, 5.0, standing=(6, 9))
            face("K", "nervous")
            walk(K, (lx, -1.0, 0), (lx - 0.4, -6.8, 0), tc, 0.0, 2.6, rz=0)
            walk(E, (cx[2], -5.6, 0), (cx[2], Y0, 0), tc, 1.0, 2.4, carry=BALL["E"])
            u = smooth(tc / (dur * 0.55))
            look2((cx[1] + 1.0 - 0.4 * u, -10.4 + 0.8 * u, 2.2 + 2.2 * u), (cx[1] + 0.9, -3.4, 0.5), 24, roll=-4 + whip(tc, -14))
    elif name == "cheer":
        # 볼링장: 아이 스트라이크 → 내 레인 경계선 안에서 세리머니
        lx = 0
        c, tc = cut(t, [1.25])
        reset(V, (2, Y0, 0))
        hold_pose(V)
        ball_at_chest(V, BALL["V"])
        face("V", "happy")
        if c == 0:
            pins_pose(lx, tc - 0.45)
            b = BALL["D"]
            s = min(1.0, 0.7 + tc * 0.3 / 0.45)
            b.location = path(s, lx + 0.25, lx) if tc < 0.6 else HIDE
            b.rotation_euler = (-(s * L) / BR, 0, 0)
            look2((lx - 1.15, L - 2.4, 0.3), (lx + 0.1, L - 0.6, 0.3), 28, roll=-9)
        else:
            pins_pose(lx, 3.0)
            reset(D, (lx, -2.6, 0), math.pi)
            face("D", "wow")
            ph = tc * 2 * math.pi / 0.62
            D["root"].location.z = 0.3 * abs(math.sin(ph / 2))
            D["root"].rotation_euler.z = math.pi + R(10) * math.sin(ph / 2)
            D["shL"].rotation_euler = (0, R(-160), 0)
            D["shR"].rotation_euler = (0, R(160), 0)
            for i, k in enumerate((-1, 1)):
                EDGE[i].location = (lx + k * 0.74, -2.6, 0.012)
                EDGE[i].scale = (1, ease_out(tc / 0.4), 1)
            u = smooth((tc) / max(dur - 1.25, 0.1))
            look2((lx + 0.2 + 1.2 * u, -0.2 - 0.6 * u, 0.3 + 3.2 * u), (lx + 0.6 * u, -2.7, 0.7 - 0.4 * u), 20, roll=whip(tc, 18))
    else:  # summary: 코치와 앤볼, 양옆 보기
        reset(E, (0, Y0, 0))
        hold_pose(E)
        ball_at_chest(E, BALL["E"])
        E["head"].rotation_euler.z = R(40) * math.sin(t * 1.6)
        face("E", "focus")
        reset(C, (-1.0, -4.3, 0), R(-150))
        C["shL"].rotation_euler = (R(-80), 0, R(-20))
        face("C", "happy")
        reset(V, (2, -5.8, 0))
        k2 = smooth(t / 3.5)
        look2((1.9 - 0.3 * k2, -1.4 - 0.4 * k2, 2.6 - 1.4 * k2), (-0.3, -4.4, 0.9), 24)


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
