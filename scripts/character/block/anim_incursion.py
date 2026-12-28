"""'볼링 인커전' 릴스 (2026-12-28). 샷 타이밍은 timeline.json(초).
  fall     첫 화면부터 거대한 볼링공이 떨어지고 핀들이 카메라 쪽으로 도망
  look     놀란 핀 → 구멍 세 개가 보이는 거대한 볼
  panic    우르르 도망 · 구멍으로 다이빙 · 건너편 행성 핀들도 도망 · 태연한 할아버지 핀
  gap      옆에서 본 두 행성 사이, 마주 보고 비명 (느린 화면) → 까만 화면
  tap      볼 리턴기 위에서 '딱'. 볼 위의 아주 작은 핀들 → 앤볼이 볼을 집어 감
  third    세 번째 볼이 올라옴
  summary  다시 행성. 하늘이 빨개지고 첫 화면으로 이어짐 (정리 카드 아님, 렌더 워크플로가 이 이름을 찾는다)
사용법: python anim_incursion.py TIMELINE.json OUT_DIR "0,30,60-65"  (RW, RH, SPP)
행성 장면과 볼링장 장면은 조명·하늘이 달라서 따로 띄운다(둘 다 있으면 스스로 나눠 실행).
"""
import json
import math
import os
import random
import subprocess
import sys

R = math.radians; FPS = 24
tl = json.load(open(sys.argv[1])); OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], s["start"], s["end"]) for s in tl["shots"]]; ST = {n: a for n, a, b in SHOTS}; TOTAL = tl["total"]
ALLEY = ("tap", "third")


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-"); out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def shot(f):
    T = f / FPS
    return next(((n, a, b) for n, a, b in SHOTS if a <= T < b), SHOTS[-1])


FR = parse(sys.argv[3]); PLACE = os.environ.get("PLACE")
if not PLACE:
    for pl in ("planet", "alley"):
        fr = [f for f in FR if (shot(f)[0] in ALLEY) == (pl == "alley")]
        if fr:
            subprocess.run([sys.executable, os.path.abspath(__file__), sys.argv[1], sys.argv[2], ",".join(map(str, fr))], check=True, env={**os.environ, "PLACE": pl})
    sys.exit(0)

import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W        # noqa: E402
import detail as D       # noqa: E402
import pin_folk as F     # noqa: E402
import ball_world as B   # noqa: E402
import ball_city as C    # noqa: E402
import ball_doom as X    # noqa: E402

RP, K = B.RP, B.K; FAR = (0, 0, -99)
ORG, ORG2 = (238, 92, 0), (255, 176, 60); BLU, BLU2 = (20, 52, 160), (90, 170, 255)


