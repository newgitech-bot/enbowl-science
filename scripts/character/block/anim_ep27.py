"""EP.27 새해 인사 릴스 '핀들의 세배'. 샷 타이밍은 timeline.json(초).
  vow      한복 핀 10개의 다짐 (낮은 광각 → 앞장선 핀 얼굴 망원 → 다 같이 폴짝)
  omen     핀 등 뒤로 보이는 한복 앤볼 → 식은땀 핀들 옆 망원 → 여유 부리는 10번 핀
  throw    앤볼 투구 → 볼 뒤를 따라가는 낮은 카메라, 비명 → 와장창 (10번 핀만 휘청하다 버팀)
  alone    조용한 핀 덱에 혼자 선 10번 핀
  bow      넘어진 줄 알았던 9개가 줄 맞춰 세배 → 10번 핀도 눈치 보다 꾸벅, 콰당 = 스트라이크
  summary  앤볼과 핀들이 다 같이 화면 보고 세배 (인사 문구는 compose 의 greet)
사용법: python anim_ep27.py TIMELINE.json OUT_DIR "0,30,60-65"  (RW, RH, SPP) / 세 번째 인자 thumb
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W     # noqa: E402
import sets as S      # noqa: E402
import detail as D    # noqa: E402
import pin_folk as F  # noqa: E402

R = math.radians; FPS = 24; L = W.L
tl = json.load(open(sys.argv[1])); OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], s["start"], s["end"]) for s in tl["shots"]]
HIDE = (0, 0, -9)


def smooth(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def back(x):
    """살짝 지나쳤다 돌아오는 움직임"""
    x = min(1.0, max(0.0, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


bpy.ops.wm.read_factory_settings(use_empty=True)
SET = os.environ.get("SET") or tl.get("set", "white")      # white(기본 볼링장) / hall(대청마루) / yard(한옥 마당)
if SET == "white":
    W.alley()
    HK = None
else:
    import hanok
    HK = hanok.hanok(SET)


def _cover():
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        x = [v.x for v in bb]; y = [v.y for v in bb]; z = [v.z for v in bb]
        if min(x) < 0.9 and max(x) > -0.9 and min(y) < 18.8 and max(y) > 16.9 and max(z) > 0.5 and min(z) < 6:
            out.append(o)
    return out


COVER = HK["cover"] if HK else _cover()
for dx in (-2, 2):
    D.pin_set_hd(dx * 1.0, tag=f"n{dx}")
PF = [F.PinFolk(i) for i in range(10)]
sp = .3048
PP = [Vector((xx * sp, L - .86 + r * sp * .866, 0)) for r, row in enumerate([[0], [-.5, .5], [-1, 0, 1], [-1.5, -.5, .5, 1.5]]) for xx in row]
CX, CY = 0.0, L - .86 + 1.5 * sp * .866

# 앤볼: 기존 캐릭터 + 남색 배자(조끼)·금선·동정·고름, 하늘색 바지
EN = W.character(HIDE, math.pi, "smile", shirt=W.ORANGE, hair="band", pants=(120, 178, 224))
h = EN["hips"]
W.box((0, 0, .215), (.53, .37, .43), (38, 48, 104), .03, P=h)
W.box((0, -.187, .20), (.09, .014, .44), W.ORANGE, .0, P=h)
for k in (-1, 1):
    W.box((.055 * k, -.190, .20), (.014, .014, .43), (250, 206, 80), .003, P=h)
    W.box((.052 * k, -.198, .385), (.035, .016, .13), (255, 255, 255), .005, P=h, rot=(0, R(33 * k), 0))
W.box((0, 0, .010), (.536, .376, .022), (250, 206, 80), .005, P=h)
W.sphere((.0, -.205, .27), .030, (206, 46, 60), P=h, seg=16)
W.box((.030, -.202, .17), (.034, .014, .17), (206, 46, 60), .006, P=h, rot=(0, R(-9), 0)); W.box((-.022, -.202, .19), (.032, .014, .13), (206, 46, 60), .006, P=h, rot=(0, R(9), 0))
EF = [None]


def eface(k):
    if EF[0] != k:
        W.set_face(EN, k); EF[0] = k


BALL = W.ball((52, 60, 140), r=.15)
# 색종이
rnd = random.Random(5); CONF = []
for i in range(130):
    c = rnd.choice([(255, 90, 90), (255, 214, 60), (90, 200, 130), (90, 160, 255), (255, 140, 40), (230, 110, 200)])
    o = W.box(HIDE, (.030, .018, .002), c, 0, .6); CONF.append((o, [rnd.uniform(-1, 1) for _ in range(8)]))
if not HK:
    W.lights_world()
key = bpy.data.lights.new("pinkey", "AREA"); key.size = 1.6; key.energy = 26; key.color = (1, .95, .86)
KEY = bpy.data.objects.new("pinkey", key); W.coll().objects.link(KEY)
if HK:
    key.energy = HK["key"]
KEY.location = (.7, L - 3.2, 2.3); KEY.rotation_mode = "QUATERNION"; KEY.rotation_quaternion = (Vector((CX, CY, .2)) - KEY.location).to_track_quat("-Z", "Y")
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 20)))
CAM = W.camera(35); CAM.data.clip_start = .02


def look(loc, tgt, lens, roll=0.0, focus=None, fstop=2.8):
    W.look(CAM, loc, tgt, lens)
    if roll:
        CAM.rotation_quaternion = CAM.rotation_quaternion @ Quaternion((0, 0, 1), R(roll))
    CAM.data.dof.use_dof = focus is not None
    if focus is not None:
        CAM.data.dof.focus_distance = focus; CAM.data.dof.aperture_fstop = fstop


def whip(tc, amp, d=.16):
    return amp * (1 - smooth(tc / d))


def cut(t, marks):
    c = 0; t0 = 0
    for m in marks:
        if t >= m:
            c += 1; t0 = m
    return c, t - t0


def cover(show):
    for o in COVER:
        o.hide_render = not show


def talking(T, who):
    """말하는 중이면 입을 뻐끔거릴 때(True/False)"""
    for k in tl["talk"]:
        if k["who"] == who and k["start"] <= T < k["end"]:
            return int((T - k["start"]) * 12) % 2 == 0
    return False


def say(T, who, i, rest, op=None):
    op = op or {"smug": "smugtalk", "nerv": "nervtalk"}.get(rest, "talk")
    PF[i].set_face(op if talking(T, who) else rest)


def confetti(t, center, spread, top, seed=0):
    for o, q in CONF:
        d = .5 + .5 * abs(q[3]); tt = t - .25 * abs(q[4])
        if tt < 0:
            o.location = HIDE; continue
        x = center[0] + q[0] * spread * min(1, .35 + tt * 1.2) + .05 * math.sin(tt * 4 + q[5] * 6)
        z = .1 + (top - .1) * (1 - (1 - min(1, tt / .35)) ** 2) * (.45 + .55 * abs(q[2])) - .42 * top * d * max(0, tt - .30)
        o.location = (x, center[1] + q[1] * spread * .7, max(.006, z)); o.rotation_euler = ((q[5] * 6 + tt * 7 * q[6], q[7] * 6 + tt * 5, q[2] * 6) if z > .006 else (0, 0, q[2] * 6))


FLAKE = []
if SET == "yard":                                    # 마당에 드문드문 날리는 눈 (정자 안에는 안 내림)
    fr = random.Random(8); fm = W.mat((255, 255, 255), .8, emit=.55)
    for i in range(110):
        o = W.sphere(HIDE, fr.uniform(.005, .010), (255, 255, 255), .8, 0, seg=12); o.data.materials[0] = fm; FLAKE.append((o, [fr.random() for _ in range(6)]))


def snow(T, name):
    # 장면마다 눈이 내릴 구역(y): 카메라와 피사체 사이의 바깥쪽
    if name not in ("summary", "omen", "throw"):
        for o, q in FLAKE:
            o.location = HIDE
        return
    y0, y1 = {"summary": (-4.6, 9), "omen": (-3, 15.0), "throw": (-4, 15.5)}[name]; w_ = 2.8
    for o, q in FLAKE:
        z = (q[2] * 2.9 - T * (.26 + .20 * q[3])) % 2.9
        o.location = (-w_ + 2 * w_ * q[0] + .10 * math.sin(T * (1 + q[4]) + q[5] * 6), y0 + (y1 - y0) * q[1], .02 + z)


# ---------------- 와장창: 핀마다 맞는 시각과 날아가는 방향 ----------------
KN = {0: (0.0, (-.5, 1.7, 1.5)), 2: (.05, (1.3, 1.2, 1.3)), 4: (.10, (.1, 1.6, 2.1)), 1: (.06, (-1.3, 1.3, 1.6)), 3: (.12, (-1.7, .9, 1.9)), 5: (.13, (1.7, .8, 1.0)),
      6: (.18, (-1.9, .6, 1.4)), 7: (.17, (-.5, 1.2, 2.3)), 8: (.15, (.5, 1.1, 1.9))}


def crash(tp):
    """tp: 볼이 1번 핀에 닿은 뒤 흐른 실제 시간(느린 화면은 부르는 쪽에서)"""
    for i, p in enumerate(PF):
        b = PP[i]
        if i == 9:                                    # 10번 핀: 크게 휘청하다 제자리
            p.reset(b); w = max(0, tp - .16); a = 27 * math.exp(-w * 2.1) * math.sin(w * 13) if w > 0 else 0
            p.root.rotation_euler = (R(a * .35), R(a), 0); p.arms(30 + 60 * math.exp(-w), 30 + 60 * math.exp(-w)); p.set_face("wow" if w < 1.1 else "smug"); continue
        t0, v = KN[i]; q = tp - t0; p.reset(b); p.set_face("wow" if q < 0 else "shut"); p.arms(120, 120)
        if q <= 0:
            p.arms(100 + 30 * math.sin(tp * 40 + i), 100 - 30 * math.sin(tp * 40 + i)); continue
        z = v[2] * q - 4.9 * q * q; land = v[2] / 4.9
        k = min(1, q / land); s_ = min(q, land + .25)
        p.root.location = (b.x + v[0] * s_ * .62, min(b.y + v[1] * s_ * .5, L + .45), max(0, z) + .06 * k)
        ax = Vector((-v[1], v[0], 0)).normalized()
        p.root.rotation_mode = "QUATERNION"; p.root.rotation_quaternion = Quaternion(ax, -R(90 + 360 * (i % 2)) * min(1, k) * 1.0) if True else None
        # 모자는 따로 튀어 오름
        p.hat.parent = None; hq = min(q, .85)
        p.hat.location = (b.x + v[0] * hq * .35, b.y + v[1] * hq * .22, max(.02, p.hz + (2.5 + .3 * (i % 3)) * q - 4.9 * q * q)); p.hat.rotation_euler = (q * 5 if p.hat.location.z > .021 else 0, q * 4 if p.hat.location.z > .021 else 0, q * 3)


STREWN = [(-.34, .30, 70), (.10, .52, 160), (.02, .02, 250), (-.52, .05, 20), (-.12, .28, 300), (.34, .55, 110), (-.45, .50, 200), (-.22, .62, 340), (.20, .30, 45)]
FORM = [(-.36, -.72), (0, -.72), (.36, -.72), (-.38, -.13), (-.03, -.13), (.32, -.13), (-.40, .46), (-.06, .46), (.24, .46)]      # 줄 맞춘 자리 (오른쪽 뒤 10번 핀 자리는 비움)
TEN = Vector((.54, L - .86 + .50, 0))


def lying(p, x, y, a):
    p.reset((x, y, .060), 0); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (R(90), 0, R(a)); p.set_face("shut")


def stand_all():
    for i, p in enumerate(PF):
        p.reset(PP[i])


def frame(f):
    T = f / FPS
    name, s0, e0 = next(((n, a, b) for n, a, b in SHOTS if a <= T < b), SHOTS[-1]); t = T - s0; dur = e0 - s0
    EN["root"].location = HIDE; BALL.location = HIDE
    for o, q in CONF:
        o.location = HIDE
    cover(False)
    if HK and "sky" in HK and name != "summary":
        HK["sky"]()
    snow(T, name)
    if name == "vow":
        stand_all(); c, tc = cut(t, [2.55, 4.2])
        for i, p in enumerate(PF):
            p.set_face("firm"); p.root.rotation_euler = (0, R(1.6 * math.sin(T * 5 + i)), 0)
        if c == 0:
            say(T, "leader", 0, "firm"); PF[0].squash(1 + .035 * math.sin(T * 16) * talking(T, "leader")); PF[0].arms(8, 8 + 130 * back((t - .45) / .35))
            u = smooth(t / 2.6); look((.34 - .30 * u, L - 3.05 + .55 * u, .10 + .05 * u), (.02, L - .5, .30), 46, roll=-4 + 3 * u)
        elif c == 1:
            say(T, "leader", 0, "firm"); PF[0].arms(8, 135)
            look((-.12, L - 2.15 + .25 * smooth(tc / 1.6), .28), (0, L - .86, .335), 68, roll=5 + whip(tc, -14), focus=1.22, fstop=1.6)
        else:                                       # 다 같이 폴짝 두 번
            for i, p in enumerate(PF):
                w = tc - .12 - .012 * i; j = max(0, math.sin(math.pi * w / .5)) if 0 < w < 1.0 else 0
                p.root.location.z = .17 * abs(math.sin(math.pi * w / .5)) if 0 < w < 1.0 else 0
                p.squash(1 + .10 * j - (.16 if (w < 0 or (0 < w < 1.1 and p.root.location.z < .02)) else 0)); p.arms(10 + 125 * smooth(w / .15), 10 + 125 * smooth(w / .15)); p.set_face("wow" if talking(T, "crowd") else "happy" if tc > 1.1 else "firm")
            look((0, L - 3.3, .55 + whip(tc, .5)), (0, L - .45, .33), 50, roll=whip(tc, 10))
    elif name == "omen":
        stand_all(); c, tc = cut(t, [2.0, 3.95])
        if c == 0:                                  # 핀 등 뒤에서 멀리 앤볼
            EN["root"].location = (.0, -.9, 0); EN["root"].rotation_euler = (0, 0, math.pi); eface("happy")
            hop = abs(math.sin(T * 5)) * .06; EN["root"].location.z = hop; EN["shR"].rotation_euler = (R(-95), 0, R(0)); EN["shL"].rotation_euler = (0, R(-150 + 18 * math.sin(T * 12)), 0); EN["hips"].rotation_euler = (0, 0, 0); EN["head"].rotation_euler = (0, R(6 * math.sin(T * 5)), 0)
            BALL.location = (.31, -.9 + .42, .72 + hop)
            for p in PF:
                p.set_face("nerv")
            look((.10, L + .62, .56), (.02, 0, .62 + .14 * smooth(tc / 2.0)), 56 + 44 * smooth(tc / 1.9), roll=-2)
        elif c == 1:                                # 옆으로 늘어선 얼굴들
            for i, p in enumerate(PF):
                p.set_face("nerv"); p.root.location.x += .0035 * math.sin(T * 50 + i * 2); p.root.rotation_euler = (0, 0, R(14 * math.sin(T * 3 + i) if i not in (0, 1) else 0)); p.arms(4, 4, 20)
            say(T, "nerv", 1, "nerv"); PF[1].root.rotation_euler = (0, 0, R(28)); PF[0].root.rotation_euler = (0, 0, R(-20))
            look((-.55 + .25 * smooth(tc / 2.1), L - 2.35, .36), (-.06, L - .60, .30), 50, roll=-5 + whip(tc, 14), focus=1.85, fstop=2.2)
        else:                                       # 10번 핀 여유
            for i, p in enumerate(PF):
                p.set_face("nerv")
            p = PF[9]; say(T, "smug", 9, "smug"); p.root.rotation_euler = (0, R(5 * math.sin(T * 3.2)), R(-10)); p.arms(38, 38, -10); p.squash(1 + .02 * math.sin(T * 9))
            b = PP[9]; look((b.x + .32, b.y - 1.55 + .2 * smooth(tc / 2), .27), (b.x - .02, b.y, .325), 62, roll=4 + whip(tc, -14), focus=1.45, fstop=1.6)
    elif name == "throw":
        c, tc = cut(t, [1.35, 3.10]); stand_all()
        if c == 0:                                  # 다다다 → 투구
            cover(True); eface("focus"); u = min(1, t / 1.0)
            EN["root"].location = (.0, -3.6 + 3.1 * u, .05 * abs(math.sin(t * 9.6)) * (u < 1)); EN["root"].rotation_euler = (0, 0, math.pi)
            sw = math.sin(t * 9.6)
            EN["legL"].rotation_euler = (R(38 * sw) if u < 1 else R(-30), 0, 0); EN["legR"].rotation_euler = (R(-38 * sw) if u < 1 else R(42), 0, 0)
            a = -85 + 160 * smooth(t / .62) if t < .66 else 75 - 190 * smooth((t - .66) / .34)
            EN["hips"].rotation_euler = (R(8 + 22 * smooth((t - .5) / .4)), 0, 0); EN["shR"].rotation_euler = (R(a), 0, 0); EN["shL"].rotation_euler = (0, R(-70), 0); EN["head"].rotation_euler = (R(-14), 0, 0)
            bpy.context.view_layer.update(); hd = EN["handR"].matrix_world @ Vector((0, -.02, -.14))
            BALL.location = hd if t < .94 else (hd0(t))
            for p in PF:
                p.set_face("wow")
            look((1.45, -5.3 + 1.7 * u, .40), (.10 + .10 * u, -3.0 + 3.3 * u, .70), 25, roll=7 + whip(tc, -14))
        elif c == 1:                                # 볼 뒤를 따라감, 비명
            u = tc / 1.75; y = 7.5 + (L - .86 - .20 - 7.5) * u; x = .30 * math.sin(math.pi * min(1, u * .92 + .02)) * 1.0 + .06
            BALL.location = (x, y, .15); BALL.rotation_euler = (-(y / .15), .5, 0)
            for i, p in enumerate(PF):
                p.set_face("wow" if i != 9 else "smug"); a = 105 + 32 * math.sin(T * 34 + i * 1.7); p.root.location.x += .008 * math.sin(T * 60 + i)
                p.root.location.z = .03 * abs(math.sin(T * 17 + i)); p.arms(a, 210 - a) if i != 9 else p.arms(38, 38, -10)
            say(T, "crowd", 0, "wow", "wow")
            look((x * .25 - .28 * (1 - u), y - 1.5 - .25 * u, .52 + .10 * u), (0, L - .5, .30), 27 + 6 * u, roll=-5 + 5 * u + whip(tc, 10))
        else:                                       # 와장창 (느린 화면)
            slow = .50; tp = tc * slow
            crash(tp); by = L - .86 - .20 + 2.6 * tp; BALL.location = (.06 - .32 * tp, by, .15 if by < L + .3 else .15 - (by - L - .3) * .8); BALL.rotation_euler = (-by / .15, .5, 0)
            sh = .035 * math.exp(-tc * 5); look((.62 + sh * math.sin(T * 90), L - 2.7, .55 + sh * math.sin(T * 77)), (.03, L - .40, .36), 40, roll=-7 + whip(tc, 6, .3))
    elif name == "alone":
        for i in range(9):
            lying(PF[i], STREWN[i][0], L - .86 + STREWN[i][1], STREWN[i][2])
        p = PF[9]; p.reset(TEN); say(T, "smug", 9, "smug" if t < 2.45 else "nerv")
        lk = smooth((t - 1.9) / .25); p.root.rotation_euler = (0, R(6 * math.exp(-t * 2.5) * math.sin(t * 12)), R(-6 + 60 * lk)); p.arms(40, 40 + 80 * back((t - .7) / .3) * (1 - lk), -8)
        look((.30, L - 3.3 + .55 * smooth(t / dur), .42), (.10 + .16 * smooth(t / dur), L - .4, .27), 52, roll=2)
    elif name == "bow":
        order = list(range(9))
        for i in order:
            p = PF[i]; x0, y0, a0 = STREWN[i]; x1, y1 = FORM[i]; k = smooth((t - .04 * i % .2) / .55)
            if t < .30 + .03 * i:                    # 벌떡 + 총총총
                u = smooth(t / (.30 + .03 * i)); lying(p, x0 + (x1 - x0) * u * .5, L - .86 + y0 + (y1 - y0) * u * .5, a0 * (1 - u)); p.root.rotation_euler = (R(90 * (1 - u)), 0, R(a0 * (1 - u))); p.root.location.z = .06 * (1 - u) + .16 * math.sin(math.pi * u)
            else:
                u = smooth((t - .30 - .03 * i) / .36); p.reset((x0 + (x1 - x0) * (.5 + .5 * u), L - .86 + y0 + (y1 - y0) * (.5 + .5 * u), .03 * abs(math.sin(t * 30 + i)) * (u < 1)))
                b = smooth((t - .74) / .26); nod = .10 * math.sin(math.pi * min(1, max(0, (t - 2.0) / .5))) ; p.bow(max(0, b - nod)); p.set_face("happy")
                if t > 4.72:                         # 스트라이크! 모두 벌떡 만세
                    g = back((t - 4.74 - .02 * i) / .3); p.bow(max(0, 1 - g)); j = abs(math.sin((t - 4.6) * 9 + i * .5)); p.root.location.z = .11 * j * (t > 4.90)
                    if t > 4.92 + .02 * i:
                        p.reset(p.root.location.copy()); p.arms(130, 130); p.set_face("happy")
        p = PF[9]; p.reset(TEN); p.arms(8, 8)
        if t < 3.1:
            lk = 40 * smooth((t - .15) / .2) - 75 * smooth((t - 1.35) / .25) + 60 * smooth((t - 2.3) / .25)
            p.set_face("wow" if 1.0 < t < 1.5 else "nerv"); p.root.rotation_euler = (0, 0, R(lk)); p.squash(1 + .12 * math.exp(-max(0, t - 1.0) * 7) * (t > 1.0))
        elif t < 3.9:
            p.set_face("wow" if t < 3.75 else "happy"); p.root.location.z = .10 * math.sin(math.pi * min(1, (t - 3.15) / .28)) if t > 3.15 else 0; p.arms(60, 60)
        elif t < 4.72:                               # 꾸벅 … 하다가 콰당
            u = (t - 3.86) / .56; k = .34 * smooth(u / .42) if u < .60 else .34 + .66 * min(1, ((u - .60) / .40)) ** 2.0
            p.bow(max(0, k)); p.set_face("happy" if u < .5 else "wow")
            if u > 1:
                p.squash(1); p.root.location.z = .05 * abs(math.sin((t - 4.42) * 22)) * math.exp(-(t - 4.42) * 9)
        else:
            g = back((t - 4.78) / .3); p.bow(max(0, 1 - g))
            if t > 4.96:
                p.reset(TEN); p.root.location.z = .13 * abs(math.sin((t - 4.6) * 9)); p.arms(130, 130); p.set_face("happy")
        if t > 4.70:
            confetti(t - 4.70, (.05, L - .75), .85, 1.15)
        c, tc = cut(t, [3.08, 4.70])
        if c == 0:
            u = smooth(t / 3.0); look((-.25 + .2 * u, L - 3.55, 1.38 - .1 * u), (.04, L - .86, .10), 41, roll=whip(tc, -6))
        elif c == 1:
            look((.80, L - 2.35, .52), (.36, L - .60, .20), 46, roll=3 + whip(tc, 10))
        else:
            look((.05, L - 3.45, .75), (.04, L - .62, .36), 42, roll=whip(tc, -8))
    else:                                            # 다 같이 세배
        cover(True); Y = -1.5; eface("happy")
        UP = 4.05 if SET == "yard" else 3.35                # 절에서 일어나는 시각
        k = smooth((t - .55) / .45) * (1 - back((t - UP) / .4)); k = max(0, k); EN["root"].rotation_euler = (0, 0, 0)
        EN["root"].location = (0, Y, -.15 * k); EN["hips"].rotation_euler = (R(36 * k), 0, 0); EN["head"].rotation_euler = (R(12 * k), 0, 0)
        EN["legL"].rotation_euler = EN["legR"].rotation_euler = (R(82 * k), 0, 0)
        up = smooth((t - UP - .25) / .3); wv = 14 * math.sin(T * 11)
        EN["shR"].rotation_euler = (R(-100 * k), R(150 * up + wv * up), 0); EN["shL"].rotation_euler = (R(-100 * k), R(-150 * up + wv * up), 0)
        pos = [(-.62, -.10), (.62, -.10), (-.98, .02), (.98, .02), (-.80, .48), (.80, .48), (-1.18, .52), (1.18, .52), (-.44, .75), (.46, .75)]
        for i, p in enumerate(PF):
            x, y = pos[i]; tt = t - .03 * (i % 5); j = .12 * abs(math.sin((t - UP - .35) * 8 + i)) * smooth((t - UP - .35) / .1); p.reset((x, Y + y, 0), scale=1.45)
            b = smooth((tt - .58) / .4) * (1 - back((tt - UP) / .35)); p.bow(max(0, b)); p.set_face("happy")
            if tt > UP + .37:
                p.reset((x, Y + y, j), scale=1.45); p.arms(130, 130); p.set_face("happy")
        if t > UP + .35:
            confetti(t - UP - .35, (0, Y + .2), 1.6, 2.3)
        u = smooth(t / dur)
        if SET == "yard":                            # 절하는 동안 정자 지붕 뒤로 볼링공 해가 떠오름
            q = min(1, max(0, (t - .95) / (UP + .15 - .95))); ri = 1 - (1 - q) ** 1.7; ri += .035 * math.sin(max(0, t - UP - .15) * 9) * math.exp(-max(0, t - UP - .15) * 3) * (t > UP + .15)
            HK["sky"]("dawn", "gold", smooth(q), ri, t * 7)
            look((0, Y - 3.7 - .15 * u, 1.12), (0, Y, float(os.environ.get("TZ_", 1.02))), 31)
        else:
            look((0, Y - 3.7 - .15 * u, 1.12), (0, Y, .74), 31)
    cl = Vector(CAM.location)                        # 카메라 코앞의 눈송이는 치운다
    for o, q in FLAKE:
        if (o.location - cl).length < 1.5 or o.location.y > L - 1.7:
            o.location = HIDE
    sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
    bpy.ops.render.render(write_still=True)


def hd0(t):
    """손을 떠난 볼 (첫 컷 끝부분)"""
    return Vector((.31, -.05 + 7.5 * (t - .94), .15 + .10 * max(0, 1 - (t - .94) / .08)))


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-"); out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


if __name__ == "__main__":
    for f in parse(sys.argv[3]):
        frame(f); print("frame", f, flush=True)
