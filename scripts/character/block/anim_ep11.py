"""EP.11 엉덩관절 좌우 근력 차이와 다리 부상 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep11.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100)
환경변수: RW, RH (해상도), SPP (샘플 수)
무대: 어프로치 위(y -1.4), 캐릭터는 레인을 등지고 선다(배경에 레인·핀).
샷: hook(붕대 감은 다리 바닥 접사 → 망원으로 좌우 기둥 공개)
    groups(세 선수 앞을 바닥 높이로 옆 트래킹 → 크레인 업)
    measure(근력계 화면 접사 → 망원 옆모습, 다리 뒤로 밀기 → 발에서 머리로 틸트 업)
    same(좌우 기둥 6개 바닥 낮은 원호 → 기둥 꼭대기 높이 망원, 수평 비교)
    hipext(망원 옆모습 두 선수 → 바닥 광각 올려다보기, 차이 기둥 상승)
    hiprot(높은 부감 회전, 바닥에 빛 호 → 기둥 돌리 줌)
    meaning(전경 기둥 흐림 → 선수 초점 이동, 한 발 버티기 → 등 뒤 낮은 푸시 인)
    summary(한 발 들기 운동, 크레인 다운)
"""
import json
import math
import os
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402

R = math.radians
FPS = 24
tl = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], round(s["start"] * FPS), round(s["end"] * FPS)) for s in tl["shots"]]

bpy.ops.wm.read_factory_settings(use_empty=True)
xs = W.alley(5)
for x in xs:
    W.pin_set(x, f"p{x}")
HIDE = (0, 0, -6)
Y = -1.4                      # 무대 줄
TEAL = (60, 190, 150)
PURPLE = (150, 120, 230)
RED = (255, 80, 70)
CYAN = (0, 175, 200)

# ---------------- 캐릭터 ----------------
A = W.character((0, Y, 0), 0, "smile")                                   # 앤볼 (다친 적 없는 선수 역)
U = W.character((-1.3, Y, 0), 0, "smile", shirt=TEAL, hair="spike")      # 팔 다친 선수
G = W.character((1.3, Y, 0), 0, "smile", shirt=PURPLE, hair="bob")       # 다리 다친 선수
W.box((0, 0, -0.2), (0.15, 0.15, 0.09), W.WHITE, 0.01, P=U["shR"])      # 팔 붕대
W.box((0, 0, -0.165), (0.18, 0.2, 0.08), W.WHITE, 0.01, P=G["legL"])    # 다리 붕대
W.box((0, 0.0, -0.165), (0.185, 0.205, 0.02), (235, 120, 110), 0.003, P=G["legL"])
FACE = {"A": "smile", "U": "smile", "G": "smile"}
CH = {"A": A, "U": U, "G": G}

# 받침대 (groups)
PADS = [W.box((x, Y, 0.03), (0.95, 0.95, 0.06), c, 0.02) for x, c in ((-1.3, TEAL), (0, (255, 114, 0)), (1.3, PURPLE))]


def pillar(rgb, emit=0.6):
    o = W.box(HIDE, (0.24, 0.24, 1.0), rgb, 0.01, emit=emit)
    return o


def set_pillar(o, x, y, h):
    h = max(h, 0.001)
    o.scale = (1, 1, h)
    o.location = (x, y, h / 2)


# 좌우 기둥 (hook, same): 캐릭터마다 왼쪽·오른쪽 한 쌍
PAIRS = {k: (pillar((255, 180, 90)), pillar((255, 180, 90))) for k in "AUG"}
# 차이 기둥 (hipext, hiprot): 다리 다친 선수(빨강) vs 다친 적 없는 선수(청록)
DIFF_G = pillar(RED, 1.2)
DIFF_A = pillar(CYAN, 1.2)