def smooth(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def back(x):
    x = min(1.0, max(0.0, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def lerp(a, b, u):
    return a + (b - a) * u


def talking(T, who):
    for k in tl["talk"]:
        if k["who"] == who and k["start"] <= T < k["end"]:
            return int((T - k["start"]) * 12) % 2 == 0
    return False


bpy.ops.wm.read_factory_settings(use_empty=True)
B.reset_caches()
GEAR = ["helmet", "ribbon", "band", "beanie", "cap", "ribbon", "band", "helmet"]


def look(loc, tgt, lens, roll=0.0, focus=None, fstop=2.8, up=None):
    if up is None:
        W.look(CAM, loc, tgt, lens)
    else:                                            # 위쪽 방향을 직접 정하는 카메라
        z = (Vector(loc) - Vector(tgt)).normalized(); x = Vector(up).cross(z).normalized(); y = z.cross(x)
        CAM.location = loc; CAM.data.lens = lens; CAM.rotation_mode = "QUATERNION"; CAM.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
    if roll:
        CAM.rotation_quaternion = CAM.rotation_quaternion @ Quaternion((0, 0, 1), R(roll))
    CAM.data.dof.use_dof = focus is not None
    if focus is not None:
        CAM.data.dof.focus_distance = focus; CAM.data.dof.aperture_fstop = fstop


# ==================================================================== 도시와 숲 배치
DIVE_Q = B.hole_dirs()[2][0].rotation_difference(Vector((0, .055, 1)).normalized())      # 다이빙 컷에서 볼을 돌리는 각


def near_hole(d, m):
    return any(math.acos(max(-1, min(1, d.dot(h)))) * RP < r_ + m for h, r_ in B.hole_dirs())


def flat(d):
    """꼭대기 기준 표면 좌표"""
    a = math.acos(max(-1, min(1, d.z))) * RP; q = math.hypot(d.x, d.y) or 1; return d.x / q * a, d.y / q * a


def cities():
    iq = DIVE_Q.inverted()
    def no_o(d):                                         # 핀들이 연기하는 큰길과 카메라 앞은 비운다
        x, y = flat(d); e = DIVE_Q @ d; u, v = flat(e)
        return near_hole(d, .34) or (abs(x) < .72 and -4.6 < y < 3.3) or (abs(x) < 3.4 and -4.6 < y < .15) or (math.hypot(u, v) < 1.02) or (abs(u) < 2.4 and -3.4 < v < .55)

    def no_b(d):
        x, y = flat(d); return near_hole(d, .34) or (abs(x) < 2.2 and -4.0 < y < .55)
    o = C.city("cityO", [("city", C.direc(1.9, 1.7), 1.7, 15), ("city", C.direc(-1.9, 1.7), 1.7, 15), ("forest", C.direc(3.9, .3), 1.3, 34), ("forest", C.direc(-3.9, .2), 1.3, 34), ("city", C.direc(.0, 4.6), 1.5, 13), ("forest", (.75, -.55, -.35), 1.4, 30), ("forest", (-.75, -.45, -.5), 1.4, 30),
                         ("city", (.62, -.75, .10), 1.0, 13), ("forest", (-.62, -.76, .12), .9, 34), ("city", iq @ C.direc(-1.7, 1.7), 1.45, 16), ("city", iq @ C.direc(1.5, 1.9), 1.3, 16), ("forest", iq @ C.direc(-.1, 2.2), .9, 40), ("forest", iq @ C.direc(-2.6, .6), 1.0, 36), ("forest", iq @ C.direc(2.6, .7), .9, 36), ("city", (-.95, .1, -.35), 1.2, 12), ("city", (.35, -.72, -.75), 1.0, 13)], 3, no_o, avenue=True,
               front=((-.30, 3.9, 1.5, .34), (.42, 3.8, 1.2, .30)))
    b = C.city("cityB", [("city", C.direc(-.9, 1.9), 1.5, 15), ("city", C.direc(1.3, 2.0), 1.3, 15), ("forest", C.direc(3.2, .6), 1.2, 34), ("forest", C.direc(-3.2, .5), 1.2, 34), ("city", (-.80, -.62, .20), 1.15, 15), ("city", (.84, -.55, -.12), 1.2, 15), ("forest", (.62, -.70, .42), .95, 36),
                         ("forest", (-.60, -.74, -.36), 1.05, 36), ("city", (.10, -.60, -.85), 1.2, 14), ("forest", (.55, -.45, -.75), .9, 34), ("forest", (0, .9, -.4), 1.8, 20), ("city", (.9, .5, .1), 1.3, 12), ("city", (-.9, .5, -.2), 1.3, 12), ("forest", (0, 0, -1), 1.2, 26)], 9, no_b,
               front=((-1.75, 1.0, .7, .26), (1.75, 1.0, .62, .26)))
    return o, b


TW_O = ((-.98, .50, .95, .25), (1.00, .46, 1.20, .26), (-.96, .92, 1.50, .27), (.98, .90, .95, .25), (-.94, 1.36, 1.05, .26), (.95, 1.36, 1.75, .28), (-.92, 1.82, 1.8, .28), (.92, 1.82, 1.3, .26))
TW_B = ((-.55, .95, .50, .22), (.56, .95, .56, .23), (-1.30, .85, .80, .26), (1.30, .82, .72, .26), (.0, 1.55, .66, .26))


# ==================================================================== 행성
if PLACE == "planet":
    SKYV = os.environ.get("SKYV", "storm"); _sky = B.world_sky(SKYV); KS = [1.0]; B.BOLT[0] = float(os.environ["BOLT"]) if "BOLT" in os.environ else None

    def SKY(k, t=0.0, strength=1.0):
        KS[0] = k; _sky(k, t, strength)

    def ruin(T, side_up=True):
        """영상 시각 T 의 파괴 정도: 빌딩·균열·자동차"""
        mk = tl["marks"]; bpy.context.view_layer.update()
        for i, tw in enumerate(TO):
            br = (T - mk["break_o"][i]) / .95; tw.set(br, T); FXP.collapse(tw, br, 100 + i, CP.matrix_world.to_3x3() @ Vector((0, 0, 1)))
        for i, tw in enumerate(TB):
            br = (T - mk["break_b"][i]) / .95; tw.set(br, T); FXP.collapse(tw, br, 200 + i, BP.matrix_world.to_3x3() @ Vector((0, 0, 1)))
        CRK.set(smooth(T / 2.6) if T > 0 else 0); CARS.set(max(0, T - .15) * .75)
    OP = B.big_ball("orange", ORG, ORG2); BP = B.big_ball("blue", BLU, BLU2)
    CP = W.empty("center", (0, 0, 0))                       # 우리 행성에 붙은 것들 (구멍은 -y 쪽)
    OP.rotation_euler = (0, 0, 0)
    rnd = random.Random(4)
    CITY_O, CITY_B = cities(); CITY_O.parent = CP; CITY_B.parent = BP
    TO = [X.Tower(*q, CP, 1) for q in TW_O]; TB = [X.Tower(*q, BP, 2) for q in TW_B]; FXP = X.FX(); CRK = X.Cracks(CP); CARS = X.Cars(CP); BOLTS = X.Bolts(); SHELL, SHK = X.heat_shell(BP); LAST = [0.0]
    CROWD = [B.Runner(60 + i, g) for i, g in enumerate((GEAR * 4)[:30])]
    PF = [B.Pin(i, g) for i, g in enumerate(GEAR)]; GP = B.Pin(20, "grandpa"); QF = [B.Pin(30 + i, g, (40, 90, 220)) for i, g in enumerate(["cap", "ribbon", "helmet", "band", "beanie"])]
    # 떠오르는 돌 조각
    ROCK = []
    for i in range(70):
        s = rnd.uniform(.012, .055); o = W.box(FAR, (s, s * rnd.uniform(.6, 1.2), s * rnd.uniform(.6, 1.2)), rnd.choice([(170, 70, 20), (120, 44, 20), (230, 120, 40)]), s * .15); ROCK.append((o, [rnd.random() for _ in range(8)]))
    EMB = []
    for i in range(60):
        o = W.sphere(FAR, rnd.uniform(.004, .010), (255, 190, 90), .5, 0, seg=8); o.data.materials[0] = W.mat((255, 170, 70), .5, emit=5.0); EMB.append((o, [rnd.random() for _ in range(8)]))

    def light(name, kind, energy, color, size=1.0):
        d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
        if kind == "AREA":
            d.size = size
        if kind == "SUN":
            d.angle = R(size)
        o = bpy.data.objects.new(name, d); W.coll().objects.link(o); o.visible_glossy = False; return o

    def aim(o, loc, tgt):
        o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
    SUN = light("sun", "SUN", 3, (1, .8, .6), 6); FILL = light("fill", "AREA", 90, (1, .93, .88), 2.5); RIM = light("rim", "AREA", 260, (1, .45, .25), 4)
    BACK = light("back", "SUN", 0, (1, .10, .05), 4); BACK.rotation_mode = "QUATERNION"; BACK.rotation_quaternion = Vector((-.35, -.80, -.12)).to_track_quat("-Z", "Y")      # 볼 가장자리를 붉게
    GLOW = light("glow", "AREA", 0, (.55, .72, 1), 5)

sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 20)))
CAM = W.camera(35); CAM.data.clip_start = .004; CAM.data.clip_end = 400


