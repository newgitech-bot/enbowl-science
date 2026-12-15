"""EP.19 'POV : 볼링 희망편' 1인칭 릴스 애니메이션 (절망편 EP.15 의 짝). 샷 타이밍은 timeline.json(초), 장면 안 시각은 marks.
사용법: python anim_ep19.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100)
환경변수: RW, RH (해상도), SPP (샘플 수)
장소: 하얀 볼링장 world.alley() 기본값(레인 30개·천장 7.5m), 내 레인 16번(x=0). 프로샵 sets.proshop(X=60).
      카운터는 좌석 뒤(y≈-10), 캡슐 이벤트 상자는 그 옆 둥근 받침대 위.
모델: 1인칭 손·팔(앤볼 주황 반팔, 오른손 손목 보호대), detail.person_hd(지공사·여자 볼러·주변 볼러·엔딩의 나),
      pin_hd, pinsetter, ball_return, ball_hd, capsule_box, capsule_hd, note_hd.
장면: open(점수 모니터 X 7개) · shop(지공사가 새 볼 → 손가락 넣기) · f8(라인 미스, 슬로 릴리스, 가터 끝을 타다 포켓)
      · f9(브루클린) · f10a(1번 핀 얇게, 도미노) · f10b(10번 남음 → 메신저 핀) · f10c(슬로모션 → 300 → 두 팔 → 박수)
      · capsule(캡슐 3개 → 쪽지 '최신형 볼 1개 당첨') · girl(여자 볼러 → 나란히 투구, 하트)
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
import sets as S    # noqa: E402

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
xs = W.alley(npc=False)                     # 기본값: 레인 30개, 천장 7.5m, 하얀 톤
ME = 0.0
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
RET = D.ball_return((1.0, -3.9, 0))
SHOP = S.proshop(60.0)
SX = 60.0

# 새 볼 (지공사가 방금 지공): 보라 펄
NEWBALL = D.ball_hd((96, 30, 170), swirl=(255, 120, 220), name="newball")
GIRLBALL = D.ball_hd((40, 170, 190), swirl=(220, 250, 255), name="girlball")

# ---------------- 사람 ----------------
DRILLER = D.person_hd(HIDE, 0.0, shirt=(120, 124, 136), pants=(60, 56, 52), hair=(40, 36, 34),
                      apron=(120, 70, 40), beard=(46, 36, 30), glasses=True, wrist=False)
GIRL = D.person_hd(HIDE, math.pi, shirt=(240, 128, 168), pants=(44, 48, 66), hair=(78, 46, 30),
                   pony=(255, 255, 255), wrist=False, shoes=((250, 250, 250), (60, 150, 220)))
MEP = D.person_hd(HIDE, math.pi, shirt=W.ORANGE, pants=(66, 88, 138), hair=(28, 26, 30), band=W.ORANGE,
                  shoes=((250, 250, 246), (30, 30, 34)))
CROWD = [D.person_hd((-1.7, -5.9, 0), math.pi, shirt=(230, 80, 90), pants=(60, 60, 70), hair=(90, 60, 40), cap=(40, 40, 50)),
         D.person_hd((1.9, -6.1, 0), math.pi, shirt=(90, 170, 120), hair=(30, 30, 34)),
         D.person_hd((-0.5, -6.6, 0), math.pi, shirt=(150, 120, 230), hair=(60, 40, 30)),
         D.person_hd((3.2, -5.7, 0), math.pi, shirt=(240, 190, 60), pants=(50, 52, 60)),
         D.person_hd((-3.1, -6.3, 0), math.pi, shirt=(46, 110, 200), hair=(34, 30, 30))]
CROWD_HOME = [J["root"].location.copy() for J in CROWD]
GIRL_CLAP = Vector((0.75, -5.45, 0))
CROWD_ON = [True]

# ---------------- 카운터 + 캡슐 이벤트 상자 ----------------
CX, CY = -1.9, -9.55
W.box((-4.3, -10.25, 0.52), (3.0, 0.75, 1.04), (250, 250, 252), 0.03)          # 카운터
W.box((-4.3, -9.865, 0.62), (3.0, 0.02, 0.12), W.ORANGE, 0.0, emit=0.6)
W.box((-4.3, -10.25, 1.06), (3.1, 0.85, 0.05), (70, 74, 88), 0.01)
W.box((-3.6, -10.35, 1.25), (0.5, 0.06, 0.34), (24, 26, 34), 0.02)               # 카운터 모니터
for i in range(4):                                                               # 뒤쪽 신발장
    W.box((-4.3, -10.95, 0.5 + i * 0.42), (2.8, 0.3, 0.04), (200, 204, 214), 0.01)
    for j in range(8):
        c = [(240, 240, 236), (30, 30, 34), (220, 60, 50), (60, 120, 220)][(i + j) % 4]
        W.box((-5.5 + j * 0.34, -10.9, 0.58 + i * 0.42), (0.11, 0.26, 0.1), c, 0.02)
CBOX = D.capsule_box((CX, CY, 0))
HOLE = CBOX["hole"]
CCEN = CBOX["center"]

# 손에 쥐는 캡슐 3개 + 쪽지 3장
CAPS = [D.capsule_hd(f"hc{i}") for i in range(3)]
NOTES = [D.note_hd(f"nt{i}") for i in range(3)]
for c in CAPS:
    c["root"].location = HIDE
for n in NOTES:
    n["root"].location = HIDE


# ---------------- 점수 모니터 (X 개수별) ----------------
def score_tex(nx):
    from PIL import Image, ImageDraw, ImageFont
    F = lambda w, s: ImageFont.truetype(os.path.join(W.ROOT, f"fonts/Pretendard-{w}.otf"), s)  # noqa: E731
    im = Image.new("RGB", (640, 360), (20, 40, 90)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 640, 60), fill=(255, 114, 0))
    d.text((20, 8), f"LANE {LANE_NO}", font=F("Black", 40), fill="white")
    d.text((620, 8), "ENBOWL", font=F("Black", 40), fill="white", anchor="ra")
    d.text((20, 70), "PLAYER 1", font=F("Bold", 26), fill=(200, 220, 255))
    x0, fw, y0 = 14, 61, 108
    for f in range(10):
        x = x0 + f * fw
        w = fw + (6 if f == 9 else 0) - 4
        d.rectangle((x, y0, x + w, y0 + 104), outline=(120, 160, 230), width=2)
        d.text((x + w / 2, y0 - 2), str(f + 1), font=F("Bold", 18), fill=(150, 180, 240), anchor="md")
        subs = 3 if f == 9 else 1
        sw = w / subs
        for b in range(subs):
            idx = f if f < 9 else 9 + b                       # 몇 번째 투구인지 (0부터)
            bx = x + b * sw
            d.rectangle((bx, y0, bx + sw, y0 + 46), outline=(120, 160, 230), width=2)
            if idx < nx:
                d.text((bx + sw / 2, y0 + 24), "X", font=F("Black", 34 if subs == 1 else 22),
                       fill=(255, 214, 60), anchor="mm")
        if nx >= f + 3 or (f == 9 and nx >= 12):              # 점수가 정해진 프레임만 누적 점수
            d.text((x + w / 2, y0 + 76), str(30 * (f + 1)), font=F("Black", 24), fill="white", anchor="mm")
    if nx >= 12:
        d.text((320, 290), "300", font=F("Black", 96), fill=(255, 214, 60), anchor="mm")
        d.text((320, 344), "PERFECT GAME", font=F("Black", 26), fill="white", anchor="mm")
    else:
        d.text((24, 300), "STRIKE", font=F("Black", 54), fill=(255, 214, 60), anchor="lm")
        d.text((616, 300), f"X {nx}", font=F("Black", 54), fill="white", anchor="rm")
    p = os.path.join(W.TEX, f"score_ep19_{nx}.png"); im.save(p); return p


MON = {}
for nx in range(7, 13):
    MON[nx] = W.plane((ME, -0.68 - 0.0005 * (nx - 6), 3.1), (1.36, 0.76), W.img_mat(score_tex(nx), 1.4), rot=(R(90), 0, 0))


def show_mon(nx):
    for k, o in MON.items():
        o.hide_render = k != nx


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


def cam_pt(v):
    """카메라 좌표 → 월드"""
    return cam_upd() @ Vector(v)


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
    yb = b[1] if yaw_b is None else yaw_b
    if yaw_b is None:
        while yb - a[1] > 180: yb -= 360
        while yb - a[1] < -180: yb += 360
    return (lerpv(a[0], b[0], k), lerp(a[1], yb, k), lerp(a[2], b[2], k), lerp(a[3], b[3], k), lerp(a[4], b[4], k))


def walkbob(v, t, amt):
    loc = v[0] + Vector((0, 0, bob(t, 1.9, 0.025 * amt)))
    return (loc, v[1], v[2], v[3], v[4] + bob(t, 0.95, 1.5 * amt))


def warp(tt, slow):
    """slow = [실제 시작초, 실제 길이, 배속]. 그 구간만 느리게 흐르는 '동작 시간'으로 바꾼다."""
    if not slow:
        return tt
    s0, dr, f = slow
    if tt < s0:
        return tt
    if tt < s0 + dr:
        return s0 + (tt - s0) * f
    return tt - dr * (1 - f)


# ---------------- 핀 ----------------
def pins_standing(which=None):
    for i, p in enumerate(MYPINS):
        p.rotation_mode = "XYZ"; p.rotation_euler = (0, 0, 0)
        p.location = P0[i] if (which is None or (i + 1) in which) else Vector(HIDE)


def plan_fall(seed, impact, which=range(1, 11), delays=None, tf=(0.25, 0.4), dist=(0.4, 1.1)):
    rr = random.Random(seed)
    out = {}
    for n in which:
        p0 = P0[n - 1]
        d = (p0 - Vector((impact.x, impact.y, 0)))
        d.z = 0
        d = Vector((d.x * 2.2 + rr.uniform(-0.25, 0.25), max(0.25, d.y) + 0.6, 0)).normalized()
        dl = delays[n] if delays and n in delays else 0.02 + 0.22 * (p0 - Vector((impact.x, impact.y, 0))).length
        out[n] = (d, rr.uniform(*dist), dl, rr.uniform(-200, 200), rr.uniform(*tf))
    return out


def pin_pose(i, t, plan_n):
    p = MYPINS[i]
    dvec, dist, delay, spin, tf = plan_n
    p.rotation_mode = "XYZ"
    if t < delay:
        p.location = P0[i]; p.rotation_euler = (0, 0, 0); return
    u = (t - delay) / tf
    k = min(1.0, u)
    slide = dist * ease_out(min(1.0, (t - delay) / 0.9))
    hop = 0.12 * math.sin(math.pi * min(1.0, u * 0.8))
    pos = P0[i] + dvec * slide + Vector((0, 0, hop + 0.06 * smooth(k)))
    if pos.y > L + 0.15:
        pos.z -= min(0.9, (pos.y - L - 0.15) * 2.0)
    axis = Vector((0, 0, 1)).cross(dvec).normalized()
    q = Quaternion((0, 0, 1), R(spin) * ease_out(min(1.0, (t - delay) / 0.9))) @ Quaternion(axis, R(90) * smooth(k))
    p.location = pos; p.rotation_mode = "QUATERNION"; p.rotation_quaternion = q


def pins_fall(t, plan, wobble=()):
    for i in range(10):
        n = i + 1
        if n in plan:
            pin_pose(i, t, plan[n])
        else:
            p = MYPINS[i]
            w = 0.0 if t < 0.15 else R(5) * math.exp(-(t - 0.15) * 1.2) * math.sin((t - 0.15) * 14)
            p.location = P0[i]; p.rotation_mode = "XYZ"; p.rotation_euler = (w * 0.6, -w, 0)


def lay_pin(i, pos, ang_z, roll):
    p = MYPINS[i]
    p.location = pos
    p.rotation_mode = "QUATERNION"
    p.rotation_quaternion = Quaternion((0, 0, 1), ang_z) @ Quaternion((1, 0, 0), R(90)) @ Quaternion((0, 0, 1), roll)


# ---------------- 볼 경로 ----------------
def ball_path(u, x0=0.12, x_bp=0.40, y_bp=12.5, x_end=0.065, y0=0.3):
    """오른손 훅: 바깥으로 밀려 나갔다가 브레이크포인트에서 꺾여 포켓으로. u 0..1 은 거리 비율."""
    y_end = L - 0.86 - 0.12
    y = lerp(y0, y_end, u)
    if y < y_bp:
        k = (y - y0) / (y_bp - y0)
        x = lerp(x0, x_bp, 1 - (1 - k) ** 2)
    else:
        k = (y - y_bp) / (y_end - y_bp)
        x = lerp(x_bp, x_end, k ** 1.7)
    return Vector((ME + x, y, BR))


def place_ball(B, tt, travel, path, spin=9.0):
    u = min(1.0, max(0.0, tt) / travel)
    prev = path(max(0.0, (tt - 1 / FPS) / travel))
    B.rotation_mode = "QUATERNION"
    if tt < travel:
        pos = path(u)
        B.location = pos
        dv = pos - prev
        ax = Vector((0, 0, 1)).cross(dv if dv.length > 1e-6 else Vector((0, 1, 0))).normalized()
        B.rotation_quaternion = Quaternion(ax, -(tt * spin)) @ Quaternion((0, 0, 1), R(30))
    else:
        ta = tt - travel
        B.location = path(1.0) + Vector((-0.08 * ta, 1.6 * ta, -min(0.6, 2.0 * max(0, ta - 0.5))))


# ---------------- 사람 포즈 ----------------
def pose_reset(J, loc, rz):
    J["root"].location = loc; J["root"].rotation_euler = (0, 0, rz)
    for k in ("hips", "chest", "head", "legL", "legR", "kneeL", "kneeR", "shL", "shR", "elL", "elR"):
        J[k].rotation_euler = (0, 0, 0)


def walk_legs(J, t, amp=1.0, f=1.8):
    a = R(24) * amp * math.sin(2 * math.pi * f * t)
    J["legL"].rotation_euler.x = a; J["legR"].rotation_euler.x = -a
    J["kneeL"].rotation_euler.x = R(-18) * amp * max(0, -math.sin(2 * math.pi * f * t))
    J["kneeR"].rotation_euler.x = R(-18) * amp * max(0, math.sin(2 * math.pi * f * t))
    J["shL"].rotation_euler.x = -a * 0.6; J["shR"].rotation_euler.x = a * 0.6


def clap(J, t, ph=0.0):
    """박수: 두 팔을 가슴 앞으로 모아 손뼉"""
    o = 0.5 + 0.5 * math.sin(2 * math.pi * 3.6 * t + ph)
    J["shR"].rotation_euler = (R(-50), 0, R(4 + 9 * o))
    J["shL"].rotation_euler = (R(-50), 0, R(-4 - 9 * o))
    J["elR"].rotation_euler = (R(-70), 0, 0)
    J["elL"].rotation_euler = (R(-70), 0, 0)


def throw_pose(J, k, right=True):
    """3인칭 투구 자세 k 0(어드레스)~1(팔로스루, 슬라이드)"""
    s = "R" if right else "L"
    o = "L" if right else "R"
    sw = keys(k, [(0.0, R(-25)), (0.45, R(55)), (0.8, R(-60)), (1.0, R(-110))])
    J["sh" + s].rotation_euler = (sw, 0, 0)
    J["el" + s].rotation_euler = (R(-15) * smooth((k - 0.7) / 0.3), 0, 0)
    J["sh" + o].rotation_euler = (R(-20) * smooth(k), 0, R(40 * (1 if right else -1)) * smooth((k - 0.5) / 0.5))
    lunge = smooth((k - 0.5) / 0.4)
    J["hips"].rotation_euler.x = R(-14) * lunge
    J["leg" + o].rotation_euler.x = R(-35) * lunge            # 미끄러지는 앞발 (반대쪽 발)
    J["knee" + o].rotation_euler.x = R(45) * lunge
    J["leg" + s].rotation_euler = (R(40) * lunge, 0, R(-18 * (1 if right else -1)) * lunge)
    J["root"].location.z = -0.12 * lunge


# ---------------- 1인칭 볼 들기 ----------------
HELD = Vector((0.04, -0.3, -0.5))


def hold_ball(B, lift=0.0, drop=0.0):
    drop = max(0.0, min(1.0, drop))
    M = cam_upd()
    c = Vector((0.04, lerp(-0.3, -0.24, lift) - 0.45 * drop, -0.5 + 0.1 * drop))
    B.location = M @ c
    B.rotation_mode = "QUATERNION"
    B.rotation_quaternion = M.to_quaternion() @ Quaternion((1, 0, 0), R(-70))
    arm("L", c + Vector((-0.07, -0.13, 0.04)), Vector((0.45, 0.05, -0.9)).normalized(), Vector((0, -1, 0.1)).normalized(),
        c + Vector((-0.2, -0.32, 0.2)), grip=0.45, thumb=0.4)
    arm("R", c + Vector((0.1, -0.02, 0.1)), Vector((-0.3, 0.1, -0.95)).normalized(), Vector((1, 0.1, 0.1)).normalized(),
        c + Vector((0.22, -0.25, 0.28)), grip=0.55, thumb=0.5)


def raise_arms(k, pump=0.0):
    """두 팔 번쩍 (주먹). k 0→1 로 올라옴"""
    for nm, s in (("R", 1), ("L", -1)):
        y = lerp(-0.45, 0.1 + 0.025 * pump, ease_out(k))
        w = Vector((s * lerp(0.2, 0.125, k), y, -0.6))
        arm(nm, w, Vector((s * 0.1, 1.0, -0.2)).normalized(), Vector((0, 0.2, 1.0)).normalized(),
            w + Vector((s * 0.16, -0.32, 0.12)), grip=1.0, thumb=0.9)


# ---------------- 장면 ----------------
def scene_of(t):
    for name, a, b in SHOTS:
        if a <= t < b:
            return name, t - a, b - a
    name, a, b = SHOTS[-1]
    return name, t - a, b - a


def mark(name, key, default):
    return MK.get(name, {}).get(key, default)


def reset_all():
    hide_arms()
    pins_standing()
    MYPS["deck"].location.z = 0.75; MYPS["sweep"].location.z = 0.6
    for B in (NEWBALL, GIRLBALL):
        B.location = HIDE; B.rotation_mode = "XYZ"; B.rotation_euler = (0, 0, 0)
    pose_reset(DRILLER, HIDE, 0.0)
    pose_reset(GIRL, HIDE, math.pi)
    pose_reset(MEP, HIDE, math.pi)
    D.face_hd(GIRL, "smile")
    for J, h in zip(CROWD, CROWD_HOME):
        pose_reset(J, h if CROWD_ON[0] else Vector(HIDE), math.pi)
    for c in CAPS:
        c["root"].location = HIDE; c["top"].location = (0, 0, 0); c["bot"].location = (0, 0, 0)
        c["top"].rotation_euler = (0, 0, 0); c["bot"].rotation_euler = (0, 0, 0)
    for n in NOTES:
        n["root"].location = HIDE; D.unfold(n, 0.0)
    cam.data.dof.use_dof = False


START = Vector((ME + 0.02, -4.25, 1.62))
MVLOC = Vector((ME + 0.08, -2.9, 1.6))
MV = vt(MVLOC, (ME, -0.68, 3.08), 31, -2)
REL = vt(Vector((ME + 0.12, -0.35, 1.2)), (ME + 0.15, 6.0, 0.15), 26, -6)


def nx_now(name, tt):
    """지금 모니터에 찍힌 X 개수"""
    base = {"open": 7, "shop": 7, "f8": 7, "f9": 8, "f10a": 9, "f10b": 10, "f10c": 11}.get(name, 12)
    pop = mark(name, "pop", None)
    if pop is not None and tt >= pop:
        base += 1
    return base


def frame(f):
    t = f / FPS
    name, tt, dur = scene_of(t)
    CROWD_ON[0] = name in ("f10c", "open", "f8", "f9", "f10a", "f10b")
    reset_all()
    show_mon(nx_now(name, tt))
    if name == "open":
        scene_open(tt, dur)
    elif name == "shop":
        scene_shop(tt, dur)
    elif name in THROW:
        scene_throw(name, tt, dur)
    elif name == "capsule":
        scene_capsule(tt, dur)
    else:
        scene_girl(tt, dur)


# ---------------- 0. 시작: 점수 모니터 X 7개 ----------------
def scene_open(tt, dur):
    # 모니터를 올려다보다(망원에서 살짝 풀림) 레인 쪽으로 고개를 내림
    k = smooth(tt / dur)
    v0 = vt(MVLOC + Vector((0, 0.05, 0)), (ME, -0.68, 3.1), 34, 0)
    v1 = vt(MVLOC + Vector((0, -0.15, 0)), (ME, -0.68, 3.0), 29, -2)
    set_view(mix(v0, v1, smooth(tt / (dur * 0.9))))
    cam.location += Vector((0, 0, bob(tt, 0.4, 0.006)))
    _ = k


# ---------------- 1. 프로샵: 지공사가 새 볼을 건넴 → 손가락 넣기 ----------------
def ball_frame(B, center, toward, up=Vector((0, 0, 1))):
    """볼 구멍(-y 로컬)이 toward 쪽을 보게"""
    y = -(Vector(toward) - Vector(center)).normalized()
    z = (up - y * up.dot(y)).normalized()
    x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(center)
    B.rotation_mode = "QUATERNION"
    B.rotation_quaternion = M.to_quaternion(); B.location = Vector(center)
    return x, y, z


def scene_shop(tt, dur):
    m = MK.get("shop", {})
    t_off, t_take, t_in = m.get("offer", 0.9), m.get("take", 2.6), m.get("insert", 3.4)
    DP = Vector((SX - 1.55, 2.05, 0))
    pose_reset(DRILLER, DP, 0.0)
    CAM = Vector((SX - 1.48, 0.62, 1.6))
    chest = Vector((SX - 1.55, 1.86, 1.2))
    offer = Vector((SX - 1.52, 1.3, 1.22))
    # 지공사: 가슴 앞에 든 볼을 앞으로 내밈
    k = smooth((tt - 0.2) / (t_off - 0.2 + 0.4))
    for nm in ("R", "L"):
        DRILLER["sh" + nm].rotation_euler = (R(lerp(-35, -62, k)), 0, R((14 if nm == "R" else -14) * (1 - k * 0.4)))
        DRILLER["el" + nm].rotation_euler = (R(lerp(-75, -28, k)), 0, 0)
    DRILLER["head"].rotation_euler.x = R(-6)
    if tt < t_take:
        c = lerpv(chest, offer, k) + Vector((0, 0, 0.01 * math.sin(tt * 2)))
        ball_frame(NEWBALL, c, CAM + Vector((0, 0, 0.3)))
        v = vt(CAM, (SX - 1.53, 1.6, 1.38), lerp(30, 34, smooth(tt / t_take)))
        set_view(v)
        if tt > t_take - 0.6:                        # 내 두 손이 화면 아래에서 올라옴
            kk = smooth((tt - (t_take - 0.6)) / 0.6)
            for nm, s in (("L", -1), ("R", 1)):
                w = Vector((s * 0.16, lerp(-0.55, -0.32, kk), -0.55))
                arm(nm, w, Vector((s * -0.3, 0.6, -0.75)).normalized(), Vector((s * 0.6, -0.3, 0.3)).normalized(),
                    w + Vector((s * 0.12, -0.3, 0.25)), grip=0.2, thumb=0.4)
        return
    # 볼을 받아 손가락을 넣음: 볼을 가슴 앞으로 가져와 내려다봄 (구멍이 나를 봄)
    kt = smooth((tt - t_take) / 0.7)
    v_a = vt(CAM, (SX - 1.53, 1.6, 1.38), 34)
    v_b = vt(CAM, (SX - 1.5, 1.6, 1.12), 34, 2)
    set_view(mix(v_a, v_b, kt))
    M = cam_upd(); Rm = M.to_3x3()
    hc = Vector((0.0, -0.16, -0.56))                      # 카메라 좌표의 볼 자리
    held = M @ hc
    c = lerpv(offer, held, kt)
    hdir = (-hc).normalized()                           # 구멍 방향 (카메라 쪽)
    x, y, z = ball_frame(NEWBALL, c, c + Rm @ hdir, up=Rm @ Vector((0, 1, 0)))
    cl = M.inverted() @ c                                 # 지금 볼 가운데 (카메라 좌표)
    # 왼손: 볼 아래에서 받침
    lw = cl + Vector((-0.06, -0.15, 0.02))
    arm("L", lw, Vector((0.35, 0.1, -0.9)).normalized(), Vector((-0.2, -1, 0.1)).normalized(),
        lw + Vector((-0.2, -0.22, 0.25)), grip=0.45, thumb=0.3)
    # 오른손: 위에서 손가락을 구멍으로 (가운데·약지 → 위 두 구멍, 엄지 → 아래 구멍)
    ins = smooth((tt - t_in + 0.6) / 0.6)
    depth = lerp(0.27, 0.17, ins)
    rw = cl + hdir * depth + Vector((0.035, 0.05, 0.0))
    arm("R", rw, (-hdir + Vector((0, -0.15, 0))).normalized(), Vector((0.1, 0.9, -0.4)).normalized(),
        rw + Vector((0.2, -0.24, 0.1)), grip=lerp(0.05, 0.25, ins), thumb=0.15)
    if tt > t_in:                                   # 들어간 뒤: 살짝 들어 올려 봄
        NEWBALL.location += Rm @ Vector((0, 0.03 * smooth((tt - t_in) / 0.6), 0))


# ---------------- 2~6. 투구 ----------------
THROW = {
    # x_cam: 서는 자리, path: 볼 경로, travel: 볼이 핀까지 걸리는 시간(동작 시간)
    "f8": dict(x_cam=-0.42, path=dict(x0=-0.3, x_bp=0.47, y_bp=14.2, x_end=0.065), travel=2.3, crash="all", seed=8),
    "f9": dict(x_cam=0.02, path=dict(x0=0.12, x_bp=0.36, y_bp=11.0, x_end=-0.07), travel=2.1, crash="brooklyn", seed=9),
    "f10a": dict(x_cam=0.02, path=dict(x0=0.12, x_bp=0.40, y_bp=13.0, x_end=0.15), travel=2.1, crash="domino", seed=10),
    "f10b": dict(x_cam=0.02, path=dict(x0=0.12, x_bp=0.40, y_bp=12.5, x_end=0.065), travel=2.1, crash="messenger", seed=11),
    "f10c": dict(x_cam=0.02, path=dict(x0=0.12, x_bp=0.40, y_bp=12.5, x_end=0.065), travel=2.1, crash="all", seed=12),
}
DOMINO = {1: 0.0, 3: 0.02, 6: 0.1, 10: 0.2, 2: 0.32, 5: 0.5, 4: 0.62, 8: 0.78, 7: 0.92, 9: 1.12}


def crash_pins(kind, t, seed):
    head = Vector((ME, P0[0].y))
    if kind == "all":
        pins_fall(t, plan_fall(seed, Vector((ME + 0.06, P0[0].y - 0.1))))
    elif kind == "brooklyn":
        pl = plan_fall(seed, Vector((ME - 0.06, P0[0].y - 0.1)))
        pins_fall(t, pl)
    elif kind == "domino":
        pl = plan_fall(seed, Vector((ME + 0.1, P0[0].y)), delays=DOMINO, tf=(0.42, 0.55), dist=(0.25, 0.55))
        for n in (1, 2, 4, 7, 5, 8):          # 왼쪽 뒤로 차례로 넘어감
            d, ds, dl, sp, tf = pl[n]
            pl[n] = (Vector((-0.55, 1.0, 0)).normalized(), ds, dl, sp * 0.3, tf)
        pins_fall(t, pl)
    elif kind == "messenger":
        pl = plan_fall(seed, Vector((ME + 0.06, P0[0].y - 0.1)), which=[1, 2, 3, 5, 6, 7, 8, 9])
        pins_fall(t, pl, wobble=(10,))
        # 4번 핀: 왼쪽 벽(킥백)으로 튕겼다가 누운 채 데크를 가로질러 10번으로
        i4, i10 = 3, 9
        a, b = P0[i4], P0[i10]
        t_hit = MSG_HIT
        if t < 0.08:
            MYPINS[i4].location = a
        elif t < 0.38:
            k = ease_out((t - 0.08) / 0.3)
            lay_pin(i4, lerpv(a, (ME - 0.6, a.y + 0.2, 0.06), k) + Vector((0, 0, 0.1 * math.sin(math.pi * k))), R(90) * k, t * 8)
        elif t < t_hit + 0.6:
            k = (t - 0.38) / (t_hit - 0.38)
            p = lerpv((ME - 0.6, a.y + 0.2, 0.06), (b.x - 0.1, b.y - 0.02, 0.06), min(1.0, k))
            if k > 1:
                p = lerpv((b.x - 0.1, b.y - 0.02, 0.06), (ME + 0.75, b.y + 0.25, 0.06), ease_out((t - t_hit) / 0.6))
            lay_pin(i4, p, R(90) + t * 9, t * 14)
        else:
            lay_pin(i4, Vector((ME + 0.75, b.y + 0.25, 0.06)), R(90), 0)
        if t >= t_hit:
            pin_pose(i10, t - t_hit, (Vector((0.6, 0.8, 0)).normalized(), 0.45, 0.0, 120, 0.3))
        else:
            w = 0.0 if t < 0.15 else R(9) * math.exp(-(t - 0.15) * 0.9) * math.sin((t - 0.15) * 11)
            MYPINS[i10].location = b; MYPINS[i10].rotation_mode = "XYZ"; MYPINS[i10].rotation_euler = (w * 0.5, w, 0)
    _ = head


MSG_HIT = 1.35


def scene_throw(name, tt, dur):
    cfg = THROW[name]
    m = MK.get(name, {})
    mt = warp(tt, m.get("slow"))
    D_, A_ = m.get("down", 0.45), m.get("app", 0.9)
    rel = D_ + A_
    T = m.get("T", cfg["travel"])
    hit = rel + T
    mon = m.get("mon_m", hit + 1.6)                    # 모니터로 돌아보는 시각(동작 시간)
    xc = cfg["x_cam"]
    st = Vector((ME + xc, -4.25, 1.62))
    V_L = vt(st, (ME + xc * 0.3, L - 0.5, 0.6), 32)
    rel_v = vt(Vector((ME + xc * 0.9 + 0.1, -0.35, 1.2)), (ME + 0.15, 6.0, 0.15), 26, -6)
    path = lambda u: ball_path(u, **cfg["path"])  # noqa: E731
    pre_v = m.get("from", "mon")
    if mt < D_:                                        # 모니터(또는 프로샵 컷)에서 레인으로 시선을 내림, 볼은 이미 손에
        if pre_v == "cut":
            v = mix(vt(st, (ME + xc * 0.3, L - 0.5, 0.2), 30), V_L, smooth(mt / D_))
        else:
            v = mix(MV, V_L, smooth(mt / D_))
        set_view(v)
        hold_ball(NEWBALL, 0.0, 1 - smooth(mt / D_))
        return
    if mt < rel:                                        # 어프로치
        k = smooth((mt - D_) / A_)
        set_view(walkbob(mix(V_L, rel_v, k), mt, math.sin(math.pi * k) * 1.2))
        if k < 0.55:
            hold_ball(NEWBALL, 0.0, smooth((k - 0.25) / 0.3))
        return
    ta = mt - rel                                        # 릴리스 이후
    path0 = path(0.0)
    place_ball(NEWBALL, ta, T, path)
    if ta >= T:
        crash_pins(cfg["crash"], ta - T, cfg["seed"])
    FT = vt(Vector((ME + xc * 0.9 + 0.1, -0.45, 1.38)), (ME + 0.15, 11.0, 0.15), 26, -2)
    ZP = vt(Vector((ME + 0.1, -0.5, 1.4)), (ME + 0.02, L - 0.4, 0.25), 110)
    tgt10 = P0[9] + Vector((-0.25, 0.1, 0.22))
    CP = vt(Vector((ME + 0.1, -0.52, 1.4)), tgt10 if cfg["crash"] == "messenger" else (ME, L - 0.45, 0.2),
            150 if cfg["crash"] == "messenger" else 140)
    if mt < mon:
        if ta < T * 0.45:                                # 팔로스루
            k = smooth(ta / 0.6)
            set_view(mix(rel_v, FT, k))
            wrist = Vector((lerp(0.16, 0.1, k), lerp(-0.3, 0.06, k), -0.55))
            arm("R", wrist, Vector((0.05, 0.75, -0.6)).normalized(), Vector((0.3, -0.2, 0.9)).normalized(),
                wrist + Vector((0.14, -0.3, 0.2)), grip=0.25, thumb=0.2)
        elif ta < T + 0.35:                              # 시선 그대로 핀으로 당겨 봄
            k = smooth((ta - T * 0.45) / (T * 0.55))
            set_view(mix(FT, ZP, k))
            if k < 0.4:
                kk = smooth(1 - k / 0.4)
                wrist = Vector((0.1, lerp(-0.5, 0.06, kk), -0.55))
                arm("R", wrist, Vector((0.05, 0.75, -0.6)).normalized(), Vector((0.3, -0.2, 0.9)).normalized(),
                    wrist + Vector((0.14, -0.3, 0.2)), grip=0.25, thumb=0.2)
            cam.location += shake(ta, T, 0.004, 0.3)
        else:                                            # 더 당겨 봄 (메신저는 10번 핀 쪽)
            set_view(mix(ZP, CP, smooth((ta - T - 0.35) / 0.7)))
            cam.location += shake(ta, T, 0.003, 0.3)
        return
    # 컷: 점수 모니터 (X 하나 늘어남), 살짝 당겨 봄
    k = smooth((mt - mon) / 0.9)
    MVW = vt(MVLOC + Vector((0, -0.1, -0.05)), (ME, -0.68, 3.08), 27, -2)
    if name != "f10c":
        set_view(mix(MVW, MV, ease_out((mt - mon) / 0.5)))
        return
    # 10프레임 마지막: 300 → 두 팔 번쩍 → 뒤돌아 박수
    t_arms, t_turn = m.get("arms_m", mon + 1.6), m.get("turn_m", mon + 3.6)
    if mt < t_turn:
        v = mix(MVW, MV, ease_out((mt - mon) / 0.5))
        if mt > t_arms:
            v = mix(v, vt(MVLOC + Vector((0, 0, 0.05)), (ME, -0.68, 3.25), 34, 0), smooth((mt - t_arms) / 0.5))
        set_view(v)
        if mt > t_arms:
            raise_arms(smooth((mt - t_arms) / 0.35), math.sin((mt - t_arms) * 9))
        cam.location += shake(mt, t_arms, 0.01, 0.4)
    else:
        kk = smooth((mt - t_turn) / 0.9)
        vb = view(MVLOC + Vector((0, -0.2, 0)), 180, -6, 28, 0)
        v0 = vt(MVLOC + Vector((0, 0, 0.05)), (ME, -0.68, 3.25), 34, 0)
        set_view(mix(v0, vb, kk, yaw_b=180 if v0[1] >= 0 else -180))
        if kk < 0.5:
            raise_arms(1 - smooth(kk / 0.5))
        for j, J in enumerate(CROWD):
            clap(J, mt, j * 1.3)
            J["head"].rotation_euler.x = R(6)
        pose_reset(GIRL, GIRL_CLAP, math.pi)
        clap(GIRL, mt, 0.7)
        D.face_hd(GIRL, "happy")


# ---------------- 7. 캡슐 이벤트 ----------------
CAM_C = Vector((CX + 0.08, CY + 1.45, 1.62))


def scene_capsule(tt, dur):
    m = MK["capsule"]
    t0s = m["caps"]           # 캡슐 i 를 꺼내기 시작하는 시각
    durs = m["cdur"]          # 캡슐 하나에 걸리는 시간
    t_fan = m["fan"]
    V_BOX = vt(CAM_C, (CX, CY, 1.12), 30)
    V_HOLE = vt(CAM_C + Vector((0, -0.1, -0.08)), HOLE + Vector((0, 0, -0.03)), 34, 2)
    V_NOTE = view(CAM_C + Vector((0, -0.05, 0)), aim(CAM_C, (CX, CY, 1.12))[0], -18, 30, 0)
    if tt < t0s[0]:                                     # 걸어와 상자 앞에 섬
        k = smooth(tt / max(0.1, t0s[0]))
        v = mix(vt(CAM_C + Vector((1.2, 1.1, 0)), (CX, CY, 1.2), 26), V_BOX, k)
        set_view(walkbob(v, tt, (1 - k)))
        return
    done = 0
    for i in range(3):
        if tt >= t0s[i]:
            done = i
    i = done
    u = tt - t0s[i]
    dd = durs[i]
    # 이미 펼친 쪽지는 왼손에 모아 쥠 (화면 왼쪽 아래)
    def stack(upto, fan=0.0):
        for j in range(upto):
            n = NOTES[j]
            M = cam_upd()
            base = Vector((-0.17 + 0.035 * j * (1 + 2 * fan), -0.25 + 0.015 * j, -0.5 + 0.01 * j))
            n["root"].matrix_world = M @ (Matrix.Translation(base) @ Matrix.Rotation(R(-90), 4, "X")
                                          @ Matrix.Rotation(R(-8 + 12 * j * (0.3 + fan)), 4, "Y"))
            D.unfold(n, 1.0)
    if tt >= t_fan:                                     # 쪽지 3장을 손에 펼쳐 든 장면
        k = smooth((tt - t_fan) / 0.6)
        set_view(V_NOTE)
        M = cam_upd()
        for j in range(3):
            n = NOTES[j]
            ang = R(lerp(0, (j - 1) * 14, k))
            base = Vector((lerp(-0.17, 0.0, k) + (j - 1) * 0.052 * k, lerp(-0.25, -0.06, k) - abs(j - 1) * 0.012 * k,
                           lerp(-0.5, -0.56, k) + 0.004 * j))
            n["root"].matrix_world = M @ (Matrix.Translation(base) @ Matrix.Rotation(-ang, 4, "Z")
                                          @ Matrix.Rotation(R(-90), 4, "X"))
            D.unfold(n, 1.0)
        for nm, s in (("L", -1), ("R", 1)):
            w = Vector((s * lerp(0.15, 0.17, k), lerp(-0.33, -0.17, k), -0.47))
            arm(nm, w, Vector((-s * 0.2, 0.9, -0.3)).normalized(), Vector((0, -0.3, 1)).normalized(),
                w + Vector((s * 0.1, -0.3, 0.15)), grip=0.75, thumb=0.6)
        return
    stack(i)
    # 단계: 손 넣기(0~a) → 꺼내기(a~b) → 눈앞으로(b~c) → 돌려 열기(c~d) → 쪽지 펼치기(d~e) → 왼손에 모음(e~dd)
    a, b, c_, d_, e_ = [dd * x for x in (0.22, 0.36, 0.5, 0.64, 0.86)]
    hole = HOLE
    inside = CCEN + Vector((0.05 * (i - 1), -0.02, 0.02))
    if u < c_:
        k = smooth(u / 0.3) if i == 0 else 1.0
        set_view(mix(V_BOX, V_HOLE, k))
    else:
        set_view(mix(V_HOLE, V_NOTE, smooth((u - c_) / 0.3)))
    cam.location += Vector((0, 0, bob(tt, 0.5, 0.004)))
    cp = CAPS[i]
    M = cam_upd()
    eye = M @ Vector((0.02, -0.06, -0.38))
    if u < a:                                            # 오른손이 구멍으로 들어감
        k = smooth(u / a)
        w = lerpv(hole + Vector((0.12, 0.42, -0.05)), inside, k)
        grip = 0.15
    elif u < b:                                          # 하나 쥐고 빼냄
        k = smooth((u - a) / (b - a))
        w = lerpv(inside, hole + Vector((0.05, 0.35, 0.0)), k)
        grip = 0.75
    elif u < c_:                                         # 눈앞으로
        k = smooth((u - b) / (c_ - b))
        w = lerpv(hole + Vector((0.05, 0.35, 0.0)), eye + Vector((0.07, 0, -0.06)), k)
        grip = 0.75
    else:
        w = eye + Vector((0.07, 0, -0.06))
        grip = 0.7
    if u < c_:
        fd = (hole - w); fd.z = 0
        fd = (fd.normalized() * 0.8 + Vector((0, 0, -0.35))).normalized() if fd.length > 1e-4 else Vector((0, -1, -0.3)).normalized()
        arm("R", w, fd, Vector((0.3, 0, 1)).normalized(), w + Vector((0.22, 0.26, -0.12)), grip=grip, thumb=0.5, world=True)
        if u >= a:
            cp["root"].location = ARM["R"]["H"].matrix_world @ Vector((0, -0.02, -0.11))
        return
    # 눈앞: 양손으로 캡슐을 반으로 돌려 엶 → 쪽지
    open_k = smooth((u - c_) / (d_ - c_))
    cen = eye
    cp["root"].location = cen
    cp["root"].rotation_euler = (R(80), R(10), 0)
    sep = 0.06 * open_k
    cp["top"].location = (0, 0, sep); cp["bot"].location = (0, 0, -sep)
    cp["top"].rotation_euler = (0, 0, R(120) * open_k)
    if u < e_:
        bpy.context.view_layer.update()
        tw = cp["top"].matrix_world.translation; bw = cp["bot"].matrix_world.translation
        if open_k > 0.95:                                # 열리면 반쪽은 화면 밖으로, 쪽지가 펼쳐짐
            ko = smooth((u - d_) / (e_ - d_))
            cp["root"].location = cen + Vector((0, 0, -0.5 * ko))
            n = NOTES[i]
            n["root"].matrix_world = M @ (Matrix.Translation(Vector((0.0, lerp(-0.07, -0.05, ko), lerp(-0.36, -0.33, ko))))
                                          @ Matrix.Rotation(R(-90), 4, "X") @ Matrix.Rotation(R(lerp(30, 0, ko)), 4, "Z"))
            D.unfold(n, ko)
            for nm, s in (("L", -1), ("R", 1)):
                ww = M @ Vector((s * lerp(0.03, 0.095, ko), lerp(-0.1, -0.08, ko), -0.36))
                arm(nm, ww, (M.to_3x3() @ Vector((-s * 0.2, 0.9, -0.3))).normalized(), (M.to_3x3() @ Vector((0, 0, 1))).normalized(),
                    M @ Vector((s * 0.2, -0.42, -0.22)), grip=0.7, thumb=0.6, world=True)
        else:
            for nm, p in (("L", tw), ("R", bw)):
                s = -1 if nm == "L" else 1
                ww = p + (M.to_3x3() @ Vector((s * 0.05, -0.05, 0.03)))
                arm(nm, ww, (M.to_3x3() @ Vector((-s * 0.6, 0.6, -0.5))).normalized(), (M.to_3x3() @ Vector((s * 0.2, 0.1, 1))).normalized(),
                    M @ Vector((s * 0.22, -0.4, -0.2)), grip=0.8, thumb=0.6, world=True)
        return
    # 펼친 쪽지를 왼쪽 아래로 모음
    cp["root"].location = HIDE
    ko = smooth((u - e_) / (dd - e_))
    n = NOTES[i]
    src = Vector((0.0, -0.05, -0.33)); dst = Vector((-0.17 + 0.035 * i, -0.25 + 0.015 * i, -0.5 + 0.01 * i))
    n["root"].matrix_world = M @ (Matrix.Translation(lerpv(src, dst, ko)) @ Matrix.Rotation(R(-90), 4, "X")
                                  @ Matrix.Rotation(R(-8 + 12 * i * 0.3) * ko, 4, "Y"))
    D.unfold(n, 1.0)


# ---------------- 8. 그리고... ----------------
def scene_girl(tt, dur):
    m = MK["girl"]
    t_say, t_dots, t_fin = m["say"], m["dots"], m["final"]
    if tt < t_fin:
        # 상자 앞에서 오른쪽을 돌아보면 여자 볼러가 다가옴
        stop = Vector((CX + 1.45, CY + 2.95, 0))
        a = Vector((CX + 3.6, CY + 3.3, 0))
        kw = smooth(tt / max(0.6, t_say - 0.3))
        pos = lerpv(a, stop, kw)
        face_dir = (CAM_C - pos); face_dir.z = 0
        rz = math.atan2(face_dir.x, -face_dir.y)
        pose_reset(GIRL, pos, rz)
        if kw < 0.98:
            walk_legs(GIRL, tt, 1.0 - kw)
        GIRL["shR"].rotation_euler = (R(12), 0, R(-8)); GIRL["shL"].rotation_euler = (R(12), 0, R(8))   # 손은 뒤로
        GIRL["elR"].rotation_euler = (R(-20), 0, 0); GIRL["elL"].rotation_euler = (R(-20), 0, 0)
        GIRL["head"].rotation_euler = (R(-6), 0, R(-8))
        GIRL["pony"].rotation_euler.x = R(10) * math.sin(tt * 6) * (1 - kw)
        D.face_hd(GIRL, "shy")
        v0 = vt(CAM_C, (CX, CY, 1.12), 30)
        v1 = vt(CAM_C, stop + Vector((0, 0, 1.3)), 40)
        k = smooth(tt / 0.8)
        v = mix(v0, v1, k)
        if tt > t_dots:                                  # '......!' 살짝 당겨 봄
            kz = smooth((tt - t_dots) / 0.5)
            v = mix(v, vt(CAM_C, stop + Vector((0, 0, 1.5)), 58), kz)
        set_view(v)
        # 쪽지 쥔 왼손이 화면 아래쪽에 살짝
        return
    # 엔딩: 둘이 같은 레인에서 나란히 투구 (뒤에서 본 3인칭) + 하트
    u = tt - t_fin
    T_app = 1.3
    for J, x0, B in ((MEP, ME - 0.28, NEWBALL), (GIRL, ME + 0.3, GIRLBALL)):
        y = lerp(-3.4, -0.95, smooth(u / T_app))
        pose_reset(J, Vector((x0, y, 0)), math.pi)
        if u < T_app * 0.75:
            walk_legs(J, u, 0.8)
        k = smooth((u - 0.2) / (T_app + 0.2))
        throw_pose(J, k)
        bpy.context.view_layer.update()
        if u < T_app + 0.05:
            B.location = J["handR"]["root"].matrix_world @ Vector((0, 0, -0.12))
        else:
            ta = u - T_app - 0.05
            path = (lambda q, xx=x0: Vector((xx + 0.05 + 0.05 * q, lerp(-0.6, L - 1.0, q), BR)))
            place_ball(B, ta, 2.6, path)
        if u > T_app + 0.9:                              # 서로 돌아봄
            kh = smooth((u - T_app - 0.9) / 0.5)
            J["head"].rotation_euler.z = R(28) * kh * (1 if J is MEP else -1)
    pins_standing()
    if u > T_app + 2.65:
        pins_fall(u - T_app - 2.65, plan_fall(19, Vector((ME, P0[0].y - 0.1))))
    D.face_hd(GIRL, "happy")
    loc = Vector((ME + 0.05, -6.2, 1.75))
    k = smooth(u / 3.0)
    look2(loc + Vector((0, 0.6 * k, -0.1 * k)), (ME, 2.0, 0.9), lerp(30, 34, k), roll=0)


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