# 근력계 (measure): 기둥 + 패드 + 화면
MX, MY = 0.0, Y + 0.62
MACH = []
MACH.append(W.box((MX + 0.42, MY + 0.15, 0.55), (0.1, 0.1, 1.1), (110, 112, 124), 0.01))
MACH.append(W.box((MX + 0.42, MY + 0.15, 0.03), (0.5, 0.5, 0.06), (60, 62, 74), 0.01))
MACH.append(W.box((MX + 0.22, MY + 0.05, 0.32), (0.36, 0.08, 0.08), (110, 112, 124), 0.01))
MACH.append(W.box((MX + 0.11, MY - 0.02, 0.32), (0.2, 0.12, 0.16), (40, 40, 46), 0.03))      # 패드
MACH.append(W.box((MX + 0.42, MY + 0.15, 1.18), (0.42, 0.12, 0.3), (40, 42, 52), 0.02))        # 화면 틀
MACH.append(W.box((MX + 0.42, MY + 0.088, 1.18), (0.38, 0.01, 0.26), (10, 30, 30), 0.0, emit=0.4))
SCR_L = W.box(HIDE, (0.1, 0.012, 1.0), (90, 255, 150), 0.0, emit=5.0)
SCR_R = W.box(HIDE, (0.1, 0.012, 1.0), (90, 255, 150), 0.0, emit=5.0)
MACH_P = [o.location.copy() for o in MACH]


def machine(on):
    for o, p in zip(MACH, MACH_P):
        o.location = p if on else HIDE


# 바닥 빛 호 (hiprot)
ARC_G = [W.box(HIDE, (0.05, 0.12, 0.006), RED, 0, emit=4.0) for _ in range(24)]
ARC_A = [W.box(HIDE, (0.05, 0.12, 0.006), CYAN, 0, emit=4.0) for _ in range(24)]

# 균형 판 (meaning)
BOARD = W.empty("board", HIDE)
W.box((0, 0, 0.05), (0.75, 0.42, 0.05), (230, 200, 150), 0.01, P=BOARD)
W.box((0, 0, 0.0), (0.12, 0.38, 0.1), (90, 92, 104), 0.01, P=BOARD)

# 매트 (summary)
MAT = W.box(HIDE, (0.8, 1.7, 0.03), (60, 130, 255), 0.01)

W.lights_world()
cam = W.camera()
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))


def look2(loc, target, lens, roll=0.0, focus=None, fstop=None):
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


def face(key, kind):
    if FACE[key] != kind:
        W.set_face(CH[key], kind)
        FACE[key] = kind


def reset(J, loc, rz=0.0):
    J["root"].location = loc
    J["root"].rotation_euler = (0, 0, rz)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)


def breathe(J, t, sp=2.5):
    J["root"].location.z += 0.012 * abs(math.sin(t * sp))
    J["head"].rotation_euler = (0.04 * math.sin(t * 1.3), 0, 0.1 * math.sin(t * 0.9))