def shake(t, amp):
    return Vector((amp * math.sin(t * 61) * .6 + amp * math.sin(t * 37 + 1), 0, amp * math.sin(t * 53 + 2)))


def run_pose(p, T, i, face="wow", lean=16):
    """두 팔 들고 통통 뛰며 도망"""
    ph = T * 13 + i * 1.7; h = .055 * abs(math.sin(ph)); p.tilt.location = (0, 0, h); p.tilt.rotation_euler = (R(lean), R(9 * math.sin(ph)), 0)
    p.tilt.scale = (1, 1, 1); a = 128 + 26 * math.sin(T * 30 + i); p.arms(a, 256 - a); p.set_face(face)


def blue(pos, rot, vill=False):
    BP.location = pos; BP.rotation_mode = "QUATERNION"; BP.rotation_quaternion = rot


def facing(d, spin=0.0, off=(0, 0)):
    """구멍(-y)이 방향 d 를 보게 하는 회전"""
    d = Vector(d).normalized(); q = Vector((0, -1, 0)).rotation_difference(d)
    return Quaternion(d, spin) @ q @ Quaternion((1, 0, 0), off[0]) @ Quaternion((0, 0, 1), off[1])


def rocks(T, c, spread, h, n=70, up=.9):
    for i, (o, q) in enumerate(ROCK):
        if i >= n:
            o.location = FAR; continue
        z = (q[2] + T * up * (.4 + .6 * q[3])) % 1.0
        x, y = (q[0] - .5) * 2 * spread, (q[1] - .5) * 2 * spread; d = B.direc(c[0] + x, c[1] + y); o.location = d * (RP + z * h); o.rotation_euler = (T * 3 * q[4] + q[5] * 6, T * 2 * q[6], q[7] * 6)


def embers(T, c, w, h):
    for o, q in EMB:
        z = (q[2] + T * .35 * (.5 + q[3])) % 1.0; o.location = (c[0] + (q[0] - .5) * w + .08 * math.sin(T * 3 + q[4] * 6), c[1] + (q[1] - .5) * w, c[2] + z * h)


RUN = [(-.05, .05), (.36, .30), (-.42, .34), (.12, .62), (-.24, .82), (.62, .78), (-.70, .86), (.30, 1.10)]     # 시작 자리 (표면 좌표)


def fall(u):
    """u 초(음수면 첫 화면보다 앞). u=0 에서 첫 화면. summary 끝과 이어진다."""
    k = smooth((u + 1.55) / .7) if u < 0 else 1.0           # 빨간 하늘로 바뀌는 정도
    SKY(k, u + 3, 1.0)
    gap = 3.7 - 1.15 * u - .16 * u * u if u >= 0 else 3.7 + 1.15 * -u + 2.6 * (-u) ** 1.7     # 떨어지는 볼 (첫 화면에서 이미 하늘을 채움)
    ax = Vector((.02, .78, .625)).normalized(); cen = ax * (2 * RP + gap)
    blue(cen, facing((-.05, -.93, -.30), .10 + .10 * u, (R(8 - 5 * u), 0)))
    for i, p in enumerate(PF):
        x0, y0 = RUN[i]; g = max(0, u + .55 - .05 * i)        # 돌아서서 달리기 시작
        d = B.direc(x0 * (1 + .10 * g), y0 - .58 * g); turn = smooth((u + 1.0 - .04 * i) / .22); fy = -1 if turn > .5 else 1
        fac = Vector((math.sin(math.pi * turn) * .8, 1 - 2 * turn, 0)); B.on(p.root, d, -.004, fac)
        if u < -1.0 + .04 * i:                               # 올려다보는 중 (등 → 얼굴은 옆으로 보이게)
            B.on(p.root, d, -.004, (-.75 if i % 2 else .75, .45 - 1.1 * smooth((-1.7 - u) / .3), 0)); p.tilt.location = (0, 0, 0); q = smooth((u + 1.75) / .2); p.tilt.rotation_euler = (R(-16 * q), 0, 0); p.arms(12 + 20 * q, 12 + 20 * q); p.set_face("wow" if u > -1.62 else "happy")
        else:
            run_pose(p, u + 3, i)
    GP.hide()
    aim(SUN, (3, 6, 9), (0, 0, 4)); SUN.data.energy = lerp(3.2, 2.2, k); SUN.data.color = (1, lerp(.95, .62, k), lerp(.88, .42, k))
    aim(FILL, (.8, -3.0, RP + 1.7), (0, .3, RP + .1)); FILL.data.energy = lerp(62, 72, k); aim(RIM, (-3.2, 3.2, RP + 2.6), (0, .4, RP + .2)); RIM.data.energy = 150 * k
    aim(GLOW, (0, -.6, RP + 2.6), cen); GLOW.data.energy = 110 * k; GLOW.data.color = (1, .62, .5)
    embers(u + 3, (0, .2, RP - .2), 3.2, 2.2 if k > .6 else 0)
    if k <= .6:
        for o, q in EMB:
            o.location = FAR
    rocks(u + 3, (0, .9), 1.5, 1.3, int(60 * max(0, k - .4) / .6)); ruin(u); SHK.inputs[1].default_value = .95 * k
    v = max(0, u); s = shake(u, .008 + .012 * v) if u > -1.2 else Vector((0, 0, 0))
    look(Vector((.10, -2.30 - .16 * max(u, -2), RP + .02 + .02 * v)) + s, Vector((.02, 1.0, RP + 1.03)) + s * .5, 25, roll=-4 + 1.5 * u)


