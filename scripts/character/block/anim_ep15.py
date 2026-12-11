"""EP.15 'POV : 볼링 절망편' 1인칭 릴스 애니메이션. 샷 타이밍은 timeline.json(초)을, 장면 안 시각은 timeline 의 marks 를 따른다.
사용법: python anim_ep15.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100)
환경변수: RW, RH (해상도), SPP (샘플 수)
장소: 하얀 볼링장 world.alley() 기본값(레인 30개·천장 7.5m). 내 레인 16번(x=0), 옆 레인 17번(x=2), 볼 리턴기는 그 사이(x=1).
모델: 사람 detail.person_hd(8등신, 이 편만), 1인칭 손·팔(앤볼 주황 반팔, 오른손 손목 보호대), detail.ball_return,
      pin_hd / pin_set_hd, pinsetter(데크·스위퍼), ball_hd.
장면은 볼러 시선 하나로 이어진다(2026-12-10 준서님): 각 장면 앞 'pre' 구간에서 앞 장면이 끝난 자리·시선부터 걸어가거나 볼을 집는다.
장면: dryer(핸드드라이어 줌인) · deck(핀세터 멈춤, 핀은 안 보이고 스위퍼만 → 리턴기에 볼 내려놓는 순간 철컥)
      · court(옆 레인과 '먼저' 6번, 옆 사람 표정 웃음 → 당황 → 짜증 → 내가 먼저 레인 위로)
      · strike(투구 → 5·7·10 스플릿 → 남은 핀 클로즈업 → 점수 모니터) · ouch(볼 닦다 손가락 끼임, 화면 흔들림)
      · spare(스페어 → 복숭아뼈 슬로모션 → 넘어짐 → 바닥에서 가터 → 천장)
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W   # noqa: E402
import detail as D  # noqa: E402

R = math.radians
FPS = 24
tl = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], s["start"], s["end"]) for s in tl["shots"] if s["name"] != "summary"]
MK = tl.get("marks", {})
L = W.L
HIDE = (0, 0, -8)
BR = 0.109

bpy.ops.wm.read_factory_settings(use_empty=True)
HH = 7.5
xs = W.alley(npc=False)                     # 기본값: 레인 30개, 천장 7.5m, 하얀 톤
ME, NB = 0.0, 2.0                           # 내 레인(16번), 옆 레인(17번)
LANE_NO = xs.index(ME) + 1
PS = {}
for x in xs:
    if abs(x) <= 12:
        if x != ME:
            D.pin_set_hd(x, tag=f"n{x}")
        PS[x] = D.pinsetter(x)
    else:
        W.pin_set(x, f"f{x}")
MYPINS = D.pin_set_hd(ME, tag="me")
P0 = [p.location.copy() for p in MYPINS]
MYPS = PS[ME]

# 볼 리턴기 (내 레인과 옆 레인 사이), 볼은 따로 만든다
RET = D.ball_return((1.0, -3.9, 0), balls=())
RL = 2.3
RAIL_X = 1.0 - 0.33                           # 왼쪽 레일 (내 볼)
RAIL_Z = 0.37
FRONT_Y = -3.9 - RL / 2 + 0.32                # 레일 맨 앞 볼 자리
MYBALL = D.ball_hd((24, 24, 30), swirl=(255, 114, 0), name="myball")
REDBALL = D.ball_hd((170, 30, 40), swirl=(250, 120, 110), name="redball")
for j, c in enumerate(((40, 60, 160), (30, 120, 70))):   # 오른쪽 레일에 남의 볼 두 개
    b = D.ball_hd(c, swirl=tuple(min(255, int(v * 1.6) + 40) for v in c), name=f"rb{j}")
    b.location = (1.0 + 0.33, FRONT_Y + j * 0.235, RAIL_Z)
    b.rotation_euler = (R(40 * j), R(70), R(20 * j))
NBBALL = D.ball_hd((40, 120, 200), swirl=(150, 220, 255), name="nbball")
NBBALL.location = (1.0 + 0.33, FRONT_Y + 2 * 0.235, RAIL_Z)

# 수건 (오른손에 쥠)
TOWEL = W.empty("towel")
W.box((0, 0, 0), (0.2, 0.03, 0.16), (245, 245, 240), 0.01, P=TOWEL, rough=0.95)
W.box((0, -0.016, -0.06), (0.2, 0.004, 0.025), W.ORANGE, 0.0, P=TOWEL, rough=0.95)
TOWEL.location = HIDE

# 옆 레인 볼러 (8등신, 파란 셔츠) + 배경 볼러 몇 명
NBP = D.person_hd(HIDE, math.pi, shirt=(46, 110, 200), kind="smile")
BG = [D.person_hd((-4.2, -2.6, 0), math.pi, shirt=(230, 80, 90), pants=(60, 60, 70), hair=(90, 60, 40), cap=(40, 40, 50)),
      D.person_hd((6.3, -1.4, 0), math.pi, shirt=(90, 170, 120), hair=(30, 30, 34)),
      D.person_hd((-8.1, -6.4, 0), R(20), shirt=(150, 120, 230), hair=(60, 40, 30)),
      D.person_hd((9.6, -3.4, 0), R(160), shirt=(240, 190, 60), pants=(50, 52, 60))]
BG[1]["shR"].rotation_euler = (R(-35), 0, 0); BG[1]["elR"].rotation_euler = (R(-80), 0, 0)
BG[3]["shL"].rotation_euler = (R(-20), 0, R(-10))

# 점수 모니터 (내 레인): 5·7·10 이 남은 핀 그림
def score_tex(split=True):
    from PIL import Image, ImageDraw, ImageFont
    F = lambda w, s: ImageFont.truetype(os.path.join(W.ROOT, f"fonts/Pretendard-{w}.otf"), s)  # noqa: E731
    im = Image.new("RGB", (640, 360), (20, 40, 90)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 640, 60), fill=(255, 114, 0))
    d.text((20, 8), f"LANE {LANE_NO}", font=F("Black", 40), fill="white")
    d.text((620, 8), "ENBOWL", font=F("Black", 40), fill="white", anchor="ra")
    d.text((24, 84), "PLAYER 1", font=F("Bold", 30), fill=(200, 220, 255))
    for c in range(3):
        x = 24 + c * 96
        d.rectangle((x, 126, x + 88, 206), outline=(120, 160, 230), width=3)
    if split:
        d.text((24 + 22, 166), "7", font=F("Black", 40), fill="white", anchor="mm")
    sp = 54
    pos = {}
    for r_, row in enumerate([[0], [-0.5, 0.5], [-1, 0, 1], [-1.5, -0.5, 0.5, 1.5]]):
        for xx in row:
            pos[len(pos) + 1] = (470 + xx * sp, 316 - r_ * sp * 0.9)
    for n, (x, y) in pos.items():
        up = n in (5, 7, 10) if split else True
        d.ellipse((x - 21, y - 21, x + 21, y + 21), fill=((255, 60, 70) if split else (240, 240, 250)) if up else (52, 70, 120),
                  outline="white" if up else (90, 110, 160), width=3)
        d.text((x, y), str(n), font=F("Black", 24), fill=("white" if split else (40, 50, 90)) if up else (120, 140, 190), anchor="mm")
    if split:
        d.text((24, 250), "SPLIT", font=F("Black", 64), fill=(255, 200, 60))
    else:
        d.text((24, 250), "READY", font=F("Black", 64), fill=(140, 220, 160))
    p = os.path.join(W.TEX, f"score_ep15_{int(split)}.png"); im.save(p); return p


MON_SPLIT = W.plane((ME, -0.68, 3.1), (1.36, 0.76), W.img_mat(score_tex(True), 1.4), rot=(R(90), 0, 0))
MON_READY = W.plane((ME, -0.681, 3.1), (1.36, 0.76), W.img_mat(score_tex(False), 1.4), rot=(R(90), 0, 0))

# 내 다리 (스페어 장면에서 내려다볼 때)
LEGS = W.empty("legs")
NAVYP = (66, 88, 138)
LEGJ = {}
for k, nm in ((-1, "L"), (1, "R")):
    hip = W.empty("lhip" + nm, (0.1 * k, 0, 0.84), LEGS)
    W.box((0, 0, -0.2), (0.14, 0.15, 0.42), NAVYP, 0.02, P=hip)
    kn = W.empty("lknee" + nm, (0, 0, -0.41), hip)
    W.box((0, 0, -0.16), (0.13, 0.14, 0.34), NAVYP, 0.02, P=kn)
    W.box((0, 0, -0.355), (0.095, 0.1, 0.07), (250, 250, 250), 0.01, P=kn)            # 양말
    W.box((0.05 * -k, 0, -0.35), (0.02, 0.04, 0.04), D.SKIN_D, 0.008, P=kn)            # 복숭아뼈 자리
    sh = W.empty("lshoe" + nm, (0, -0.03, -0.39), kn)
    W.box((0, -0.03, -0.025), (0.125, 0.29, 0.035), (30, 30, 34), 0.008, P=sh)
    W.box((0, -0.02, 0.018), (0.12, 0.27, 0.06), (250, 250, 246) if nm == "L" else (30, 30, 34), 0.015, P=sh)
    W.box((0.065 * k, 0.07, 0.03), (0.01, 0.08, 0.04), W.ORANGE, 0.002, P=sh)
    LEGJ[nm] = (hip, kn, sh)
LEGS.location = HIDE

W.lights_world()
cam = W.camera(30)
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))


# ---------------- 1인칭 팔 ----------------
LF = 0.27


def make_arm(side, guard):
    E = W.empty(f"arm{side}")
    H = W.empty(f"armH{side}", (0, 0, 0), E)
    h = D.hand(H, side, grip=0.3, thumb=0.3)
    F = W.empty(f"armF{side}", (0, 0, 0), E)
    W.box((0, 0, 0.03), (0.07, 0.065, 0.08), D.SKIN, 0.02, P=F)
    if guard:
        W.box((0, 0, 0.05), (0.082, 0.077, 0.07), (28, 28, 32), 0.012, P=F)
        W.box((0, 0.039, 0.05), (0.06, 0.004, 0.012), W.ORANGE, 0.002, P=F)
    W.box((0, 0, LF / 2), (0.075, 0.07, LF), D.SKIN, 0.015, P=F)
    W.box((0, 0, LF + 0.05), (0.085, 0.08, 0.12), D.SKIN, 0.015, P=F)
    W.box((0, 0, LF + 0.24), (0.11, 0.11, 0.3), W.ORANGE, 0.02, P=F)
    W.box((0, 0, LF + 0.1), (0.112, 0.112, 0.025), (255, 150, 70), 0.004, P=F)
    E.location = HIDE
    return {"E": E, "H": H, "F": F, "h": h, "side": side}


ARM = {"R": make_arm(1, True), "L": make_arm(-1, False)}


def hide_arms(*names):
    for n in names or ("R", "L"):
        ARM[n]["E"].location = HIDE
        ARM[n]["E"].matrix_world = Matrix.Translation(Vector(HIDE))


def cam_upd():
    bpy.context.view_layer.update()
    return cam.matrix_world.copy()


def arm(name, wrist, fdir, bdir, elbow, grip=0.3, thumb=0.3, world=False):
    """wrist/elbow: 카메라 좌표(기본) 또는 월드 좌표. fdir: 손가락 방향, bdir: 손등 방향."""
    A = ARM[name]
    M = cam_upd()
    if not world:
        rot = M.to_3x3()
        wrist = M @ Vector(wrist); elbow = M @ Vector(elbow)
        fdir = rot @ Vector(fdir); bdir = rot @ Vector(bdir)
    w, e = Vector(wrist), Vector(elbow)
    A["E"].matrix_world = Matrix()
    Hm = D._basis(fdir, bdir).to_4x4(); Hm.translation = w
    A["H"].matrix_basis = Hm
    d = e - w
    Fm = D._basis(-d, bdir).to_4x4(); Fm.translation = w
    A["F"].matrix_basis = Fm
    f1, f2, _ = A["h"]["fingers"][0]
    f1.rotation_euler = (R(-grip * 60), 0, 0); f2.rotation_euler = (R(-grip * 70), 0, 0)
    th = A["h"]["thumb"][0]
    th.rotation_euler = (R(-15), R(30 * A["side"]), R(-thumb * 45 * A["side"]))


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


def yaw_look(loc, yaw, pitch, lens, roll=0.0):
    """yaw 0 = 레인(+y) 쪽, +는 왼쪽으로 돈다. pitch +는 위."""
    d = Vector((-math.sin(R(yaw)) * math.cos(R(pitch)), math.cos(R(yaw)) * math.cos(R(pitch)), math.sin(R(pitch))))
    look2(loc, Vector(loc) + d, lens, roll)


def lerp(a, b, k):
    return a + (b - a) * k


def lerpv(a, b, k):
    return Vector(tuple(x + (y - x) * k for x, y in zip(a, b)))


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = max(0.0, min(1.0, x))
    return x ** 3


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


def shake(t, t0, amp=0.05, dec=0.5):
    if t < t0:
        return Vector((0, 0, 0))
    a = amp * math.exp(-(t - t0) / dec)
    return Vector((a * math.sin(71 * t), a * 0.6 * math.sin(53 * t + 1), a * 0.8 * math.sin(97 * t + 2)))


def bob(t, f=1.6, a=0.025):
    return a * math.sin(2 * math.pi * f * t)


def mark(name, key, default):
    return MK.get(name, {}).get(key, default)


# ---------------- 핀 ----------------
def pins_standing(which=None):
    for i, p in enumerate(MYPINS):
        if which is None or (i + 1) in which:
            p.location = P0[i]; p.rotation_mode = "XYZ"; p.rotation_euler = (0, 0, 0)
        else:
            p.location = HIDE


random.seed(15)
FALL = {}
for n in (1, 2, 3, 4, 6, 8, 9):
    p0 = P0[n - 1]
    out = p0.x - ME
    ang = math.atan2(1.0, out * 2.5 + random.uniform(-0.6, 0.6))
    dist = random.uniform(0.35, 1.0) if n not in (1, 3) else random.uniform(0.9, 1.4)
    delay = {1: 0.0, 3: 0.02, 2: 0.06, 6: 0.07, 4: 0.12, 9: 0.12, 8: 0.16}[n]
    FALL[n] = (Vector((math.cos(ang), math.sin(ang), 0)), dist, delay, random.uniform(-200, 200), random.uniform(0.25, 0.4))


def pins_crash(t):
    """t: 볼이 1번 핀에 닿은 뒤 시간(초). 5·7·10 만 남는다. 남은 핀은 살짝 흔들린다."""
    for i, p in enumerate(MYPINS):
        n = i + 1
        p.rotation_mode = "XYZ"
        if n in FALL:
            dvec, dist, delay, spin, tf = FALL[n]
            u = (t - delay) / tf
            if t < delay:
                p.location = P0[i]; p.rotation_euler = (0, 0, 0); continue
            k = min(1.0, u)
            slide = dist * (ease_out(min(1.0, (t - delay) / 0.9)))
            hop = 0.18 * math.sin(math.pi * min(1.0, u * 0.8)) if n in (1, 3, 2) else 0.06 * math.sin(math.pi * k)
            pos = P0[i] + dvec * slide + Vector((0, 0, hop + 0.06 * smooth(k)))
            if pos.y > L + 0.15:                                    # 피트로 떨어짐
                pos.z -= min(0.9, (pos.y - L - 0.15) * 2.0)
            axis = Vector((0, 0, 1)).cross(dvec).normalized()
            q = Quaternion(axis, R(90) * smooth(k)) @ Quaternion((0, 0, 1), 0)
            q = Quaternion((0, 0, 1), R(spin) * ease_out(min(1.0, (t - delay) / 0.9))) @ q
            p.location = pos; p.rotation_mode = "QUATERNION"; p.rotation_quaternion = q
        else:
            w = 0.0 if t < 0.15 else R(4) * math.exp(-(t - 0.15) * 3) * math.sin((t - 0.15) * 18)
            p.location = P0[i]; p.rotation_euler = (w * (0.5 if n == 5 else 1), w * (1 if n == 7 else -0.7), 0)


def deck(z, sweep_z=0.6, pins_on_deck=False):
    MYPS["deck"].location.z = z
    MYPS["sweep"].location.z = sweep_z
    if pins_on_deck:
        for i, p in enumerate(MYPINS):
            p.rotation_mode = "XYZ"; p.rotation_euler = (0, 0, 0)
            p.location = (P0[i].x, P0[i].y, z - 0.035 - 0.381)


def deck_default():
    deck(0.75, 0.6)


# ---------------- 볼 경로 ----------------
def ball_path(u, x0=0.12, x_bp=0.40, y_bp=12.5, x_end=0.065, y0=0.3):
    """오른손 투구 (2026-12-08 준서님): 파울라인(15보드 근처)에서 오른쪽 끝(5보드 근처)까지 밀려 나갔다가
    브레이크포인트(약 12.5m)에서 꺾여 1·3번 포켓으로. u 0..1 은 거리 비율."""
    y_end = L - 0.86 - 0.12
    y = lerp(y0, y_end, u)
    if y < y_bp:
        k = (y - y0) / (y_bp - y0)
        x = lerp(x0, x_bp, 1 - (1 - k) ** 2)          # 오른쪽으로 밀려 나가며 브레이크포인트에서 기울기 0
    else:
        k = (y - y_bp) / (y_end - y_bp)
        x = lerp(x_bp, x_end, k ** 1.7)               # 꺾여서 점점 더 강하게 왼쪽으로
    return Vector((ME + x, y, BR))


def roll_ball(b, pos, prev, axis_hint=None):
    b.location = pos
    d = pos - prev
    if d.length > 1e-5:
        ax = Vector((0, 0, 1)).cross(d).normalized()
        q = Quaternion(ax, -d.length / BR)
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = q @ b.rotation_quaternion


# ---------------- 사람 포즈 ----------------
def pose_reset(J, loc, rz):
    J["root"].location = loc; J["root"].rotation_euler = (0, 0, rz)
    for k in ("hips", "chest", "head", "legL", "legR", "kneeL", "kneeR", "shL", "shR", "elL", "elR"):
        J[k].rotation_euler = (0, 0, 0)


def nb_gesture(k, side="L"):
    """옆 사람 '먼저 치세요' 손짓: k 0(차렷)~1(손바닥 위로 쭉 내밂)"""
    J = NBP
    s = 1 if side == "L" else -1
    J["sh" + side].rotation_euler = (R(-50 * k), 0, R(12 * k * s))
    J["el" + side].rotation_euler = (R(-30 * k), R(-70 * k * s), 0)


# ---------------- 장면 ----------------
def scene_of(t):
    for name, a, b in SHOTS:
        if a <= t < b:
            return name, t - a, b - a
    name, a, b = SHOTS[-1]
    return name, t - a, b - a


def reset_all():
    hide_arms()
    TOWEL.location = HIDE
    LEGS.location = HIDE
    pose_reset(NBP, HIDE, math.pi)
    deck_default()
    pins_standing()
    MYBALL.location = HIDE
    REDBALL.location = HIDE
    MYBALL.rotation_mode = "XYZ"; MYBALL.rotation_euler = (0, 0, 0)
    REDBALL.rotation_mode = "XYZ"; REDBALL.rotation_euler = (0, 0, 0)
    for J in BG:
        J["root"].hide_render = False


DRY = Vector((1.0, -3.9 - RL / 2 + 0.04, 0.36))


# ---------------- 시선 잇기 (2026-12-10 준서님: 장면이 볼러 시선으로 이어지게) ----------------
def aim(loc, target):
    d = Vector(target) - Vector(loc)
    return math.degrees(math.atan2(-d.x, d.y)), math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))


def view(loc, yaw, pitch, lens, roll=0.0):
    return (Vector(loc), yaw, pitch, lens, roll)


def vt(loc, target, lens, roll=0.0):
    y, p = aim(loc, target)
    return view(loc, y, p, lens, roll)


def set_view(v):
    yaw_look(v[0], v[1], v[2], v[3], v[4])


def mix(a, b, k, yaw_b=None):
    """두 시선 사이. yaw 는 가까운 쪽으로 돌고, yaw_b 를 주면 그 값(연속 각)으로 돈다."""
    yb = b[1] if yaw_b is None else yaw_b
    if yaw_b is None:
        while yb - a[1] > 180: yb -= 360
        while yb - a[1] < -180: yb += 360
    return (lerpv(a[0], b[0], k), lerp(a[1], yb, k), lerp(a[2], b[2], k), lerp(a[3], b[3], k), lerp(a[4], b[4], k))


def walkbob(v, t, amt):
    loc = v[0] + Vector((0, 0, bob(t, 1.9, 0.025 * amt)))
    return (loc, v[1], v[2], v[3], v[4] + bob(t, 0.95, 1.5 * amt))


RAILB = Vector((RAIL_X, FRONT_Y, RAIL_Z))
HELD = Vector((0.04, -0.3, -0.5))                 # 들고 있을 때 볼 (카메라 좌표)
START = Vector((ME + 0.02, -4.25, 1.62))         # 출발 자리 (파울라인 뒤 약 4.3m)
SIDE = Vector((RAIL_X - 0.55, FRONT_Y + 0.01, 1.42))   # 볼 리턴기 옆 (레일 쪽을 봄)
V_LANE = vt(START, (ME, L - 0.5, 0.6), 32)
V_SIDE = vt(SIDE, RAILB, 32)
DRY_END = vt((0.985, -5.5, 1.06), (1.0, -4.85, 0.3), 34, -4)


def held_world():
    return cam_upd() @ HELD


def grab(B, cam_loc, spread=0.135, lift=0.0):
    """볼 양옆을 두 손으로 잡는 손 위치(월드)"""
    v = Vector(B) - Vector(cam_loc); v.z = 0; v.normalize()
    sd = v.cross(Vector((0, 0, 1))).normalized()          # 화면 오른쪽
    out = {}
    for nm, k in (("L", -1), ("R", 1)):
        w = Vector(B) + sd * (k * spread) - v * 0.02 + Vector((0, 0, 0.05 + lift))
        fd = (v * 0.35 - Vector((0, 0, 0.9)) - sd * k * 0.25).normalized()
        bd = (sd * k).normalized()
        el = w - v * 0.28 + Vector((0, 0, 0.2)) + sd * k * 0.08
        out[nm] = (w, fd, bd, el)
    return out


def put_hands(P, grip=0.5):
    for nm, (w, fd, bd, el) in P.items():
        arm(nm, w, fd, bd, el, grip=grip, thumb=0.4, world=True)


def carry(B0, k, cam_loc):
    """볼을 레일(B0)에서 들고 있는 자리로(k 0→1). 손은 볼을 따라감."""
    Hw = held_world()
    B = lerpv(B0, Hw, smooth(k)) + Vector((0, 0, 0.12 * math.sin(math.pi * smooth(k))))
    MYBALL.location = B
    put_hands(grab(B, cam_loc))
    return B


NBFACE = ["smile"]


def nb_face(kind):
    if NBFACE[0] == kind:
        return
    NBFACE[0] = kind
    if kind in ("smile", "awk"):
        D.face_hd(NBP, kind); return
    for o in list(NBP["face"].children):
        bpy.data.objects.remove(o, do_unlink=True)
    F, hz, fy = NBP["face"], NBP["hz"], -0.112
    for k in (-1, 1):   # 짜증: 반쯤 감은 눈 + 찡그린 눈썹
        W.box((0.05 * k, fy, hz + 0.015), (0.036, 0.01, 0.013), D.EYE_C, 0.004, P=F)
        W.box((0.048 * k, fy - 0.003, hz + 0.055), (0.055, 0.01, 0.014), D.EYE_C, 0.004, rot=(0, R(-28 * k), 0), P=F)
    W.box((0, fy, hz - 0.058), (0.05, 0.01, 0.011), (150, 60, 60), 0.003, P=F)
    for k in (-1, 1):
        W.box((0.03 * k, fy, hz - 0.066), (0.014, 0.01, 0.012), (150, 60, 60), 0.003, P=F)
    for r in (45, -45):  # 이마의 빨간 '빠직' 표시
        W.box((0.068, fy - 0.004, hz + 0.105), (0.04, 0.008, 0.009), (225, 40, 50), 0.002, rot=(0, R(r), 0), P=F)


def nb_stand(loc, face_me):
    pose_reset(NBP, loc, math.pi + R(62) * face_me)
    NBP["head"].rotation_euler.z = R(12) * face_me


def frame(f):
    t = f / FPS
    name, tt, dur = scene_of(t)
    reset_all()
    sm = MK.get("strike", {})
    after = name in ("ouch", "spare") or (name == "strike" and tt >= sm.get("pre", 0) + sm.get("hit", 2.5) + 0.6)
    MON_SPLIT.hide_render = not after
    MON_READY.hide_render = after
    if name == "dryer":
        # 1. 볼 리턴기 앞, 핸드드라이어에 손. 송풍구 쪽으로 천천히 줌인. 바람이 약해 손이 거의 안 흔들림
        MYBALL.location = RAILB; MYBALL.rotation_euler = (R(20), R(-30), R(10))
        REDBALL.location = (RAIL_X, FRONT_Y + 0.235, RAIL_Z)
        pins_standing(())
        deck(1.55, 0.08, pins_on_deck=True)
        u = smooth(tt / dur)
        set_view(mix(vt((0.94, -5.95, 1.42), (1.04, -3.4, 0.2), 26, -2), DRY_END, u))
        put_hands(dryer_hands(t))
    elif name == "deck":
        dz_mark = MK["deck"]
        pre, t_turn, t_place, t_clunk = dz_mark["pre"], dz_mark["turn"], dz_mark["place"], dz_mark["clunk"]
        REDBALL.location = (RAIL_X, FRONT_Y + 0.235, RAIL_Z)
        MYBALL.rotation_euler = (R(20), R(-30), R(10))
        if tt < t_clunk:              # 기다리는 동안: 데크는 핀세터 안쪽(핀 안 보임), 스위퍼만 내려와 있음
            pins_standing(())
            deck(1.55, 0.08, pins_on_deck=True)
        if tt < pre:                  # 손 말리던 자리에서 볼을 집어 들고 출발 자리로
            v_pick = vt((0.9, -5.4, 1.3), RAILB, 32)
            if tt < 0.5:
                set_view(mix(DRY_END, v_pick, smooth(tt / 0.5)))
                k = smooth(tt / 0.5)
                A, Bp = dryer_hands(t), grab(RAILB, cam.location)
                put_hands({n: tuple(lerpv(A[n][i], Bp[n][i], k) for i in range(4)) for n in A})
                MYBALL.location = RAILB
            elif tt < 1.0:
                set_view(v_pick)
                carry(RAILB, (tt - 0.5) / 0.5, cam.location)
            else:
                k = smooth((tt - 1.0) / (pre - 1.0))
                set_view(walkbob(mix(v_pick, V_LANE, k), tt, math.sin(math.pi * k)))
                hold_ball(0)
        elif tt < t_turn:             # 레인 정면 → 데크로 시선을 당겨 봄
            u = smooth((tt - pre - 0.2) / 1.6)
            set_view(mix(V_LANE, vt(START, (ME, L - 0.5, 0.75), 95), u))
            if u < 0.5:
                hold_ball(0)
        elif tt < t_place:            # 고장인 줄 알고 리턴기로 돌아가 볼을 내려놓음
            k = (tt - t_turn) / (t_place - t_turn)
            v_from = vt(START, (ME, L - 0.5, 0.75), 95)
            set_view(walkbob(mix(v_from, V_SIDE, smooth(k / 0.75)), tt, math.sin(math.pi * min(1, k / 0.75))))
            if k < 0.55:
                hold_ball(0)
            else:
                Hw = held_world()
                kk = smooth((k - 0.55) / 0.45)
                B = lerpv(Hw, RAILB, kk) + Vector((0, 0, 0.1 * math.sin(math.pi * kk)))
                MYBALL.location = B
                put_hands(grab(B, cam.location))
        else:                         # 내려놓는 순간 철컥 → 돌아보면 데크가 내려와 세팅
            MYBALL.location = RAILB
            tb = tt - t_clunk
            w = smooth((tb - 0.15) / 0.6)
            set_view(mix(V_SIDE, vt(SIDE, (ME, L - 0.5, 0.65), 85), w))
            if tb < 0.25:
                put_hands(grab(RAILB, cam.location, spread=0.14 + 0.3 * tb, lift=0.4 * tb))
            td = tt - t_clunk
            dz = keys(td, [(0.0, 1.55), (1.2, 0.41), (1.55, 0.41), (2.4, 0.75)])
            sz = keys(td, [(0.0, 0.08), (1.6, 0.08), (2.5, 0.6)])
            if td < 1.3:
                deck(dz, sz, pins_on_deck=True)
            else:
                deck(dz, sz); pins_standing()
    elif name == "court":
        cm = MK["court"]
        pre, st, en, faces, t_so = cm["pre"], cm["starts"], cm["ends"], cm["faces"], cm["standoff"]
        REDBALL.location = (RAIL_X, FRONT_Y + 0.235, RAIL_Z)
        MYBALL.rotation_euler = (R(20), R(-30), R(10))
        CL = Vector((ME - 0.15, -4.3, 1.62))
        V_C = vt(CL, (ME + 0.3, 6.0, 0.6), 32)
        V_NB = vt(CL, (NB + 0.25, -3.95, 1.2), 32, -3)
        nby = lerp(-5.3, -4.25, smooth((tt - 0.6) / 1.1))
        nb_stand((NB + 0.25, nby, 0), smooth((tt - pre - 0.1) / 0.35))
        if tt < pre:                  # 리턴기의 볼을 다시 집어 어프로치로 (옆 사람도 같이 올라옴)
            v_end_deck = vt(SIDE, (ME, L - 0.5, 0.65), 85)
            if tt < 0.35:
                set_view(mix(v_end_deck, V_SIDE, smooth(tt / 0.35)))
                MYBALL.location = RAILB
            elif tt < 0.8:
                set_view(V_SIDE)
                carry(RAILB, (tt - 0.35) / 0.45, cam.location)
            else:
                k = smooth((tt - 0.8) / (pre - 0.8))
                set_view(walkbob(mix(V_SIDE, V_C, k), tt, math.sin(math.pi * k)))
                hold_ball(0)
            nb_face("smile")
        else:
            kk = smooth((tt - pre) / 0.45)
            set_view(mix(V_C, V_NB, kk))
            hold_ball(0, drop=smooth((tt - pre) / 0.35))
            cur = max([j for j, a in enumerate(st) if a <= tt] or [-1])
            nb_face("mad" if tt >= t_so else ("smile" if cur < 0 else ["smile", "awk", "mad"][faces[cur]]))
            mine = his = 0.0
            for j, (a, b) in enumerate(zip(st, en)):
                sp = 0.3 * (0.8 ** j)
                if j >= len(st) - 2:              # 마지막 두 번은 손을 내민 채로 정적까지
                    g = smooth((tt - a + 0.1) / sp) * (1 - smooth((tt - t_so - 0.9) / 0.25))
                else:
                    g = smooth((tt - a + 0.1) / sp) * (1 - smooth((tt - b) / max(0.12, sp)))
                if j % 2 == 0:
                    mine = max(mine, g)
                else:
                    his = max(his, g)
            nb_gesture(his, "R")
            NBP["head"].rotation_euler.x = R(-6) * his
            if tt >= t_so:                        # 정적: 서로 노려봄 (고개 살짝 숙이고 몸이 굳음)
                NBP["head"].rotation_euler.x = R(-10)
                NBP["chest"].rotation_euler.x = R(-4)
            stiff = min(1.0, max(0, cur) / 6)
            if mine > 0.01:
                k = mine
                wrist = Vector((lerp(0.2, 0.05, k), lerp(-0.4, -0.1 + 0.03 * stiff, k), lerp(-0.45, -0.6 - 0.05 * stiff, k)))
                fd = Vector((0.55 - 0.3 * stiff, 0.05, -0.83)).normalized()
                arm("R", wrist, fd, Vector((0.05, -1, 0.05)).normalized(),
                    wrist + Vector((0.06, -0.22, 0.32)), grip=0.05, thumb=0.6 - 0.4 * stiff)
    elif name == "strike":
        sm = MK["strike"]
        pre = sm["pre"]
        CL = Vector((ME - 0.15, -4.3, 1.62))
        nb_stand((NB + 0.25, -4.25, 0), 1.0)
        nb_face("mad")
        if tt < pre:                  # 대치 끝: 내가 먼저 걸어 나가 투구 (어프로치)
            V_NB = vt(CL, (NB + 0.25, -3.95, 1.2), 32, -3)
            REL = vt(Vector((ME + 0.12, -0.35, 1.2)), (ME + 0.15, 6.0, 0.15), 26, -6)
            k1 = smooth(tt / 0.4)
            v1 = mix(V_NB, vt(CL, (ME + 0.1, L - 0.5, 0.5), 32), k1)
            k2 = smooth((tt - 0.3) / (pre - 0.3))
            v = mix(v1, REL, k2)
            set_view(walkbob(v, tt, math.sin(math.pi * k2) * 1.2))
            if tt < 0.9:
                hold_ball(0, drop=1 - smooth(tt / 0.35) + smooth((tt - 0.6) / 0.3))
            NBP["shR"].rotation_euler = (R(-50) * (1 - smooth(tt / 0.6)), 0, 0)
            kr = 1 - smooth(tt / 0.3)                  # 내밀던 내 손을 거두며 출발
            if kr > 0.01:
                wrist = Vector((lerp(0.2, 0.05, kr), lerp(-0.45, -0.07, kr), lerp(-0.45, -0.65, kr)))
                arm("R", wrist, Vector((0.25, 0.05, -0.9)).normalized(), Vector((0.05, -1, 0.05)).normalized(),
                    wrist + Vector((0.06, -0.22, 0.32)), grip=0.05 + 0.4 * (1 - kr), thumb=0.2)
        else:
            strike_after(tt - pre)
    elif name == "ouch":
        om = MK["ouch"]
        pre = om["pre"]
        y_start = -3.9 + RL / 2 - 0.45
        OB = Vector((RAIL_X - 0.62, FRONT_Y + 0.0, 1.25))
        tgt = Vector((RAIL_X, FRONT_Y + 0.05, RAIL_Z))
        V_O = vt(OB, tgt, 32, -2)
        if tt < pre:                  # 모니터 보다가 뒤돌아 리턴기 옆으로, 내 볼이 돌아옴
            V_M = vt((ME + 0.25, -2.9, 1.6), (ME, -0.68, 3.08), 44, -2)
            if tt < 0.7:
                v = mix(V_M, view((ME + 0.25, -2.9, 1.6), 180, -15, 32), smooth(tt / 0.7), yaw_b=180)
            else:
                k = smooth((tt - 0.6) / 1.2)
                vw = view(lerpv((ME + 0.25, -2.9, 1.6), (OB.x, OB.y + 0.05, 1.4), k), 180, -15, 32)
                k3 = smooth((tt - 1.6) / (pre - 1.6))
                v = mix(vw, V_O, k3, yaw_b=V_O[1] + 360 if V_O[1] < 0 else V_O[1])
                v = walkbob(v, tt, math.sin(math.pi * k) * (1 - k3))
            set_view(v)
            ky = smooth((tt - 0.7) / 1.2)
            MYBALL.location = (RAIL_X, lerp(y_start, FRONT_Y, ky), RAIL_Z)
            MYBALL.rotation_euler = (R(20) - (FRONT_Y - y_start) * ky / BR, R(-30), R(10))
        else:
            ouch_after(tt - pre, OB, tgt)
    else:  # spare
        pm = MK["spare"]
        pre = pm["pre"]
        OB = Vector((RAIL_X - 0.62, FRONT_Y + 0.0, 1.25))
        tgt = Vector((RAIL_X, FRONT_Y + 0.05, RAIL_Z))
        pins_standing((5, 7, 10))
        SP = Vector((ME + 0.03, -4.3, 1.62))
        V_SP = vt(SP, (ME, L - 0.5, 0.3), 32)
        if tt < pre:                  # 손 털고, 볼 집어서 출발 자리로
            v_o = vt(OB + Vector((0, 0.08, -0.05)), tgt + Vector((0, 0.12, 0)), 36, 2)
            REDBALL.location = (RAIL_X, FRONT_Y + 0.235 + 0.03, RAIL_Z)
            if tt < 0.9:
                set_view(mix(v_o, vt(OB, RAILB, 32), smooth(tt / 0.9)))
                if tt < 0.5:
                    lw = RAILB + Vector((-0.2, 0.0, 0.42 + 0.03 * math.sin(tt * 40)))
                    arm("L", lw, Vector((0.2, 0.4 * math.sin(tt * 35), -0.9)).normalized(), Vector((-0.2, 0.3, 0.9)).normalized(),
                        lw + Vector((-0.3, 0.05, 0.12)), grip=0.7, thumb=0.3, world=True)
                    MYBALL.location = RAILB
                else:
                    MYBALL.location = RAILB
                    put_hands(grab(RAILB, cam.location))
            elif tt < 1.2:
                set_view(vt(OB, RAILB, 32))
                carry(RAILB, (tt - 0.9) / 0.3, cam.location)
            else:
                k = smooth((tt - 1.2) / (pre - 1.2))
                set_view(walkbob(mix(vt(OB, RAILB, 32), V_SP, k, yaw_b=0), tt, math.sin(math.pi * k)))
                hold_ball(0)
        else:
            spare_after(tt - pre)


def dryer_hands(t):
    out = {}
    for nm, side, dx in (("R", 1, 0.075), ("L", -1, -0.075)):
        fl = 0.004 * math.sin(t * 23 + dx * 40) + 0.002 * math.sin(t * 37)     # 아주 조금만 떨림
        w = DRY + Vector((dx, -0.15, 0.23 + fl))
        el = DRY + Vector((dx * 2.8, -0.62, 0.4))
        fd = Vector((-dx * 0.4, 0.85, -0.45)).normalized()
        out[nm] = (w, fd, Vector((0, 0.2, 1.0)), el)
    return out


def strike_after(tt):
    """투구 직후 → 들어갔다 → 5·7·10 스플릿 → 시선 그대로 남은 핀을 더 당겨 봄 → 뒷걸음질하며 점수 모니터"""
    t_hit = mark("strike", "hit", 2.5)
    t_close = mark("strike", "close", t_hit + 1.2)
    t_mon = mark("strike", "monitor", t_close + 1.3)
    TRAVEL = t_hit
    u = min(1.0, tt / TRAVEL)
    prev = ball_path(max(0.0, (tt - 1 / FPS) / TRAVEL))
    MYBALL.rotation_mode = "QUATERNION"
    if tt < TRAVEL:
        pos = ball_path(u)
        MYBALL.location = pos
        ax = Vector((0, 0, 1)).cross((pos - prev) if (pos - prev).length > 1e-6 else Vector((0, 1, 0))).normalized()
        MYBALL.rotation_quaternion = Quaternion(ax, -(tt * 9.0)) @ Quaternion((0, 0, 1), R(30))
    else:
        ta = tt - TRAVEL
        MYBALL.location = ball_path(1.0) + Vector((-0.08 * ta, 1.6 * ta, -min(0.6, 2.0 * max(0, ta - 0.5))))
    if tt >= TRAVEL:
        pins_crash(tt - TRAVEL)
    F0 = TRAVEL * 0.5
    REL = vt(Vector((ME + 0.12, -0.35, 1.2)), (ME + 0.15, 6.0, 0.15), 26, -6)
    FT = vt(Vector((ME + 0.12, -0.45, 1.38)), (ME + 0.15, 11.0, 0.15), 26, -2)
    ZP = vt(Vector((ME + 0.1, -0.5, 1.4)), (ME + 0.02, L - 0.4, 0.25), 110)
    CP = vt(Vector((ME + 0.1, -0.52, 1.4)), (ME, L - 0.45, 0.2), 170)
    MV = vt(Vector((ME + 0.25, -2.9, 1.6)), (ME, -0.68, 3.08), 44, -2)
    if tt < F0:                       # 팔로스루
        k = smooth(tt / 0.6)
        set_view(mix(REL, FT, k))
        wrist = Vector((lerp(0.16, 0.1, k), lerp(-0.3, 0.06, k), -0.55))
        arm("R", wrist, Vector((0.05, 0.75, -0.6)).normalized(), Vector((0.3, -0.2, 0.9)).normalized(),
            wrist + Vector((0.14, -0.3, 0.2)), grip=0.25, thumb=0.2)
    elif tt < t_close:                # 시선 그대로 핀으로 당겨 봄
        k = smooth((tt - F0) / 0.9)
        set_view(mix(FT, ZP, k))
        if k < 0.4:
            kk = smooth(1 - k / 0.4)
            wrist = Vector((0.1, lerp(-0.5, 0.06, kk), -0.55))
            arm("R", wrist, Vector((0.05, 0.75, -0.6)).normalized(), Vector((0.3, -0.2, 0.9)).normalized(),
                wrist + Vector((0.14, -0.3, 0.2)), grip=0.25, thumb=0.2)
        cam.location += shake(tt, TRAVEL, 0.004, 0.3)
    elif tt < t_mon:                  # 남은 5·7·10 을 더 당겨 봄
        set_view(mix(ZP, CP, smooth((tt - t_close) / 0.9)))
    else:                             # 뒷걸음질하며 고개를 들어 모니터
        k = smooth((tt - t_mon) / 1.0)
        set_view(walkbob(mix(CP, MV, k), tt, math.sin(math.pi * k) * 0.7))


def ouch_after(tt, OB, tgt):
    """리턴기 옆에서 볼을 닦는데 다른 볼이 굴러와 '딱', 손가락이 볼 사이에 끼임 (시선은 +x, 볼은 화면 왼쪽(후드)에서 옴)"""
    t_hit = mark("ouch", "hit", 2.6)
    t_roll = t_hit - 1.25
    MYBALL.location = RAILB; MYBALL.rotation_euler = (R(20) - (FRONT_Y - (-3.9 + RL / 2 - 0.45)) / BR, R(-30), R(10))
    y_stop = FRONT_Y + 0.235 + 0.03
    y_start = -3.9 + RL / 2 - 0.45
    if tt < t_roll - 0.05:
        ry = None
    elif tt < t_hit:
        q = max(0.0, (tt - t_roll) / (t_hit - t_roll))
        ry = lerp(y_start, y_stop, ease_in(q) * 0.35 + 0.65 * q)
    else:
        ry = y_stop + 0.02 * math.exp(-(tt - t_hit) * 8) * math.sin((tt - t_hit) * 30)
    if ry is not None:
        REDBALL.location = (RAIL_X, ry, RAIL_Z)
        REDBALL.rotation_mode = "XYZ"; REDBALL.rotation_euler = ((ry - y_start) / 0.115 * -1.0, 0, R(30))
    if tt < t_hit:
        zoom = smooth((tt - t_hit + 0.6) / 0.6)
        set_view(vt(OB, tgt + Vector((0, 0.12 * zoom, 0)), lerp(32, 36, zoom), -2))
    else:
        k = ease_out((tt - t_hit) / 0.15)
        set_view(vt(OB + Vector((0.16 * k, 0.04 * k, -0.08 * k)), tgt + Vector((0, 0.12, 0)), lerp(36, 42, k), -2 + 7 * k))
        cam.location += shake(tt, t_hit, 0.06, 0.45)
        cam.rotation_quaternion = Quaternion((1, 0, 0), R(4) * math.exp(-(tt - t_hit) * 3) * math.sin((tt - t_hit) * 40)) @ cam.rotation_quaternion
    B = RAILB
    # 오른손(화면 오른쪽 = 볼러 쪽 -y): 수건으로 볼 윗면을 문지름
    if tt < t_hit + 0.05:
        ph = tt * 5.5
        wpos = B + Vector((-0.05 + 0.035 * math.cos(ph), -0.06 + 0.05 * math.sin(ph), 0.2))
    else:
        k = ease_out((tt - t_hit) / 0.3)
        wpos = B + Vector((-0.05 - 0.25 * k, -0.06 - 0.12 * k, 0.2 + 0.12 * k))
    arm("R", wpos, Vector((0.55, 0.3, -0.75)).normalized(), Vector((-0.4, -0.1, 0.9)).normalized(),
        wpos + Vector((-0.3, -0.18, 0.12)), grip=0.25, thumb=0.2, world=True)
    TOWEL.matrix_world = ARM["R"]["H"].matrix_world @ Matrix.Translation((0, -0.03, -0.11))
    # 왼손(화면 왼쪽 = 후드 쪽 +y): 볼 뒤쪽을 잡고 있다가 끼임 → 확 빼며 움켜쥠
    if tt < t_hit + 0.08:
        lw = B + Vector((-0.02, 0.07, 0.17))
        fdl = Vector((0.35, 0.3, -0.85)).normalized()
        g = 0.35
    else:
        k = ease_out((tt - t_hit - 0.08) / 0.25)
        lw = B + Vector((-0.02 - 0.3 * k, 0.07 + 0.05 * k, 0.17 + 0.25 * k)) + shake(tt, t_hit, 0.02, 0.3)
        fdl = Vector((0.35 - 0.3 * k, 0.3, -0.85 + 0.6 * k)).normalized()
        g = 0.35 + 0.6 * k
    arm("L", lw, fdl, Vector((-0.3, 0.2, 0.9)).normalized(), lw + Vector((-0.3, 0.14, 0.15)), grip=g, thumb=0.3,
        world=True)


def spare_after(tt):
    """스페어 다짐 → 어프로치 → 발목 슬로모션(클로즈업) → 넘어짐 → 바닥에서 가터 → 천장"""
    t_go = mark("spare", "go", 2.0)
    t_rel = t_go + 1.6
    t_hit = t_rel + 0.9
    t_fall = t_hit + 0.55
    t_floor = t_fall + 0.9
    t_ceil = mark("spare", "ceil", t_floor + 1.7)
    if tt < t_go:                     # 남은 핀 바라봄 (당겨 봤다가 풀기)
        lens = keys(tt, [(0.0, 32), (0.9, 75), (t_go, 40)])
        look2((ME + 0.03, -4.3, 1.62 + bob(tt, 0.35, 0.008)), (ME, L - 0.5, lerp(0.3, 0.6, smooth(tt / t_go))), lens)
        hold_ball(lerp(0.0, 0.4, smooth(tt / t_go)))
    elif tt < t_rel:                  # 어프로치 (흔들리며 전진)
        k = (tt - t_go) / (t_rel - t_go)
        y = lerp(-4.3, -0.55, smooth(k))
        loc = Vector((ME + 0.03, y, 1.6 + bob(tt, 2.2, 0.03)))
        look2(loc, (ME, L - 0.5, lerp(0.6, -2.0, smooth((k - 0.6) / 0.4))), 30, roll=bob(tt, 1.1, 3))
        if k < 0.45:
            hold_ball(0.4)
    elif tt < t_fall:                 # 바닥 높이 클로즈업 슬로모션: 볼이 왼발 복숭아뼈로 (그대로 유지)
        LEGS.location = (ME + 0.02, -0.78, -0.16)
        LEGS.rotation_euler = (0, 0, 0)
        hipL, knL, shL = LEGJ["L"]; hipR, knR, shR = LEGJ["R"]
        hipL.rotation_euler = (R(45), 0, 0); knL.rotation_euler = (R(-50), 0, 0); shL.rotation_euler = (R(5), 0, 0)
        hipR.rotation_euler = (R(-40), 0, R(8)); knR.rotation_euler = (R(-20), 0, 0); shR.rotation_euler = (R(40), 0, 0)
        bpy.context.view_layer.update()
        ank = shL.matrix_world.translation + Vector((0.0, 0.0, 0.04))
        hit_c = ank + Vector((0.06 + BR, 0.0, 0.05))
        kk = (tt - t_rel) / (t_fall - t_rel)
        look2(ank + Vector((0.3, 0.85, 0.1)), ank + Vector((0.08, 0.0, 0.1)), lerp(38, 44, kk), focus=0.9, fstop=3.5)
        if tt > t_hit:
            cam.location += shake(tt, t_hit, 0.012, 0.3)
        if tt < t_hit:
            kb = ease_in((tt - t_rel) / (t_hit - t_rel))
            MYBALL.location = lerpv(hit_c + Vector((0.22, -0.08, 0.55)), hit_c, kb)
        else:
            kb = tt - t_hit
            MYBALL.location = hit_c + Vector((0.12 * kb, 0.35 * kb, 0.05 * math.sin(min(math.pi, kb * 9))))
            MYBALL.location.z = max(BR, MYBALL.location.z)
        MYBALL.rotation_euler = (tt * 2.0, tt * 0.7, 0)
    elif tt < t_floor:                # 넘어짐: 화면이 기울며 뒤로 쓰러져 천장이 보임
        k = (tt - t_fall) / (t_floor - t_fall)
        e = ease_in(min(1, k * 1.2))
        loc = Vector((ME + 0.05 + 0.15 * e, lerp(-0.62, -1.4, e), lerp(1.28, 0.22, e)))
        yaw_look(loc, lerp(0, -18, e), lerp(-55, 70, ease_out(k)), 26, roll=lerp(-6, 28, e))
        if k > 0.85:
            cam.location += shake(tt, t_fall + (t_floor - t_fall) * 0.85, 0.04, 0.25)
        MYBALL.location = ball_spare(tt - t_hit)
    elif tt < t_ceil:                 # 바닥에 누운 채 고개만 들어 레인 쪽: 볼이 가터로 빠짐
        k = smooth((tt - t_floor) / (t_ceil - t_floor))
        loc = Vector((ME + 0.2, -1.5, 0.3))
        look2(loc, (ME + 0.4, 7.5, 0.05), lerp(34, 50, k), roll=24 - 8 * k)
        MYBALL.location = ball_spare(tt - t_hit)
    else:                             # 천장
        k = smooth((tt - t_ceil) / 1.2)
        MYBALL.location = ball_spare(tt - t_hit)
        loc = Vector((ME + 0.2, -1.5, 0.3))
        d = Vector((0.15 * (1 - k), lerp(1.0, 0.12, k), lerp(0.05, 1.0, k))).normalized()
        look2(loc, loc + d, lerp(50, 24, ease_out((tt - t_ceil) / 1.0)), roll=lerp(16, 8, k) + 2 * math.sin(tt * 0.8))


def ball_spare(ta):
    """발목에 맞은 뒤 천천히 굴러가다 오른쪽 가터로"""
    y = -0.3 + 2.4 * ta
    gx = ME + D_GUTTER
    x = ME + 0.15 + (gx - ME - 0.15) * smooth((y - 2.0) / 4.0)
    z = BR - 0.06 * smooth((y - 5.2) / 1.0)
    return Vector((x, y, z))


D_GUTTER = W.LANE_W / 2 + 0.12


def hold_ball(lift, drop=0.0):
    """볼을 가슴 앞에 들고 있음 (화면 아래에 걸침). lift 0..1 로 조금 올라옴, drop 0..1 로 화면 아래로 내려감."""
    drop = max(0.0, min(1.0, drop))
    M = cam_upd()
    c = Vector((0.04, lerp(-0.3, -0.24, lift) - 0.45 * drop, -0.5 + 0.1 * drop))
    MYBALL.location = M @ c
    MYBALL.rotation_mode = "QUATERNION"
    MYBALL.rotation_quaternion = M.to_quaternion() @ Quaternion((1, 0, 0), R(-70))
    arm("L", c + Vector((-0.07, -0.13, 0.04)), Vector((0.45, 0.05, -0.9)).normalized(), Vector((0, -1, 0.1)).normalized(),
        c + Vector((-0.2, -0.32, 0.2)), grip=0.45, thumb=0.4)
    arm("R", c + Vector((0.1, -0.02, 0.1)), Vector((-0.3, 0.1, -0.95)).normalized(), Vector((1, 0.1, 0.1)).normalized(),
        c + Vector((0.22, -0.25, 0.28)), grip=0.55, thumb=0.5)


def hold_left_low():
    pass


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
