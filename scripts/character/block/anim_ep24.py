"""EP.24 스페어 직전 마지막 시선 (Chia et al. 2017, 콰이어트 아이) 릴스 애니메이션. 샷 타이밍은 timeline.json(초)을 따른다.
사용법: python anim_ep24.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)
장소: 볼링장 world.alley() 기본(하얀 톤·레인 30개, 레인 x=0) · 연구실 sets.lab(90) · 코스믹 sets.cosmic(-70)
등장인물: 앤볼(enbowl) · 프로(pro, 국가대표 역, 2명) · 루키(rookie, 초보 역) · 연구원(researcher)
시선 표현: 눈에서 나가는 빛줄기 + 끝점 + 머무는 동안 차오르는 고리(코드로 만든 그림, 원문 그림 아님)
샷: hook(바닥 광각 뒤: 앤볼 시선이 이리저리 → 얼굴 망원 → 옆 레인 프로 시선 고정, 고리가 참)
    study(연구실 높은 광각: 시선 추적 장치 쓴 프로·루키 → 장치 접사 망원)
    task(핀 덱 낮은 망원: 1번 핀 하나 → 옆에서 10번 핀으로 굴러가는 볼)
    define(옆 망원: 프로 시선이 화살표에 고정, 고리 → 팔이 앞으로 나가며 시선 꺼짐)
    result(연구실 바닥 광각: 빛 막대 두 개가 올라옴 → 수직 부감)
    none(코스믹: 루키 시선이 흩어짐 → 120개 점 중 11개 빨강 수직 부감)
    caveat(연구실: 빨간 11개를 빼자 루키 막대가 올라와 비슷해짐, 망원 → 돌리 줌)
    indiv(코스믹: 프로 두 명 같은 길이 시선 → 머리 위 10칸 표시 6/10 · 10/10 망원)
    interp(연구실: 세 사람 시선 길이가 제각각 수직 부감 → 연구원 망원)
    limit(홀로그램 테이블 위 작은 사람 6+6 크레인 → 낮은 각)
    tip(볼링장: 앤볼이 화살표 한 곳에 시선 고정 → 수직 부감 → 10번 핀 망원)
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
LX2 = 2.0                     # 옆 레인
xs = W.alley()
PINS = W.pin_set(LX, "m")
PINS2 = W.pin_set(LX2, "n")
P0 = {p.name: p.location.copy() for p in PINS + PINS2}
LABX, CX = 90.0, -70.0
LAB = S.lab(LABX)
COS = S.cosmic(CX)
CL = COS["lanes"]             # [-72, -70, -68]
CPINS = {x: W.pin_set(x, f"c{i}") for i, x in enumerate(CL)}
for ps in CPINS.values():
    for p in ps:
        P0[p.name] = p.location.copy()
LAB_CEIL = [o for o in bpy.data.objects if o.type in ("MESH", "LIGHT") and o.location.z > 3.3 and abs(o.location.x - LABX) < 7]
LAB_L = {o: o.data.energy for o in bpy.data.objects if o.type == "LIGHT" and abs(o.location.x - LABX) < 7}
ARROW_Y = 4.6                 # 스팟 화살표 (가운데 화살표 y)

# ---------------- 연구실 홀로그램 테이블 ----------------
TBX, TBY = LABX, 4.3
W.box((TBX, TBY, 0.42), (2.0, 1.0, 0.84), (240, 242, 248), 0.04)
W.box((TBX, TBY, 0.845), (2.02, 1.02, 0.02), (60, 200, 255), 0.005, emit=3.0)
W.box((TBX, TBY, 0.86), (1.8, 0.82, 0.01), (30, 60, 110), 0.0, emit=0.6)


# ---------------- 시선 빛줄기 ----------------
def emit_mat(rgb, s):
    return W.mat(rgb, 0.4, emit=s)


class Beam:
    def __init__(self, rgb, r=0.017):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=1.0, location=HIDE)
        self.line = bpy.context.object
        self.line.data.materials.append(emit_mat(rgb, 12.0))
        self.dot = W.sphere(HIDE, 0.05, rgb, 0.4, 0.0, seg=16)
        self.dot.data.materials[0] = emit_mat(rgb, 10.0)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, location=HIDE)
        self.ring = bpy.context.object
        self.ring.data.materials.append(emit_mat(rgb, 9.0))
        self.hide()

    def hide(self):
        for o in (self.line, self.dot, self.ring):
            o.location = HIDE
            o.scale = (1, 1, 1)

    def set(self, a, b, ring=0.0, ring_r=0.16, show_line=True):
        a, b = Vector(a), Vector(b)
        d = b - a
        if show_line and d.length > 1e-3:
            self.line.location = (a + b) / 2
            self.line.rotation_mode = "QUATERNION"
            self.line.rotation_quaternion = d.to_track_quat("Z", "Y")
            self.line.scale = (1, 1, d.length)
        else:
            self.line.location = HIDE
        self.dot.location = b
        if ring > 0.01:
            self.ring.location = b + Vector((0, 0, 0.004))
            self.ring.rotation_euler = (0, 0, 0)
            k = ring_r * (0.25 + 0.75 * ring)
            self.ring.scale = (k, k, k * 0.35)
        else:
            self.ring.location = HIDE


BEAM_E = Beam((90, 220, 255))      # 앤볼
BEAM_P = Beam((255, 214, 60))      # 프로 (국가대표)
BEAM_P2 = Beam((255, 214, 60))
BEAM_K = Beam((255, 120, 200))     # 루키 (초보)
BEAMS = (BEAM_E, BEAM_P, BEAM_P2, BEAM_K)

# ---------------- 등장인물 ----------------
CH = {
    "E": S.person("enbowl", HIDE, math.pi, "smile"),
    "P": S.person("pro", HIDE, math.pi, "focus"),
    "P2": S.person("pro", HIDE, math.pi, "focus"),
    "K": S.person("rookie", HIDE, math.pi, "smile"),
    "Rs": S.person("researcher", HIDE, 0, "smile"),
}
FACE = {k: None for k in CH}


def tracker(J):
    """머리에 쓰는 시선 추적 장치: 눈 위 검은 테 + 앞 카메라(빨간 불) + 옆 끈"""
    hz = J["hz"]
    W.box((0, -0.305, hz + 0.1), (0.6, 0.03, 0.05), (26, 28, 34), 0.008, P=J["head"])
    W.box((0, -0.33, hz + 0.1), (0.07, 0.05, 0.05), (40, 42, 50), 0.01, P=J["head"])
    W.box((0, -0.36, hz + 0.1), (0.03, 0.01, 0.03), (255, 50, 50), 0.0, P=J["head"], emit=8)
    for k in (-1, 1):
        W.box((0.315 * k, 0, hz + 0.1), (0.02, 0.6, 0.04), (26, 28, 34), 0.004, P=J["head"])
    W.box((0, 0.305, hz + 0.1), (0.6, 0.02, 0.04), (26, 28, 34), 0.004, P=J["head"])


for k in ("P", "P2", "K"):
    tracker(CH[k])
BALL_E = W.ball(W.CHAR)
BALL_P = W.ball((40, 60, 160))
BALL_K = W.ball((255, 200, 60))
BALLS = (BALL_E, BALL_P, BALL_K)

# ---------------- 막대(결과) ----------------
BARS = {}
for k, c, x in (("P", (255, 214, 60), LABX - 0.55), ("K", (255, 120, 200), LABX + 0.55)):
    o = W.box((0, 0, 0.5), (0.5, 0.5, 1.0), c, 0.0, emit=2.2)
    bpy.ops.object.transform_apply(location=True)
    o.location = HIDE
    BARS[k] = (o, x)
BAR_K_GHOST = W.box((0, 0, 0.5), (0.52, 0.52, 1.0), (255, 60, 60), 0.0, emit=1.0)
bpy.ops.object.transform_apply(location=True)
BAR_K_GHOST.location = HIDE
VAL = {"P": 0.196, "K": 0.165, "K2": 0.183}   # 1번 핀 조건 평균(초). K2: 시선 없던 공을 뺀 값
BAR_SCALE = 7.5

# ---------------- 120개 점 (초보가 던진 공) ----------------
GRID = []
random.seed(24)
red_ids = set(random.sample(range(120), 11))
for i in range(120):
    r_, c_ = divmod(i, 12)
    x = CX - 1.65 + c_ * 0.3
    y = -3.2 - r_ * 0.3
    red = i in red_ids
    o = W.sphere(HIDE, 0.09, (255, 60, 60) if red else (120, 200, 255), 0.4, 0.0, seg=12)
    o.data.materials[0] = emit_mat((255, 60, 60) if red else (120, 200, 255), 6.0 if red else 2.0)
    GRID.append((o, Vector((x, y, 0.1)), red))

# ---------------- 성공 표시 10칸 × 2 ----------------
MARK = {}
for key, hits in (("A", 6), ("B", 10)):
    row = []
    for i in range(10):
        ok = (i % 5 != 2) and (i % 5 != 4) if hits == 6 else True   # 6/10: 10칸 중 4칸 회색
        o = W.box(HIDE, (0.12, 0.04, 0.12), (60, 224, 122) if ok else (90, 92, 104), 0.01,
                  emit=5.0 if ok else 0.0)
        row.append((o, ok))
    MARK[key] = row
assert sum(ok for _, ok in MARK["A"]) == 6

# ---------------- 작은 사람 6+6 (홀로그램 테이블) ----------------
MINI = []
for i in range(12):
    role = "pro" if i < 6 else "rookie"
    J = S.person(role, HIDE, 0, "smile", scale=0.2)
    MINI.append(J)

W.lights_world()
for o in bpy.data.objects:          # 볼링장 노출 낮추기 (하얀 톤은 그대로)
    if o.type == "LIGHT" and o.data.type == "SUN":
        o.data.energy = 1.5
    elif o.type == "LIGHT" and o.name.startswith("a") and o.data.type == "AREA":
        o.data.energy *= 0.8
sc_world = bpy.context.scene.world
sc_world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.36
ld = bpy.data.lights.new("cosfill", "AREA"); ld.size = 6; ld.energy = 900; ld.color = (0.85, 0.8, 1.0)
COSFILL = bpy.data.objects.new("cosfill", ld); COSFILL.location = (CX, -4.0, 3.9); W.coll().objects.link(COSFILL)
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


def aim_head(J, target, amt=1.0):
    """고개를 목표 쪽으로 숙인다(앞뒤만)."""
    bpy.context.view_layer.update()
    e = eye(J)
    d = Vector(target) - e
    horiz = math.hypot(d.x, d.y)
    pitch = math.atan2(-d.z, max(horiz, 1e-3))
    J["head"].rotation_euler.x = max(R(-5), min(R(40), pitch * 0.7 * amt))


def dart(t, center, spread, seed, hop=0.33):
    """시선이 한 곳에 머물지 않고 이리저리: hop 초마다 새 점으로 휙"""
    i = int(t / hop)
    k = smooth((t - i * hop) / 0.09)
    rnd = random.Random(seed * 1000 + i)
    rnd2 = random.Random(seed * 1000 + i + 1)
    a = Vector((center[0] + rnd.uniform(-spread[0], spread[0]), center[1] + rnd.uniform(-spread[1], spread[1]), center[2]))
    b = Vector((center[0] + rnd2.uniform(-spread[0], spread[0]), center[1] + rnd2.uniform(-spread[1], spread[1]), center[2]))
    return a.lerp(b, k)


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


def path(s, x0, tx, ty, out=0.3):
    a = Vector((x0, 0.2, BR))
    m = Vector((tx + out, L * 0.55, BR))
    b = Vector((tx, ty, BR))
    return (1 - s) ** 2 * a + 2 * (1 - s) * s * m + s * s * b


def pins_reset():
    for p in PINS + PINS2 + [q for ps in CPINS.values() for q in ps]:
        p.rotation_mode = "QUATERNION"
        p.location = P0[p.name].copy()
        p.rotation_quaternion = Quaternion()


def only_pin(pins, idx):
    """한 개만 남기고 나머지는 치운다 (idx 0 = 1번 핀, 9 = 10번 핀)"""
    for i, p in enumerate(pins):
        if i != idx:
            p.location = HIDE


def knock(p, t_after, dirx=0.4):
    if t_after <= 0:
        return
    k = smooth(t_after / 0.35)
    d = Vector((dirx, 1, 0)).normalized()
    base = P0[p.name]
    p.rotation_mode = "QUATERNION"
    p.rotation_quaternion = Quaternion(Vector((0, 0, 1)).cross(d).normalized(), math.pi / 2 * k)
    p.location = base + d * 0.45 * k + Vector((0, 0, 0.06 * math.sin(math.pi * k)))


def throw_at(J, b, t, t0, x, pin, hit=True):
    """한 핀을 노리는 투구. 반환: 맞은 뒤 지난 시간(빗나가면 -9)"""
    u = (t - t0) / TA
    if u < 0:
        reset(J, (x, Y0, 0)); hold_pose(J); ball_at_chest(J, b)
        return -99
    approach(J, x, min(u, 1.0))
    t_rel = t0 + TA * REL_U
    if t < t_rel:
        b.location = hand_pos(J)
        return -99
    s = (t - t_rel) / TRAVEL
    tx = P0[pin.name].x + (0 if hit else 0.45)
    ty = P0[pin.name].y - 0.05
    if s <= 1:
        b.location = path(s, x + 0.25, tx, ty)
        b.rotation_euler = (-(s * L) / BR, 0, 0)
    else:
        b.location = HIDE
    after = t - t_rel - TRAVEL
    if hit:
        knock(pin, after, 0.6 if pin.location.x > x else -0.6)
    return after


def stance(J, x, y=-3.2, rz=math.pi):
    reset(J, (x, y, 0), rz)
    hold_pose(J)


def lab_dim(k):
    for o, e in LAB_L.items():
        o.data.energy = e * k


def lab_ceiling(on):
    for o in LAB_CEIL:
        o.hide_render = not on


def bar(key, h_val, x=None, y=2.4):
    o, bx = BARS[key]
    o.location = (x if x is not None else bx, y, 0.02)
    o.scale = (1, 1, max(0.001, h_val * BAR_SCALE))


def top_down(loc, lens, roll=0.0):
    """바로 아래를 내려다본다. 화면 위쪽 = +y(핀 쪽)."""
    cam.location = loc
    cam.data.lens = lens
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = Quaternion((0, 0, 1), R(roll))
    cam.data.dof.use_dof = False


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
    for bm in BEAMS:
        bm.hide()
    for o, _ in BARS.values():
        o.location = HIDE
    BAR_K_GHOST.location = HIDE
    for o, _, _ in GRID:
        o.location = HIDE
    for row in MARK.values():
        for o, _ in row:
            o.location = HIDE
    for J in MINI:
        J["root"].location = HIDE
    lab_dim(1.0)
    lab_ceiling(True)
    pins_reset()
    cam.rotation_mode = "QUATERNION"
    cam.data.dof.use_dof = False
    E, P, P2, K, Rs = CH["E"], CH["P"], CH["P2"], CH["K"], CH["Rs"]

    if name == "hook":
        only_pin(PINS, 9)
        only_pin(PINS2, 9)
        c, tc = cut(t, [dur * 0.36, dur * 0.62])
        stance(E, LX + 0.35); face("E", "nervous" if c else "focus")
        stance(P, LX2 + 0.35); face("P", "focus")
        tgt_e = dart(t, (LX, 9.0, 0.0), (0.45, 7.5), 3, hop=0.3)
        aim_head(E, tgt_e)
        BEAM_E.set(eye(E), tgt_e)
        lock = Vector((LX2 - 0.1, ARROW_Y, 0.003))
        aim_head(P, lock)
        kring = smooth((t - dur * 0.62) / (dur * 0.3))
        BEAM_P.set(eye(P), lock, ring=kring if c == 2 else 0.6)
        if c == 0:   # 뒤 바닥 광각: 이리저리 흩어지는 앤볼 시선
            kk = smooth(tc / (dur * 0.36))
            look2((LX + 0.9, -5.6 + 0.4 * kk, 0.35), (LX + 0.6, 4.0, 1.0 + 0.2 * kk), 18, roll=-7 + 3 * kk)
        elif c == 1:  # 얼굴 망원 (레인 쪽에서)
            e = eye(E)
            look2((e.x - 0.5, e.y + 3.8, e.z + 0.25), (e.x, e.y, e.z - 0.05), 85, roll=4 + whip(tc, 12), focus=3.85, fstop=2.2)
        else:        # 옆 레인 프로: 한 곳에 고정, 고리가 참
            u = smooth(tc / (dur * 0.38))
            look2((LX2 + 0.9, -5.6 + 0.4 * u, 3.0 - 0.3 * u), (LX2 - 0.1, 2.2, 0.0), 24, roll=-6 + whip(tc, -18))
    elif name == "study":
        stance(P, LABX - 0.55, 2.4, R(15)); face("P", "smile")
        stance(K, LABX + 0.55, 2.4, R(-15)); face("K", "smile")
        reset(Rs, (LABX - 3.4, 3.5, 0), R(150)); face("Rs", "focus")
        Rs["shR"].rotation_euler = (R(-60), 0, 0)
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 높은 광각 돌리
            u = smooth(tc / (dur * 0.5))
            look2((LABX + 2.4 - 1.2 * u, -2.6 + 0.8 * u, 3.6 - 0.6 * u), (LABX - 0.4, 2.8, 0.9), 20, roll=5 - 4 * u)
        else:        # 장치 접사 망원 (루키 얼굴의 빨간 불)
            K["head"].rotation_euler.z = R(10) * math.sin(tc * 2)
            e = eye(K)
            look2((e.x - 0.5, e.y - 3.4, e.z + 0.1), (e.x, e.y, e.z - 0.25), 55, roll=-4 + whip(tc, -14), focus=3.4, fstop=2.4)
    elif name == "task":
        c, tc = cut(t, [dur * 0.45])
        if c == 0:   # 1번 핀 하나: 핀 덱 낮은 망원
            only_pin(PINS, 0)
            stance(K, LX + 0.1, -3.0); face("K", "focus")
            p = P0[PINS[0].name]
            u = smooth(tc / (dur * 0.45))
            look2((p.x + 0.25, p.y - 2.6 + 0.6 * u, 0.32), (p.x, p.y, 0.2), 60, roll=3, focus=2.4 - 0.6 * u, fstop=2.4)
        else:        # 10번 핀으로 굴러가는 볼 (옆 낮은 광각)
            only_pin(PINS, 9)
            pin = PINS[9]
            throw_at(P, BALL_P, tc, 0.0, LX - 0.3, pin)
            face("P", "focus")
            bl = BALL_P.location
            fy = max(-1.0, bl.y) if bl.z > -1 else P0[pin.name].y
            fy = min(fy, P0[pin.name].y - 0.6)
            look2((LX + 1.6, fy - 1.8, 0.45), (LX + 0.1, fy + 2.4, 0.2), 20, roll=-9 + whip(tc, 18))
    elif name == "define":
        only_pin(PINS, 9)
        lock = Vector((LX - 0.15, ARROW_Y, 0.003))
        swing = 0.68 * dur          # 이 시각에 팔이 앞으로 나간다
        if t < swing:
            stance(P, LX + 0.1, Y0)
            kring = smooth((t - 0.4) / (swing - 0.6))
            aim_head(P, lock)
            BEAM_P.set(eye(P), lock, ring=kring)
        else:
            u = (t - swing) / TA * 0.45
            approach(P, LX + 0.1, min(u, 0.45))
            fade = 1 - smooth((t - swing) / 0.25)
            if fade > 0.05:
                BEAM_P.set(eye(P), lock, ring=fade)
        face("P", "focus")
        c, tc = cut(t, [dur * 0.5])
        e = eye(P) if P["root"].location.z > -5 else Vector((LX, Y0, 1.3))
        if c == 0:   # 옆 망원 (프로 얼굴 ~ 빛줄기)
            look2((LX + 2.4, Y0 + 1.3, 1.2), (LX + 0.1, Y0 + 0.55, 0.95), 35, roll=2, focus=2.4, fstop=3.0)
        else:        # 머리 뒤 넘겨다보기 (빛줄기가 화살표에 꽂힘)
            look2((LX + 0.5, Y0 - 0.45, 2.0), (LX - 0.1, ARROW_Y - 1.4, 0.0), 30, roll=-5 + whip(tc, 14))
    elif name == "result":
        k = ease_out((t - 0.3) / 1.6)
        bar("P", VAL["P"] * k)
        bar("K", VAL["K"] * k)
        stance(P, LABX - 1.35, 2.2, R(20)); face("P", "happy" if k > 0.9 else "focus")
        stance(K, LABX + 1.35, 2.2, R(-20)); face("K", "smile")
        c, tc = cut(t, [dur * 0.55])
        if c == 0:   # 바닥 광각: 막대가 올라옴
            u = smooth(tc / (dur * 0.55))
            look2((LABX + 0.3, -1.0 + 0.3 * u, 0.25), (LABX, 2.4, 1.25), 18, roll=-6 + 3 * u)
        else:        # 수직 부감
            lab_ceiling(False)
            look2((LABX + 0.05, 2.39, 6.4 - 0.4 * smooth(tc / 1.5)), (LABX, 2.4, 0.0), 30, roll=whip(tc, 20))
    elif name == "none":
        c, tc = cut(t, [dur * 0.45])
        x = CL[1]
        if c == 0:   # 코스믹: 루키 시선이 흩어짐
            only_pin(CPINS[x], 9)
            stance(K, x + 0.3, -3.2); face("K", "nervous")
            tgt = dart(t, (x, 9.0, 0.0), (0.5, 8.0), 7, hop=0.22)
            aim_head(K, tgt)
            BEAM_K.set(eye(K), tgt)
            u = smooth(tc / (dur * 0.45))
            look2((x - 1.4 + 0.4 * u, -7.4, 2.2), (x + 0.3, 1.5, 0.5), 20, roll=10 - 4 * u)
        else:        # 120개 점, 11개 빨강
            for i, (o, p, red) in enumerate(GRID):
                kk = smooth((tc - 0.02 * (i % 12) - 0.01 * (i // 12)) / 0.3)
                o.location = p + Vector((0, 0, 0.0))
                s_ = max(0.001, kk) * (1.25 if red and tc > 0.9 else 1.0)
                o.scale = (s_, s_, s_)
            look2((CX + 0.0, -4.55, 3.95 - 0.2 * smooth(tc / 2)), (CX + 0.0, -4.54, 0.0), 22, roll=whip(tc, -20))
    elif name == "caveat":
        kk = smooth((t - dur * 0.25) / (dur * 0.45))
        bar("P", VAL["P"])
        bar("K", VAL["K"] + (VAL["K2"] - VAL["K"]) * kk)
        stance(K, LABX + 1.35, 2.2, R(-20)); face("K", "wow" if kk > 0.5 else "smile")
        stance(P, LABX - 1.35, 2.2, R(20)); face("P", "nervous" if kk > 0.6 else "smile")
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 망원 옆
            look2((LABX + 3.9, -0.6, 1.2), (LABX, 2.4, 1.15), 55, roll=-3, focus=4.3, fstop=3.0)
        else:        # 돌리 줌 (다가가며 화각 넓힘)
            u = smooth(tc / (dur * 0.5))
            lens = 60 - 38 * u
            dist = 6.6 * lens / 60
            look2((LABX, 2.4 - dist, 1.25), (LABX, 2.4, 1.2), lens, roll=4 * u)
    elif name == "indiv":
        xa, xb = CL[0], CL[2]
        only_pin(CPINS[xa], 9)
        only_pin(CPINS[xb], 9)
        stance(P, xa + 0.3, -3.2); face("P", "focus")
        stance(P2, xb + 0.3, -3.2); face("P2", "focus")
        la, lb = Vector((xa - 0.1, ARROW_Y, 0.003)), Vector((xb - 0.1, ARROW_Y, 0.003))
        aim_head(P, la); aim_head(P2, lb)
        kr = 0.5 + 0.5 * math.sin(t * 3)
        BEAM_P.set(eye(P), la, ring=kr)
        BEAM_P2.set(eye(P2), lb, ring=kr)
        for key, x in (("A", xa), ("B", xb)):
            for i, (o, ok) in enumerate(MARK[key]):
                kk = smooth((t - 0.4 - 0.12 * i) / 0.2)
                if kk > 0.01:
                    o.location = (x + 0.3 - 0.36 + 0.18 * (i % 5), -3.2, 1.95 - 0.18 * (i // 5))
                    o.scale = (kk, kk, kk)
        c, tc = cut(t, [dur * 0.45])
        if c == 0:   # 뒤 낮은 광각: 두 프로
            u = smooth(tc / (dur * 0.45))
            look2((CX + 0.3, -9.6 + 0.6 * u, 0.7), (CX + 0.3, 0.5, 1.3), 16, roll=-5 + 3 * u)
        else:        # 앞에서: 두 사람 머리 위 10칸
            look2((CX + 0.3, 3.6, 1.7), (CX + 0.3, -3.2, 1.4), 24, roll=whip(tc, 14))
    elif name == "interp":
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 세 사람 시선 길이가 제각각 (수직 부감)
            lab_dim(0.55)
            lab_ceiling(False)
            ppl = ((P, BEAM_P, -1.4, 0.9), (K, BEAM_K, 0.0, 2.2), (E, BEAM_E, 1.4, 1.5))
            for J, bm, dx, reach in ppl:
                reset(J, (LABX + dx, 0.6, 0), math.pi)
                face("P" if J is P else ("K" if J is K else "E"), "focus")
                tgt = Vector((LABX + dx, 0.6 + reach * (0.8 + 0.2 * math.sin(t * 2 + dx)), 0.01))
                aim_head(J, tgt)
                bm.set(eye(J), tgt, ring=0.5 + 0.5 * math.sin(t * 2.5 + dx))
            look2((LABX + 0.02, 1.5, 7.2), (LABX, 1.51, 0.0), 30, roll=90 + whip(tc, -14))
        else:        # 연구원 망원: 고개 갸웃
            reset(Rs, (LABX + 0.8, 5.2, 0), R(-15)); face("Rs", "nervous")
            Rs["head"].rotation_euler.y = R(12) * math.sin(min(tc, 1.4) / 1.4 * math.pi)
            Rs["shR"].rotation_euler = (R(-120), 0, R(-25))
            look2((LABX + 0.4, 0.6, 1.4), (LABX + 0.8, 5.2, 1.2), 75, roll=-3, focus=4.6, fstop=2.4)
    elif name == "limit":
        lab_dim(0.6)
        for i, J in enumerate(MINI):
            row, col = divmod(i, 6)
            reset(J, (TBX - 0.65 + col * 0.26, TBY - 0.18 + row * 0.36, 0.87), R(180) if row else 0)
            J["root"].location.z += 0.02 * abs(math.sin(t * 4 + i))
        reset(Rs, (TBX + 1.6, TBY - 0.6, 0), R(-50)); face("Rs", "focus")
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 크레인 (위에서 내려옴)
            u = smooth(tc / (dur * 0.5))
            look2((TBX - 0.4, TBY - 1.6 - 0.6 * u, 3.6 - 1.4 * u), (TBX, TBY, 0.95), 30, roll=-4 + 4 * u)
        else:        # 테이블 높이 낮은 각
            look2((TBX + 0.9, TBY - 1.5, 0.98), (TBX - 0.1, TBY, 0.98), 40, roll=6 + whip(tc, -16), focus=1.7, fstop=2.0)
    elif name == "tip":
        only_pin(PINS, 9)
        pin = PINS[9]
        lock = Vector((LX - 0.15, ARROW_Y, 0.003))
        c, tc = cut(t, [dur * 0.32, dur * 0.6])
        t_go = dur * 0.42             # 팔이 앞으로 나가는 시각
        if t < t_go:
            stance(E, LX + 0.1, Y0); face("E", "focus")
            aim_head(E, lock)
            BEAM_E.set(eye(E), lock, ring=smooth((t - 0.3) / (t_go - 0.5)))
            BALL_E.location = HIDE
            ball_at_chest(E, BALL_E)
        else:
            after = throw_at(E, BALL_E, t - t_go + TA * 0.0, 0.0, LX + 0.1, pin)
            face("E", "happy" if after > 0.2 else "focus")
            fade = 1 - smooth((t - t_go) / 0.3)
            if fade > 0.05:
                BEAM_E.set(eye(E), lock, ring=fade)
        if c == 0:   # 뒤 낮은 광각
            u = smooth(tc / (dur * 0.32))
            look2((LX + 0.7, Y0 - 1.5 + 0.3 * u, 0.4), (LX - 0.1, ARROW_Y, 0.3), 20, roll=6 - 3 * u)
        elif c == 1:  # 높은 뒤 광각 (화살표 한 곳)
            look2((LX - 0.6, Y0 - 2.4, 3.3), (LX - 0.05, 0.4, 0.2), 20, roll=-4 + whip(tc, 18))
        else:        # 10번 핀 망원
            p = P0[pin.name]
            look2((p.x - 1.2, p.y - 3.4, 0.5), (p.x - 0.1, p.y, 0.2), 80, roll=-3, focus=3.6, fstop=2.8)
    else:  # summary
        stance(E, LX, Y0 + 0.4); face("E", "happy"); ball_at_chest(E, BALL_E)
        lock = Vector((LX - 0.15, ARROW_Y, 0.003))
        aim_head(E, lock, 0.5)
        BEAM_E.set(eye(E), lock, ring=1.0)
        k2 = smooth(t / 3.5)
        look2((LX + 0.9 - 0.3 * k2, -1.2 - 0.4 * k2, 2.6 - 1.4 * k2), (LX, Y0 + 0.4, 0.9), 24)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료: bg.png(옆 레인 프로: 화살표에 꽂힌 시선 + 고리) + face.png(놀란 앤볼, 배경 투명)"""
    for k, J in CH.items():
        J["root"].location = HIDE
    only_pin(PINS, 9)
    only_pin(PINS2, 9)
    lock = Vector((LX - 0.15, ARROW_Y, 0.003))
    stance(CH["P"], LX + 0.1, Y0); face("P", "focus")
    aim_head(CH["P"], lock)
    for b in BALLS:
        b.location = HIDE
    BEAM_P.set(eye(CH["P"]), lock, ring=1.0)
    BEAM_P.line.scale = (2.2, 2.2, BEAM_P.line.scale.z)
    look2((LX + 0.9, Y0 - 2.7, 2.0), (LX - 0.1, 0.4, 0.45), 24, roll=-4)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    bpy.ops.render.render(write_still=True)
    BEAM_P.hide()
    CH["P"]["root"].location = HIDE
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