def planet(f):
    T = f / FPS; name, s0, e0 = shot(f); t = T - s0; dur = e0 - s0; shot_name[0] = name
    for p in PF + QF + [GP]:
        p.hide(); p.tilt.location = (0, 0, 0); p.tilt.rotation_euler = (0, 0, 0); p.tilt.scale = (1, 1, 1); p.root.scale = (1, 1, 1)
    GP.arms(8, 8); CP.location = OP.location = (0, 0, 0); CP.rotation_mode = OP.rotation_mode = "QUATERNION"; OP.rotation_quaternion = CP.rotation_quaternion = Quaternion()
    for o, q in EMB + ROCK:
        o.location = FAR
    for p in CROWD:
        p.hide()
    FXP.begin(); SHK.inputs[1].default_value = .9; LAST[0] = T if name != "summary" else t - dur
    if name == "fall":
        fall(t)
    elif name == "summary":
        fall(t - dur)
    elif name == "look":
        SKY(1, T, 1.0)
        aim(SUN, (3, 6, 9), (0, 0, 4)); SUN.data.energy = 2.2; SUN.data.color = (1, .62, .42)
        c1 = tl["marks"]["look2"] - s0
        if t < c1:                                           # 놀란 얼굴 (망원, 아래에서 위로), 볼 그림자가 덮임
            p = PF[2]; B.on(p.root, B.direc(0, 0), 0, (-.35, -1, 0)); p.set_face("wow"); q = back(t / .25); p.tilt.rotation_euler = (R(-20 * q), 0, R(6 * math.sin(T * 40) * .3)); p.arms(20 + 50 * q, 20 + 50 * q); p.squash(1 + .10 * math.exp(-t * 6) * math.sin(t * 30))
            for j, (i, x, y) in enumerate(((0, -.34, .30), (4, .33, .36), (1, .02, .62))):
                q_ = PF[i]; B.on(q_.root, B.direc(x, y), 0, (.3 - .3 * j, -1, 0)); q_.set_face("wow"); q_.tilt.rotation_euler = (R(-18), 0, 0); q_.arms(60, 60)
            blue(Vector((.4, 9.5, 11.5)), facing((-.05, -.8, -.5), .2)); aim(FILL, (.9, -1.6, RP + 1.1), (0, 0, RP + .3)); FILL.data.energy = 34; aim(RIM, (-1.8, 1.8, RP + 1.8), (0, 0, RP + .3)); RIM.data.energy = 110; GLOW.data.energy = 0
            embers(T, (0, .4, RP - .1), 1.8, 1.3); ruin(T)
            look((.10, -1.55 + .25 * smooth(t / c1), RP + .15), (0, 0, RP + .335), 48, roll=5 - 3 * t, focus=1.42, fstop=2.0)
        else:                                                # 하늘을 가득 채운 볼, 구멍 세 개가 천천히 이쪽을 본다
            tc = t - c1; u = smooth(tc / (dur - c1)); cen = Vector((0, 7.4 - .9 * u, RP + 7.9 - .75 * u)); vd = (Vector((0, -2.2, RP + .3)) - cen).normalized()
            blue(cen, facing(vd, lerp(-.9, .06, u), (lerp(R(46), 0, u), lerp(R(-34), 0, u))))
            for j, (i, x, y, a) in enumerate(((5, -.36, -.66, .3), (0, .0, -.78, 0), (3, .37, -.62, -.3))):   # 앞쪽에 뒤통수
                p = PF[i]; B.on(p.root, B.direc(x, y), 0, (a, 1, 0)); p.tilt.rotation_euler = (R(-24), R(3 * math.sin(T * 30 + j)), 0); p.arms(30 + 20 * j, 40); p.set_face("wow"); p.root.location.x += .003 * math.sin(T * 60 + j)
            aim(FILL, (1.0, -3.4, RP + 1.2), (0, -.6, RP + .2)); FILL.data.energy = 60; aim(RIM, (-2.5, 1.5, RP + 2.4), (0, -.6, RP + .3)); RIM.data.energy = 200; aim(GLOW, (0, -.5, RP + 1.0), cen); GLOW.data.energy = 900; GLOW.data.color = (1, .72, .62)
            embers(T, (0, 0, RP - .2), 2.6, 2.4); rocks(T, (0, .6), 1.4, 1.6, 60); ruin(T); s = shake(T, .012)
            look(Vector((0, -2.35, RP + .22)) + s, Vector((0, 1.6, RP + 2.62)) + s, 24, roll=-3 + 4 * u)
    elif name == "panic":
        SKY(1, T, 1.0); aim(SUN, (3, 6, 9), (0, 0, 4)); SUN.data.energy = 2.2; SUN.data.color = (1, .62, .42)
        m = tl["marks"]; c1, c2 = m["there"] - s0, m["old"] - s0
        if t < c1:                                           # 구멍으로 다이빙. 구멍 앞으로 행성을 돌려 놓는다
            OP.rotation_quaternion = CP.rotation_quaternion = DIVE_Q
            for j, p in enumerate(CROWD):
                rr = random.Random(j * 7 + 1); an = R(rr.choice((rr.uniform(20, 160), rr.uniform(20, 160), rr.uniform(172, 235), rr.uniform(-55, 8)))); ta = -.10 + .052 * j + rr.uniform(-.03, .03); v = (t - ta) / .42; rim = .60
                if v < 0:                                    # 구멍 쪽으로 달려온다
                    q = rim - v * .42 * 2.1; wob = .10 * math.sin(j + v * 3); xx, yy = math.cos(an + wob * .4) * q, .20 + math.sin(an + wob * .4) * q; B.on(p.root, B.direc(xx, yy), 0, (-math.cos(an), -math.sin(an), 0)); run_pose(p, T, j, lean=20)
                elif v < 1.15:                               # 훌쩍 뛰어 머리부터 들어간다
                    q = lerp(rim, .08 * rr.uniform(-1, 1), min(1, v)); B.on(p.root, B.direc(math.cos(an) * q, .20 + math.sin(an) * q), .30 * math.sin(math.pi * min(1, v)) - .62 * max(0, v - .25) ** 2, (-math.cos(an), -math.sin(an), 0)); p.tilt.rotation_euler = (R(12 + 150 * smooth(v)), R(25 * math.sin(j)), 0); p.arms(150, 150)
            blue(Vector((1.2, 10.4, 12.0)), facing((-.1, -.8, -.5), 1.2)); aim(FILL, (.8, -2.4, RP + 1.7), (0, 0, RP)); FILL.data.energy = 62; aim(RIM, (-2.6, 2.2, RP + 2.2), (0, 0, RP + .2)); RIM.data.energy = 190; GLOW.data.energy = 0
            embers(T, (0, .4, RP - .2), 2.4, 1.8); rocks(T, (0, .3), 1.3, 1.1, 50); s = shake(T, .012)
            look(Vector((.42 - .22 * t, -1.36 + .10 * t, RP + 1.02 - .06 * t)) + s, Vector((-.01, .30, RP + .10)) + s, 27, roll=8 - 7 * t)
        elif t < c2:                                         # 건너편 행성: 거꾸로 매달린 핀들도 도망 중
            tc = t - c1; cen = Vector((0, 0, 2 * RP + 2.1 - .15 * tc)); q = Quaternion((0, 1, 0), math.pi)
            blue(cen, q, vill=True)
            for j, p in enumerate(QF):
                x = -.62 + .30 * j + (.42 * tc - .1) * (1 if j % 2 == 0 else -1); y = [-.62, -.42, -.70, -.35, -.55][j]
                d = B.direc(x, y); f_ = Vector((1 if j % 2 == 0 else -1, -.9, 0)); B.on(p.root, d, 0, f_); M = q.to_matrix(); p.root.location = cen + M @ p.root.location; p.root.rotation_quaternion = q @ p.root.rotation_quaternion; run_pose(p, T, j)
            for j, (i, x, y) in enumerate(((1, -.30, -.50), (7, .26, -.42))):     # 아래에서 올려다보는 우리 쪽 핀
                p = PF[i]; B.on(p.root, B.direc(x, y), 0, (.25 - .5 * j, 1, 0)); p.tilt.rotation_euler = (R(-22), 0, 0); p.arms(20, 150 if j else 20); p.set_face("wow")
            aim(FILL, (.6, -3.6, RP + 1.7), (0, 0, RP + 1.5)); FILL.data.energy = 150; aim(RIM, (-3, 1.5, RP + 1.2), (0, 0, RP + 1.4)); RIM.data.energy = 200; GLOW.data.energy = 0
            embers(T, (0, -.2, RP - .1), 2.4, 2.2); rocks(T, (0, 0), 1.5, 2.0, 60); ruin(T); SHK.inputs[1].default_value = .12
            look((0, -2.75 + .2 * tc, RP + .80), (0, -.3, RP + 1.36), 30, roll=-4 + 3 * tc)
        else:                                                # 태연한 할아버지 핀
            tc = t - c2; p = GP; B.on(p.root, B.direc(0, 0), 0, (-.18, -1, 0)); tk = talking(T, "grandpa"); p.set_face("smugtalk" if tk else "smug"); p.tilt.rotation_euler = (R(2), R(3.5 * math.sin(T * 3)), 0); p.squash(1 + .02 * math.sin(T * 8)); p.arms(10 + 105 * back((tc - .15) / .3), 14, 14)
            for j, (i, s_, y) in enumerate(((0, 1, .75), (2, -1, 1.05), (4, 1, 1.35))):       # 뒤로 우르르 지나가는 핀들
                q_ = PF[i]; B.on(q_.root, B.direc(s_ * (-1.1 + tc * 1.7 + .1 * j), y), 0, (s_, -.4, 0)); run_pose(q_, T, i)
            blue(Vector((.5, 8.4, 10.3 - .4 * tc)), facing((-.05, -.8, -.45), -.3)); aim(FILL, (.9, -1.7, RP + 1.1), (0, 0, RP + .3)); FILL.data.energy = 36; aim(RIM, (-1.8, 1.6, RP + 1.6), (0, 0, RP + .3)); RIM.data.energy = 110; GLOW.data.energy = 0
            embers(T, (0, .5, RP - .1), 1.8, 1.3); ruin(T); rocks(T, (0, 1.75), 1.2, 1.2, 40)
            look((.12 - .10 * tc, -1.62 + .08 * tc, RP + .27), (.03, 0, RP + .315), 45, roll=3, focus=1.6, fstop=2.2)
    elif name == "gap":                                      # 옆에서 본 두 행성. 느리게 닫히는 틈, 마주 보고 비명
        ht = tl["marks"]["hit_in_gap"]; u = min(1, t / ht); hit = max(0, t - ht); cr = smooth(hit / .30); gap = lerp(lerp(1.62, .82, u ** 1.15), .40, cr); SKY(1, T * .4, 1.05)
        cen = Vector((0, 0, 2 * RP + gap)); q = Quaternion((0, 1, 0), math.pi); blue(cen, q, vill=True); SHK.inputs[1].default_value = .10
        slow = T * .45
        for j, (i, x, y, a) in enumerate(((2, 0, -.10, 0), (1, -.36, .12, .3), (4, .37, .10, -.3), (6, -.74, .20, .4), (7, .76, .24, -.4))):
            p = PF[i]; B.on(p.root, B.direc(x, y), 0, (a, -1, 0)); p.set_face("wow"); p.tilt.rotation_euler = (R(-6), R(5 * math.sin(slow * 20 + j)), 0); w = 100 + 34 * math.sin(slow * 26 + j); p.arms(w, 200 - w if j else w)
        for j, (p, x, y, a) in enumerate(zip(QF, (0.0, -.38, .36, -.78, .74), (-.10, .14, .10, .22, .22), (0, .3, -.3, .4, -.4))):
            d = B.direc(-x, y); B.on(p.root, d, 0, (-a, -1, 0)); p.root.location = cen + q @ p.root.location; p.root.rotation_quaternion = q @ p.root.rotation_quaternion; p.set_face("wow"); p.tilt.rotation_euler = (R(-6), R(5 * math.sin(slow * 20 + j + 2)), 0); w = 100 + 34 * math.sin(slow * 26 + j + 1); p.arms(w, 200 - w if j else w)
        mid = RP + gap / 2; aim(SUN, (4, 6, 6), (0, 0, 4)); SUN.data.energy = 2.0; SUN.data.color = (1, .62, .42)
        aim(FILL, (.5, -3.4, mid), (0, 0, mid)); FILL.data.energy = 70; aim(RIM, (-2.4, 2.4, mid), (0, 0, mid)); RIM.data.energy = 130; aim(GLOW, (0, 1.6, mid), (0, 0, mid)); GLOW.data.energy = 20 + 60 * u; GLOW.data.color = (1, .8, .5)
        embers(slow, (0, 0, RP), 2.6, gap); rocks(slow, (0, .1), 1.4, gap, 70, .7); ruin(T); s = shake(T, .004 + .014 * u + .05 * (hit > 0))
        if hit > 0:                                          # 납작해지는 핀, 터지는 먼지와 파편
            GLOW.data.energy += 700 * cr; GLOW.data.color = (1, .55, .3)
            for p in PF + QF:
                p.set_face("shut"); p.tilt.scale = (1 + .35 * cr, 1 + .35 * cr, 1 - .56 * cr)
            rr = random.Random(77)
            for i in range(90):
                x_ = rr.uniform(-1.5, 1.5); y_ = rr.uniform(.22, 1.5); g = cr * rr.uniform(.5, 1.3); FXP.puff(Vector((x_ * (1 + .2 * g), y_, mid + rr.uniform(-.22, .22) * g)), .125 * g * rr.uniform(.4, 1.2), .9)
            for i in range(60):
                v = Vector((rr.uniform(-1, 1), rr.uniform(-1.3, .4), rr.uniform(-.5, .5))); FXP.chunk(Vector((rr.uniform(-1, 1), rr.uniform(.3, 1.0), mid)) + v * hit * 3.4, rr.uniform(.03, .10), (hit * 20 * rr.random(), hit * 24 * rr.random(), i))
        look(Vector((.25 - .25 * u, lerp(-3.4, -1.75, smooth(u)), mid - .06)) + s, Vector((0, 0, mid)) + s, 34, roll=6 - 6 * u)