def kick_back(J, t, period=1.8, amp=40, phase=0.0, side="alt"):
    """엉덩관절 신전: 다리를 뒤로 민다(왼·오 번갈아). 반환: 지금 미는 다리"""
    n = int((t + phase) // period)
    u = ((t + phase) % period) / period
    k = math.sin(math.pi * min(1.0, u / 0.8)) if u < 0.8 else 0.0
    leg = ("legL" if n % 2 == 0 else "legR") if side == "alt" else side
    J[leg].rotation_euler.x = R(amp) * k
    J["hips"].rotation_euler.x = R(-12) * k
    J["shL"].rotation_euler = (R(-25) * k, 0, R(-20) * k)
    J["shR"].rotation_euler = (R(-25) * k, 0, R(20) * k)
    return leg, k


def rotate_out(J, t, period=1.6, amp=45, phase=0.0):
    """엉덩관절 외회전: 한 발을 들고 바깥으로 돌린다(왼·오 번갈아)"""
    n = int((t + phase) // period)
    u = ((t + phase) % period) / period
    k = math.sin(math.pi * min(1.0, u / 0.85)) if u < 0.85 else 0.0
    if n % 2 == 0:
        J["legL"].rotation_euler = (R(-22) * k, 0, R(amp) * k)
    else:
        J["legR"].rotation_euler = (R(-22) * k, 0, R(-amp) * k)
    J["shL"].rotation_euler = (0, R(-30) * k, 0)
    J["shR"].rotation_euler = (0, R(30) * k, 0)
    return n % 2, k


def arc(segs, cx, cy, r, a0, a1, prog):
    n = len(segs)
    for i, s in enumerate(segs):
        u = i / (n - 1)
        if u > prog:
            s.location = HIDE
            continue
        a = a0 + (a1 - a0) * u
        s.location = (cx + r * math.sin(a), cy - r * math.cos(a), 0.012)
        s.rotation_euler = (0, 0, a + math.pi / 2)


# 차이 기둥 높이: 1% = 0.1m (15.0% → 1.5m)
HX_G, HX_A = 15.0, 7.5
HR_G, HR_A = 19.1, 6.0
SCALE = 0.1


def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    reset(A, (0, Y, 0))
    reset(U, (-1.3, Y, 0))
    reset(G, (1.3, Y, 0))
    for k in "AUG":
        face(k, "smile")
        for p in PAIRS[k]:
            p.location = HIDE
    for o in (DIFF_G, DIFF_A, SCR_L, SCR_R, MAT) + tuple(ARC_G + ARC_A):
        o.location = HIDE
    for i, p in enumerate(PADS):
        p.location = HIDE
    machine(False)
    BOARD.location = HIDE
    BOARD.rotation_euler = (0, 0, 0)
    cam.rotation_mode = "QUATERNION"

    if name == "hook":
        # 다리 다친 선수 혼자, 좌우 기둥이 다르게 솟는다
        U["root"].location.z = -6
        A["root"].location.z = -6
        reset(G, (0, Y, 0))
        breathe(G, t)
        face("G", "nervous")
        G["head"].rotation_euler.z = R(25) * math.sin(t * 1.1)
        c, tc = cut(t, [2.6])
        hl = 1.6 * ease_out((t - 2.7) / 1.4)
        hr = 1.6 * (1 - 0.15) * ease_out((t - 3.0) / 1.4)   # 시각용 (차이 15%)
        set_pillar(PAIRS["G"][0], 0.5, Y + 0.35, hl)
        set_pillar(PAIRS["G"][1], -0.5, Y + 0.35, hr)
        if c == 0:   # 붕대 감은 다리, 바닥 접사
            look2((0.55 - 0.08 * tc, Y - 0.75 + 0.1 * tc, 0.07), (0.12, Y, 0.14), 20, roll=-9, focus=0.75, fstop=2.0)
        else:        # 망원으로 확 빠지며 좌우 기둥 공개
            k = ease_out(tc / 0.5)
            look2(lerpv((0.4, Y - 1.2, 0.3), (0.0, Y - 3.7, 0.95), k), (0, Y + 0.2, 0.9), 24 + (42 - 24) * k,
                  roll=whip(tc, 14, 0.35), focus=3.7 * k + 1.2 * (1 - k), fstop=4)
    elif name == "groups":
        for i, p in enumerate(PADS):
            p.location = ((-1.3, 0, 1.3)[i], Y, 0.03)
        for J, ph in ((U, 0), (A, 0.7), (G, 1.4)):
            J["root"].location.z = 0.06
            breathe(J, t + ph)
        U["shR"].rotation_euler = (R(-60), 0, R(10))       # 붕대 감은 팔을 살짝 든다
        G["legL"].rotation_euler = (R(-20) * (0.5 + 0.5 * math.sin(t * 3)), 0, 0)
        c, tc = cut(t, [dur * 0.48])
        if c == 0:   # 바닥 높이 옆 트래킹
            x = -2.2 + 3.2 * smooth(tc / (dur * 0.48))
            look2((x, Y - 1.5, 0.32), (x + 0.5, Y, 0.75), 22, roll=7)
        else:        # 크레인 업
            k = smooth(tc / (dur * 0.52))
            look2((0.0, Y - 3.8 + 0.3 * k, 0.6 + 2.6 * k), (0, Y, 0.7), 24, roll=whip(tc, -16))
    elif name == "measure":
        machine(True)
        U["root"].location.z = -6
        G["root"].location.z = -6
        reset(A, (MX, MY - 0.32, 0), 0)                      # 근력계를 등지고 선다(뒤로 밀면 패드)
        face("A", "focus")
        leg, k = kick_back(A, t, 1.8, 24)
        side = 0 if leg == "legL" else 1
        for i, s in enumerate((SCR_L, SCR_R)):
            h = 0.22 * (k if i == side else 0.15)
            s.scale = (1, 1, max(h, 0.01))
            s.location = (MX + 0.42 + (-0.09 if i == 0 else 0.09), MY + 0.08, 1.07 + h / 2)
        c, tc = cut(t, [2.2, dur * 0.72])
        if c == 0:   # 화면 접사
            look2((MX + 1.05, MY - 0.55, 1.35), (MX + 0.42, MY + 0.09, 1.16), 30, roll=6, focus=0.9, fstop=2.0)
        elif c == 1:  # 망원 옆모습
            look2((MX - 5.5, MY - 0.25, 0.6), (MX, MY - 0.2, 0.55), 60, roll=whip(tc, 12), focus=5.5, fstop=3.2)
        else:        # 발에서 머리로 틸트 업
            k = smooth(tc / (dur * 0.28))
            look2((MX - 1.2, MY - 2.0, 0.25 + 0.75 * k), (MX, MY - 0.3, 0.2 + 0.65 * k), 20, roll=-10 + 14 * k)
    elif name == "same":
        for J, ph in ((U, 0), (A, 0.7), (G, 1.4)):
            breathe(J, t + ph)
        hs = {"U": (1.20, 1.15), "A": (1.22, 1.17), "G": (1.18, 1.13)}   # 시각용 (비슷함)
        for key, x0 in (("U", -1.3), ("A", 0), ("G", 1.3)):
            for j, p in enumerate(PAIRS[key]):
                h = hs[key][j] * ease_out((t - 0.3 - 0.15 * j) / 1.2)
                set_pillar(p, x0 + (0.42 if j == 0 else -0.42), Y - 0.3, h)
        face("A", "happy")
        c, tc = cut(t, [dur * 0.55])
        if c == 0:   # 바닥 낮은 원호
            a = R(-35) + R(55) * smooth(tc / (dur * 0.55))
            look2((3.4 * math.sin(a), Y - 3.4 * math.cos(a), 0.2), (0, Y + 0.2, 0.75), 18, roll=8)
        else:        # 기둥 꼭대기 높이에서 옆으로 길게 본 망원: 높이가 나란하다
            look2((-2.7, Y - 2.4, 1.3), (0.5, Y - 0.35, 1.1), 32, roll=whip(tc, 10), focus=5.6, fstop=4)
    elif name == "hipext":
        U["root"].location.z = -6
        reset(G, (0, Y, 0), 0)                    # 둘 다 앞(-y)을 보고, 카메라는 옆(+x)에서
        reset(A, (0, Y - 1.1, 0), 0)
        face("G", "nervous")
        kick_back(G, t, 1.7, 38)
        kick_back(A, t, 1.7, 38, phase=0.85)
        set_pillar(DIFF_G, 0.35, Y + 0.75, HX_G * SCALE * ease_out((t - 1.0) / 1.6))
        set_pillar(DIFF_A, 0.35, Y - 0.35, HX_A * SCALE * ease_out((t - 1.3) / 1.6))
        c, tc = cut(t, [dur * 0.42])
        if c == 0:   # 망원 옆모습, 초점이 다리 다친 선수에서 앤볼로
            fk = smooth((tc - 1.2) / 1.0)
            look2((-6.0, Y - 0.2, 0.75), (0.0, Y - 0.2, 0.75), 48, roll=-4,
                  focus=6.0 + 0.1 * fk, fstop=2.0)
        else:        # 바닥 광각 올려다보기: 차이 기둥이 솟는다
            look2((-2.6, Y - 0.2, 0.08), (0.3, Y - 0.2, 1.05), 20, roll=10 + whip(tc, 18))
    elif name == "hiprot":
        U["root"].location.z = -6
        reset(G, (0.65, Y, 0), 0)
        reset(A, (-0.65, Y, 0), 0)
        face("G", "nervous")
        rotate_out(G, t, 1.7, 45)
        rotate_out(A, t, 1.7, 45, phase=0.85)
        prog = ease_out((t - 0.4) / 1.6)
        arc(ARC_G, 0.65, Y, 0.55, R(-40), R(40), prog)
        arc(ARC_A, -0.65, Y, 0.55, R(-40), R(40), prog)
        set_pillar(DIFF_G, 0.65, Y + 0.75, HR_G * SCALE * ease_out((t - 1.0) / 1.6))
        set_pillar(DIFF_A, -0.65, Y + 0.75, HR_A * SCALE * ease_out((t - 1.3) / 1.6))
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 높은 부감, 천천히 돈다
            a = R(-20) + R(40) * smooth(tc / (dur * 0.5))
            look2((3.0 * math.sin(a), Y - 3.0 * math.cos(a), 3.6), (0, Y + 0.2, 0.3), 22, roll=-12)
        else:        # 빨간 기둥에 고정한 돌리 줌
            k = smooth(tc / (dur * 0.5))
            d = 1.6 + 3.2 * k
            dirv = Vector((0.55, -1.0, 0.15)).normalized()
            tgt = Vector((0.65, Y + 0.75, 1.1))
            look2((tgt + dirv * d).to_tuple(), tgt.to_tuple(), min(18 * d / 1.6, 60), focus=d, fstop=2.4)
    elif name == "meaning":
        U["root"].location.z = -6
        reset(A, (-0.85, Y - 0.1, 0), R(-25))
        BOARD.location = (0.55, Y, 0.0)
        wob = math.sin(t * 2.3) * R(6)
        BOARD.rotation_euler = (0, wob, 0)
        reset(G, (0.55, Y, 0.1), 0)
        G["root"].rotation_euler = (0, wob * 1.3, 0)
        G["legR"].rotation_euler = (R(-35), 0, R(-10))       # 한 발 버티기
        G["shL"].rotation_euler = (0, R(-80), 0)
        G["shR"].rotation_euler = (0, R(80), 0)
        face("G", "focus")
        face("A", "nervous")
        A["shR"].rotation_euler = (R(-150), 0, R(20))        # 머리 긁적
        A["head"].rotation_euler = (0, R(10) * math.sin(t * 1.4), 0)
        set_pillar(DIFF_G, 1.5, Y + 0.6, HR_G * SCALE)
        set_pillar(DIFF_A, -1.6, Y + 0.6, HR_A * SCALE)
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 전경 기둥(흐림) → 선수로 초점 이동
            fk = smooth((tc - 0.6) / 1.4)
            look2((1.95, Y - 2.4, 1.0), (0.4, Y, 0.85), 45, roll=-8,
                  focus=1.4 + (2.75 - 1.4) * fk, fstop=1.8)
        else:        # 등 뒤 낮은 푸시 인
            k = smooth(tc / (dur * 0.5))
            look2((0.2 + 0.2 * k, Y + 2.8 - 1.2 * k, 0.25), (0.1, Y - 0.4, 0.8), 20, roll=6 * math.sin(tc * 1.5))
    else:  # summary: 한 발 들기 운동 (한쪽씩)
        U["root"].location.z = -6
        G["root"].location.z = -6
        face("A", "happy")
        MAT.location = (0, Y, 0.015)
        reset(A, (0, Y, 0.03), 0)
        n = int(t // 1.6)
        u = (t % 1.6) / 1.6
        k = math.sin(math.pi * u)
        leg = "legL" if n % 2 == 0 else "legR"
        A[leg].rotation_euler.x = R(-55) * k
        A["shL"].rotation_euler = (0, R(-70), 0)
        A["shR"].rotation_euler = (0, R(70), 0)
        k2 = smooth(t / 3.0)
        look2((1.2 - 0.6 * k2, Y - 3.4, 3.2 - 2.2 * k2), (0, Y, 0.7), 24)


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