shot_name = [""]


def mood():
    """검은 하늘일 때 조명: 앞빛은 줄이고 붉은 테두리빛은 키운다"""
    if SKYV == "red":
        return
    FXP.end(); fk, fi = X.flash(LAST[0], tl["marks"]["flash"]); fk *= 1 if KS[0] > .6 else 0; BOLTS.set(fk if shot_name[0] in ("fall", "summary") or (shot_name[0] == "look" and LAST[0] >= tl["marks"]["look2"]) else 0, fi); B.BOLT[0] = .22 + 1.7 * fk; _sky(KS[0], LAST[0] + 3, 1.0 + .5 * fk)
    k = KS[0]; up_ = BP.location - CAM.location; _sky.halo((0, 1, .02) if up_.normalized().z > .9 else up_); BACK.data.energy = 7 * k; SUN.data.energy *= lerp(1, .42, k); SUN.data.color = (1, lerp(SUN.data.color[1], .30, k), lerp(SUN.data.color[2], .20, k))
    FILL.data.energy *= lerp(1, .62, k); RIM.data.energy *= lerp(1, 2.6, k); RIM.data.color = (1, .16, .08); GLOW.data.energy *= lerp(1, .32, k); GLOW.data.color = (1, .50, .42)
    SUN.data.energy += 5.5 * fk; FILL.data.energy *= 1 + .7 * fk


# ==================================================================== 볼링장
if PLACE == "alley":
    W.alley(); W.lights_world()
    # 가운데 리턴기 하나를 비워서 새로 놓는다
    RX = min((o.location.x for o in bpy.data.objects if o.name.startswith("ballreturn")), key=lambda x: abs(x - 1.0)); RY = -6.72
    old = [o for o in bpy.data.objects if o.name.startswith("ballreturn") and abs(o.location.x - RX) < .01][0]
    for o in list(old.children_recursive) + [old]:
        o.hide_render = True
    RET = D.ball_return((RX, RY, 0), balls=())
    ZB = .37; r = .115; SIDE = -.33

    def small(name, a, b):
        return B.big_ball(name, a, b, r)
    OB, BB, CB = small("sorange", ORG, ORG2), small("sblue", BLU, BLU2), small("sblue2", BLU, BLU2)
    co, cb = cities()
    for c_, par in ((co, OB), (cb, BB)):
        c_.parent = par; c_.scale = (1 / K,) * 3
    cc = bpy.data.objects.new("cityC", cb.data); W.coll().objects.link(cc); cc.parent = CB; cc.scale = (1 / K,) * 3
    MP = [B.Pin(i, g) for i, g in ((2, "band"), (1, "ribbon"), (4, "cap"), (0, "helmet"))]; MG = B.Pin(20, "grandpa"); MQ = [B.Pin(30 + i, g, (40, 90, 220)) for i, g in enumerate(("cap", "ribbon", "helmet"))]
    MS = 3.0                                                 # 작은 핀은 눈에 보이게 조금 키운다
    EN = W.character(FAR, 0, "smile"); EF = [None]

    def eface(k):
        if EF[0] != k:
            W.set_face(EN, k); EF[0] = k

    kd = bpy.data.lights.new("k", "AREA"); kd.size = .8; kd.energy = 7; KEY = bpy.data.objects.new("k", kd); W.coll().objects.link(KEY)


def put_mini(p, C, x, y, face, off=0.0):
    """실제 크기 볼(중심 C) 위에 작은 핀을 세운다. x, y 는 행성 크기 기준 좌표"""
    B.on(p.root, B.direc(x, y), 0, face); p.root.location = Vector(C) + p.root.location / K + Vector((0, 0, off)); p.root.scale = (MS / K,) * 3


def alley(f):
    T = f / FPS; name, s0, e0 = shot(f); t = T - s0; m = tl["marks"]
    for p in MP + MQ + [MG]:
        p.hide(); p.tilt.location = (0, 0, 0); p.tilt.rotation_euler = (0, 0, 0); p.tilt.scale = (1, 1, 1)
    EN["root"].location = FAR; CB.location = FAR; X = RX + SIDE
    O0 = Vector((X, RY - .72, ZB)); OB.location = O0; OB.rotation_euler = (R(-14), 0, R(-42))
    B0 = O0 + Vector((0, 2 * r + .001, 0)); BB.location = B0; BB.rotation_euler = (R(-10), 0, R(-52))
    KEY.location = (X - .9, RY - 1.9, 1.5); KEY.rotation_mode = "QUATERNION"; KEY.rotation_quaternion = (O0 - KEY.location).to_track_quat("-Z", "Y"); kd.energy = 7
    if name == "tap":
        c1, c2 = m["enbowl"] - s0, m["lift"] - s0
        # 볼 위의 작은 핀들: 눈 질끈 → 하나씩 눈 뜸
        op = t - (m["eyes"] - s0) - .20
        for j, (p, x, y) in enumerate(zip(MP, (-.75, .1, .95, .35), (-.35, -.9, -.30, .45))):
            q = op - .12 * j; put_mini(p, O0, x, y, (.1 - .1 * j, -1, 0)); p.set_face("shut" if q < 0 else "wow" if q < .6 or t > c2 else "nerv"); a = 118 if q < 0 else lerp(118, 20, smooth(q / .25)); p.arms(a, a); p.tilt.location.z = .06 * math.exp(-t * 7) * abs(math.sin(t * 26 + j))
        put_mini(MG, O0, -1.45, .35, (0, -1, 0)); MG.set_face("smug"); MG.arms(10, 14, 14)
        lift = 0
        if t >= c2:
            lift = smooth((t - c2 - .10) / .45)
        Bp = B0 + Vector((0, .010 * math.exp(-t * 9) * abs(math.sin(t * 22)), 0))
        if t < c1:                                           # 접사: '딱'
            u = smooth(t / c1); BB.location = Bp
            for j, (p, x, y) in enumerate(zip(MQ, (-.7, .2, 1.0), (.2, -.5, .1))):
                q = op - .2 - .12 * j; put_mini(p, Bp, x, y, (.1 - .1 * j, -1, 0)); p.set_face("shut" if q < 0 else "wow" if q < .5 else "nerv"); a = 118 if q < 0 else 24; p.arms(a, a)
            cz = m["eyes"] - s0
            if t < cz:                                       # 두 볼이 맞닿은 순간
                look((X - .62 - .06 * u, RY - 1.06 - .06 * u, ZB + .20), (X + .01, RY - .62, ZB + .05), 50, focus=.78, fstop=4.5)
            else:                                            # 볼 꼭대기 접사: 핀들이 하나씩 눈을 뜬다
                tc = t - cz; look((X - .15 + .03 * tc, O0.y - .44, ZB + .205), (X + .010, O0.y + .04, ZB + .128), 80, roll=-3, focus=.47, fstop=11)
        else:                                                # 앤볼 등장 → 파란 볼을 들고 감
            tc = t - c1; wk = smooth(tc / .55); go = smooth((t - m["leave"] + s0) / .7); th = T * 10
            x_ = lerp(X - 1.35, X - .52, wk) ; EN["root"].location = (x_ - 1.3 * go, RY - .50 + .25 * go, .04 * abs(math.sin(th)) * (wk < 1 or go > 0)); EN["root"].rotation_euler = (0, 0, lerp(R(80), R(66), wk) if go == 0 else R(66 - 130 * smooth(go * 1.6)))
            eface("wow" if t < c2 else "happy")
            w_ = 26 * math.sin(th) * (1 if wk < 1 or 0 < go < 1 else 0); EN["legL"].rotation_euler = (R(w_), 0, 0); EN["legR"].rotation_euler = (R(-w_), 0, 0)
            rc = smooth((t - c2 + .18) / .22) ; EN["shL"].rotation_euler = (R(-58 * rc - 18 * lift), 0, R(-34 * rc)); EN["shR"].rotation_euler = (R(-58 * rc - 18 * lift), 0, R(34 * rc)); EN["hips"].rotation_euler = (R(10 * rc * (1 - lift)), 0, 0); EN["head"].rotation_euler = (R(12 * (1 - lift)), 0, R(5 * math.sin(T * 5)))
            bpy.context.view_layer.update(); hd = (EN["handL"].matrix_world.translation + EN["handR"].matrix_world.translation) / 2 + EN["root"].matrix_world.to_3x3() @ Vector((0, -.04, .10))
            Bp = B0.lerp(hd, min(1, lift * 1.0)) if lift > 0 else B0; BB.location = Bp
            for j, (p, x, y) in enumerate(zip(MQ, (-.7, .2, 1.0), (.2, -.5, .1))):
                put_mini(p, Bp, x, y, (.1, -1, 0)); p.set_face("wow"); a = 118 + 20 * math.sin(T * 30 + j); p.arms(a if lift else 30, 236 - a if lift else 30)
            if t < m["grab"] - s0:
                look((X + 1.02, RY - 2.55 + .12 * tc, .98), (X - .28, RY - .45, .72), 34, roll=0)
            else:                                            # 볼 위의 핀들 눈높이: 앤볼에게 들려 가며 비명
                tg = t - (m["grab"] - s0); s = Vector((.004 * math.sin(T * 41), 0, .004 * math.sin(T * 53))); F_ = EN["root"].matrix_world.to_3x3() @ Vector((0, -1, 0)); F_.z = 0; F_.normalize(); sd = Vector((-F_.y, F_.x, 0))
                for j, (p, x, y) in enumerate(zip(MQ, *zip(*[(sd.x * o_ + F_.x * g_, sd.y * o_ + F_.y * g_) for o_, g_ in ((-.72, .10), (.0, .30), (.72, .10))]))):
                    put_mini(p, Bp, x, y, tuple(F_)); p.set_face("wow"); a = 128 + 26 * math.sin(T * 34 + j * 2); p.arms(a, 256 - a); p.tilt.rotation_euler = (R(10 * math.sin(T * 17 + j)), R(12 * math.sin(T * 13 + j * 2)), 0)
                look(Bp + F_ * (.47 - .05 * tg) + sd * .03 + Vector((0, 0, .155)) + s, Bp + Vector((0, 0, .222)) + s * .4, 40, roll=6 * math.sin(T * 9), focus=.45, fstop=9)
    else:                                                    # third: 세 번째 볼이 후드에서 나와 굴러온다
        BB.location = FAR; c1 = m["mini"] - s0; hy = RY + .62; roll = min(1, t / 1.35); y = lerp(hy, O0.y + .52, smooth(roll) * .55 + roll * .45); CB.location = (X, y, ZB); CB.rotation_mode = "XYZ"; CB.rotation_euler = (R(-50) + (y - hy) / r * -1, 0, R(-30))
        for j, (p, x, y_) in enumerate(zip(MP, (-.62, .12, .80, 1.25), (-.45, -.85, -.35, .35))):
            put_mini(p, O0, x, y_, (.6 - .3 * j, -1, 0)); tn = smooth((t - .92 - .07 * j) / .2); p.set_face("happy" if tn < .5 else "wow"); p.arms(130 if tn < .5 and int(T * 6 + j) % 2 else 30, 30)
            if tn > 0:                                       # 뒤를 홱 돌아봄
                put_mini(p, O0, x, y_, (.6 - .3 * j + .9 * tn, -1 + 1.15 * tn, 0))
        put_mini(MG, O0, -1.25, .10, (.15, -1, 0)); MG.set_face("smugtalk" if talking(T, "grandpa") else "smug"); MG.arms(10, 14, 14)
        if t < c1:                                           # 낮은 카메라: 후드에서 볼이 나온다
            u = smooth(t / c1); look((X - .34, RY - 1.32 + .1 * u, ZB + .16), (X + .09, RY + .1, ZB + .03), 36, roll=-3, focus=.55 + .6 * u, fstop=5.6)
        else:
            tc = t - c1; look((X - .18 + .04 * tc, O0.y - .47, ZB + .20), (X - .004, O0.y + .03, ZB + .132), 76, roll=3, focus=.48, fstop=11)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    for f in FR:
        (planet if PLACE == "planet" else alley)(f)
        if PLACE == "planet":
            mood()
        sc.render.filepath = os.path.join(OUT, f"{f:04d}.png"); bpy.ops.render.render(write_still=True); print("frame", f, flush=True)
