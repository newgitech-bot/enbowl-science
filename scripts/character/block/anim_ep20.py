"""EP.20 브런스윅 정비표 읽기 (2026 PERFECT KOREA-2) 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep20.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)

장소: 연구실 sets.lab(X=90) 의 세로 대형 화면(정비표를 코드로 다시 그린 그림, ep20_tex.py)
      + 볼링장 world.alley() 기본값(하얀 톤·천장 7.5m·레인 30개). 레인 x=0 위에 구역 띠·오일 색·막대를 얹는다.
등장인물: 앤볼 + 연구원(researcher). EP.17(정비표 화면 + 학사모 앤볼만)과 장소·인물을 다르게.
샷: hook   바닥 광각 올려다보기(정비표 종이를 든 앤볼, 뒤에 연구원·화면) → 화면 전체로 휙
    info   낮은 옆 광각 2인 샷(연구원이 화면을 가리킴) → 화면 맨 위 칸 망원
    volume 화면 오일량 막대로 밀어 들어가기
    zones  볼링장: 파울라인 뒤 높은 곳에서 레인을 내려다보며 구역 띠가 하나씩 깔림(앤볼 뒷모습)
    length 레인 옆 바닥 광각(43 표시·마른 구간, 볼이 굴러감) → 높은 옆에서 '17 ft' 괄호
    rule31 볼 뒤를 따라가는 높은 시점, 12번 보드 줄이 빛나고 볼이 43피트에서 꺾임
    table  천장 쪽 높은 앵글로 화면을 보는 앤볼 → 보드별 표 전체
    units  1구역 줄 망원, 바깥 15 → 가운데 100 으로 옆으로 흐름
    stack  쌓이는 그래프 (구역이 하나씩 쌓임), 천천히 밀어 들어가기
    ratio  볼링장: 파울라인 뒤 낮은 시점, 1구역 보드별 막대(가운데 주황·바깥 3~7번 남색)
    calc   크레인 업 + 기울기, 100 ÷ 19 = 5.2 / 100 ÷ 25 = 4.0 글자
    lr     연구실 망원 2인 샷 → 화면 L4·R4 와 Zone Ratio·USBC 기준으로 아래로 흐름
    zvol   볼링장: 옆 낮은 광각으로 구역별 오일량 블록을 따라가기 → 7구역 0.15 mL 접사
    summary 연구실 넓게 크레인 다운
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
import ep20_tex as T  # noqa: E402

R = math.radians
FPS = 24
tl = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], s["start"], s["end"]) for s in tl["shots"]]
SH = {n: (a, b) for n, a, b in SHOTS}
TOTAL = tl["total"]

bpy.ops.wm.read_factory_settings(use_empty=True)
HIDE = (0, 0, -30)
FT = 0.3048
LW = W.L
LANE_W = W.LANE_W
FONT = bpy.data.fonts.load(os.path.join(W.ROOT, "fonts/Pretendard-Black.otf"))

# ---------------- 장소 ----------------
xs = W.alley()
# 오버헤드 점수 모니터(파울라인 위 y≈-0.6)만 숨긴다: 파울라인 뒤 높은 카메라 시야를 가려서
CEIL = [o for o in bpy.data.objects if o.type in ("MESH", "FONT") and o.location.z > 2.4 and abs(o.location.x) < 12
        and -0.8 < o.location.y < -0.4]
for x in (-2.0, 0.0, 2.0):
    W.pin_set(x, f"p{x}")
X = 90.0
LAB = S.lab(X)
TEXP = T.make_all()

# ---------------- 연구실 세로 화면 ----------------
DX, DY, DZ = X - 0.55, 5.3, 1.5          # 화면 가운데
DWD, DHT = 1.75, 2.5


def flat_mat(path, name, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    tx.interpolation = "Cubic"
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


W.box((DX, DY + 0.06, DZ), (DWD + 0.12, 0.1, DHT + 0.12), (24, 26, 34), 0.03)       # 화면 틀
W.box((DX, DY + 0.12, 0.12), (0.7, 0.5, 0.24), (60, 62, 72), 0.02)                    # 받침
SCR = {}
for k, p in TEXP.items():
    if k == "paper":
        continue
    SCR[k] = W.plane((DX, DY, DZ), (DWD, DHT), flat_mat(p, "scr_" + k, 0.95), rot=(R(90), 0, 0))
    SCR[k].hide_render = True
SFACE = DY - 0.001


def screen(key):
    for k, o in SCR.items():
        o.hide_render = k != key


def tex_world(u, v):
    """화면 그림 픽셀(u, v) → 세계 좌표 (x, z)"""
    return DX - DWD / 2 + u / T.TW * DWD, DZ + DHT / 2 - v / T.TH * DHT


# ---------------- 등장인물 ----------------
E = S.person("enbowl", HIDE, 0, "nervous")
RS = S.person("researcher", HIDE, 0, "smile")
FACE = {"E": "nervous", "RS": "smile"}
PAPER = W.plane((0, -0.36, 0.36), (0.3, 0.42), W.img_mat(TEXP["paper"], 0.35), rot=(R(68), 0, 0), P=E["hips"])


def face(key, kind):
    J = E if key == "E" else RS
    if FACE[key] != kind:
        W.set_face(J, kind)
        FACE[key] = kind


def reset(J, loc, rz=0.0):
    J["root"].location = loc
    J["root"].rotation_euler = (0, 0, rz)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)


# ---------------- 볼링장 레인 x=0 위의 도식 ----------------
def board_x(i):
    """보드 표 칸 번호 i(0=L1 … 19=C20 … 38=R1) → 레인 위 x (볼러가 핀을 볼 때 왼쪽이 -x)"""
    return -LANE_W / 2 + LANE_W * (i + 0.5) / 39


def rboard_x(b):
    """오른손 볼러 기준 오른쪽 끝에서 b 번째 보드의 x"""
    return LANE_W / 2 - LANE_W * (b - 0.5) / 39


def strip_mat(vals, name):
    from PIL import Image
    im = Image.new("RGBA", (39, 1))
    for j, u in enumerate(vals):
        a = 0 if u <= 0 else int(255 * (0.28 + 0.62 * u / 100))
        im.putpixel((j, 0), (40, 105, 235, a))
    path = os.path.join(W.TEX, name + ".png")
    im.save(path)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mx = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    tx.interpolation = "Closest"
    em.inputs["Strength"].default_value = 1.3
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(tx.outputs["Alpha"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


ZEND = T.ZONE_END
ZSTART = [0] + ZEND[:-1]
ZPL = [W.plane(HIDE, (LANE_W, 2.0), strip_mat(T.Z[i], f"ep20_strip{i}")) for i in range(7)]
ZLINE = [W.box(HIDE, (LANE_W + 0.5, 0.025, 0.012), (32, 34, 52), 0.0) for _ in range(7)]


def text_obj(body, size, rgb, emit=1.5, rot=(0, 0, 0), align="CENTER"):
    bpy.ops.object.text_add(location=HIDE, rotation=rot)
    t = bpy.context.object
    t.data.body = body
    t.data.font = FONT
    t.data.size = size
    t.data.extrude = 0.008
    t.data.align_x = align
    t.data.align_y = "CENTER"
    t.data.materials.append(W.mat(rgb, 0.4, emit=emit))
    return t


ZNUM = [text_obj(str(e), 0.34, (255, 114, 0) if e == 43 else (32, 34, 52), 1.2 if e == 43 else 0.3) for e in ZEND]
ZTAG = [text_obj(f"Z{i + 1}", 0.2, (90, 96, 120), 0.3) for i in range(7)]
# length: 세운 글자
T43 = text_obj("43 ft", 0.32, (255, 114, 0), 1.6, rot=(R(90), 0, 0))
T60 = text_obj("60 ft", 0.32, (32, 34, 52), 0.4, rot=(R(90), 0, 0))
T17 = text_obj("17 ft", 0.42, (255, 114, 0), 1.6, rot=(R(90), 0, R(-90)))
BRK = [W.box(HIDE, (0.03, 1.0, 0.03), (255, 114, 0), 0.0, emit=2.0) for _ in range(3)]
LINE43 = W.box(HIDE, (LANE_W + 0.5, 0.05, 0.02), (255, 114, 0), 0.0, emit=3.0)
# rule31: 12번 보드 줄
B12 = W.box(HIDE, (LANE_W / 39 * 1.3, 1.0, 0.008), (255, 114, 0), 0.0, emit=3.0)
T12 = text_obj("12", 0.3, (255, 114, 0), 2.0)
BALL = W.ball((40, 40, 48))
BR = 0.17
TRAIL = [W.sphere(HIDE, 0.035, (255, 214, 60), 0.4, 0.0, seg=12) for _ in range(40)]
for o in TRAIL:
    o.data.materials[0] = W.mat((255, 214, 60), 0.4, emit=2.5)

# ratio: 1구역 보드별 막대
BAR = []
CEN = range(17, 22)
OUTL, OUTR = range(2, 7), range(32, 37)
for j, u in enumerate(T.Z[0]):
    c = (255, 114, 0) if j in CEN else ((32, 60, 160) if j in OUTL or j in OUTR else (200, 208, 224))
    BAR.append(W.box(HIDE, (LANE_W / 39 * 0.82, 0.06, 1.0), c, 0.0, emit=0.6 if j in CEN else 0.0))
RT = {"c": text_obj("100", 0.09, (255, 114, 0), 1.5, rot=(R(90), 0, 0)),
      "l": text_obj("19", 0.09, (32, 60, 160), 0.8, rot=(R(90), 0, 0)),
      "r": text_obj("25", 0.09, (32, 60, 160), 0.8, rot=(R(90), 0, 0)),
      "cl": text_obj("100 ÷ 19 = 5.2", 0.075, (32, 34, 52), 0.5, rot=(R(90), 0, 0)),
      "cr": text_obj("100 ÷ 25 = 4.0", 0.075, (32, 34, 52), 0.5, rot=(R(90), 0, 0)),
      "L": text_obj("L", 0.13, (32, 34, 52), 0.4, rot=(R(90), 0, 0)),
      "R": text_obj("R", 0.13, (32, 34, 52), 0.4, rot=(R(90), 0, 0))}
RTBG = {k: W.box(HIDE, (0.6, 0.01, 0.13), (255, 255, 255), 0.02, emit=0.6) for k in ("cl", "cr")}
# zvol: 구역별 오일량 블록
ZB = [W.box(HIDE, (0.8, 1.0, 1.0), T.ZCOL[i], 0.01, emit=0.15) for i in range(7)]
ZBT = [text_obj(f"{v}", 0.36, (32, 34, 52), 0.3, rot=(R(90), 0, R(-90))) for v in T.ZONE_VOL]
ZBT7 = text_obj("0.15 mL", 0.16, (255, 114, 0), 1.6, rot=(R(90), 0, R(-90)))
MLT = text_obj("mL", 0.2, (90, 96, 120), 0.3, rot=(R(90), 0, R(-90)))

W.lights_world()
S._fill_light((X - 0.5, 1.0, 2.6), 200, color=(0.95, 0.98, 1.0))
cam = W.camera()
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))
sc.render.film_transparent = False


# ---------------- 도구 ----------------
def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def lerpv(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def look2(loc, target, lens, roll=0.0, focus=None, fstop=None):
    W.look(cam, loc, target, lens)
    if roll:
        d = (Vector(target) - Vector(loc)).normalized()
        cam.rotation_quaternion = Quaternion(d, R(roll)) @ cam.rotation_quaternion
    cam.data.dof.use_dof = focus is not None
    if focus is not None:
        cam.data.dof.focus_distance = focus
        cam.data.dof.aperture_fstop = fstop or 2.8


def whip(t, amt=25.0, d=0.18):
    return amt * (1 - smooth(t / d))


def ceiling(on):
    for o in CEIL:
        o.hide_render = not on


# 안전 영역(1080x1920): 글자·피사체는 x 60~1020, y 230~1250
SY0, SY1, SX0, SX1 = 230 / 1920, 1250 / 1920, 60 / 1080, 1020 / 1080


def screen_cam(rect, d=2.2, roll=0.0, yaw=0.0):
    """화면 그림의 영역 rect=(u0, v0, u1, v1) 가 안전 영역에 꽉 차게, 화면을 정면에서 보는 카메라"""
    u0, v0, u1, v1 = rect
    x0, z1 = tex_world(u0, v0)
    x1, z0 = tex_world(u1, v1)
    hf = max((z1 - z0) / (SY1 - SY0), (x1 - x0) / ((SX1 - SX0) * 9 / 16))
    cx = (x0 + x1) / 2 - ((SX0 + SX1) / 2 - 0.5) * hf * 9 / 16
    cz = (z0 + z1) / 2 + ((SY0 + SY1) / 2 - 0.5) * hf
    lens = 36.0 * d / hf
    reset(E, HIDE)          # 화면 정면 컷에서는 앤볼이 카메라 앞을 가리지 않게 뺀다
    look2((cx + yaw, SFACE - d, cz), (cx, SFACE, cz), lens, roll)


def rect_lerp(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def hide_lane():
    for o in ZPL + ZLINE + ZNUM + ZTAG + [T43, T60, T17, LINE43, B12, T12, BALL] + BRK + TRAIL + BAR + list(RT.values()) + \
            list(RTBG.values()) + ZB + ZBT + [ZBT7, MLT]:
        o.location = HIDE


def zones_on(k_list):
    """구역 띠: k_list[i] = 0..1 (i 구역이 깔린 정도)"""
    for i, k in enumerate(k_list):
        a, b = ZSTART[i] * FT, ZEND[i] * FT
        if k <= 0:
            ZPL[i].location = HIDE
            ZLINE[i].location = HIDE
            ZNUM[i].location = HIDE
            ZTAG[i].location = HIDE
            continue
        ln = (b - a) * k
        ZPL[i].location = (0, a + ln / 2, 0.004)
        ZPL[i].scale = (LANE_W / 2, ln / 2, 1)
        if k >= 1:
            ZLINE[i].location = (0, b, 0.006)
            ZNUM[i].location = (LANE_W / 2 + 0.42, b, 0.075)
            ZNUM[i].scale = (1, 1, 1)
            ZTAG[i].location = (-LANE_W / 2 - 0.42, (a + b) / 2, 0.075)


def ball_path(y):
    """오른손 볼: 파울라인 15번 보드 → 43피트에서 12번 보드(바깥으로) → 헤드핀 쪽 17.5번 보드로 꺾임"""
    y43 = 43 * FT
    if y <= y43:
        u = y / y43
        b = 15 - 3 * (1 - (1 - u) ** 2)
    else:
        u = (y - y43) / (LW - 0.9 - y43)
        b = 12 + 5.5 * u ** 1.6
    return rboard_x(b)


def put_ball(y, trail_from=None):
    x = ball_path(y)
    BALL.location = (x, y, BR)
    BALL.rotation_euler = (-y / BR, 0, 0)
    if trail_from is not None:
        n = len(TRAIL)
        for i, o in enumerate(TRAIL):
            yy = trail_from + (y - trail_from) * i / n
            o.location = (ball_path(yy), yy, 0.02) if yy < y - 0.2 else HIDE


# ---------------- 프레임 ----------------
def frame(f):
    t = f / FPS
    name = next((n for n, a, b in SHOTS if a <= t < b), SHOTS[-1][0])
    a, e_ = SH[name]
    tt, dur = t - a, e_ - a
    u = tt / dur
    hide_lane()
    ceiling(True)
    for J in (E, RS):
        reset(J, HIDE)
    PAPER.hide_render = True
    lab = name in ("hook", "info", "volume", "table", "units", "stack", "lr", "summary")
    if lab:
        screen({"hook": "hook", "info": "info", "volume": "vol", "table": "table", "units": "units",
                "stack": f"stack{min(7, 1 + int(max(0, u - 0.05) / 0.62 * 7))}", "lr": "lr", "summary": "table"}[name])
        # 연구원: 화면 오른쪽, 화면을 가리킴
        reset(RS, (DX + 1.25, DY - 0.55, 0), R(-28))
        RS["shR"].rotation_euler = (R(-10), R(105) + R(5) * math.sin(t * 2.4), 0)
        RS["head"].rotation_euler.z = R(-18) + R(6) * math.sin(t * 1.3)
        face("RS", "happy" if name in ("summary",) else "smile")
    else:
        screen("none")
        ceiling(False)
        zones_on([1.0] * 7)

    if name == "hook":
        reset(E, (DX - 0.5, DY - 2.9, 0), R(12))
        PAPER.hide_render = False
        E["shR"].rotation_euler = (R(-55), 0, R(10))
        E["shL"].rotation_euler = (R(-55), 0, R(-10))
        E["head"].rotation_euler = (R(-12), R(8) * math.sin(t * 3.0), 0)
        face("E", "nervous")
        if u < 0.5:
            k = smooth(u / 0.5)
            look2(lerpv((DX - 0.2, DY - 4.9, 0.22), (DX - 0.35, DY - 4.6, 0.3), k), (DX - 0.4, DY - 1.0, 1.25), 18, roll=-7 + 3 * k)
        else:
            k = (tt - dur * 0.5)
            r = (0, 0, T.TW, T.TH)
            screen_cam(r, d=3.0, roll=whip(k, 18))
    elif name == "info":
        reset(E, (DX - 0.35, DY - 1.9, 0), R(205))
        face("E", "focus")
        E["head"].rotation_euler = (R(14), 0, 0)
        if u < 0.38:
            k = smooth(u / 0.38)
            look2(lerpv((DX + 2.3, DY - 3.6, 0.5), (DX + 2.1, DY - 3.3, 0.55), k), (DX + 0.25, DY - 0.7, 1.25), 21, roll=6)
        else:
            k = smooth((u - 0.38) / 0.62)
            screen_cam(rect_lerp((100, 300, 2700, 2650), (120, 900, 2680, 2400), k), d=2.0, roll=whip(tt - dur * 0.38, 15))
    elif name == "volume":
        reset(E, (DX - 0.9, DY - 2.2, 0), R(200))
        k = smooth(u)
        screen_cam(rect_lerp((60, 350, 2740, 3000), (150, 1150, 2650, 2850), k), d=2.4, roll=-3 + 3 * k)
    elif name == "table":
        reset(E, (DX - 0.4, DY - 2.0, 0), R(185))
        E["head"].rotation_euler = (R(20), 0, 0)
        face("E", "wow")
        if u < 0.42:
            k = smooth(u / 0.42)
            look2(lerpv((DX - 1.6, DY - 3.9, 3.3), (DX - 1.2, DY - 3.6, 3.0), k), (DX - 0.1, DY - 0.6, 1.0), 22, roll=-8)
        else:
            screen_cam((60, 300, 2740, 3600), d=2.6, roll=whip(tt - dur * 0.42, -16))
    elif name == "units":
        reset(E, (DX - 0.4, DY - 2.0, 0), R(185))
        k = smooth(u / 0.85)
        # 1구역 줄: 바깥(L1~) → 가운데(C20)
        y0, y1 = T.TAB_Y0 - 300, T.TAB_Y0 + T.TAB_RH + 120
        x0 = T.TAB_X0 - 380 + k * (T.TAB_CW * 15)
        screen_cam((x0, y0, x0 + T.TAB_CW * 14 + 380, y1), d=1.6, roll=2)
    elif name == "stack":
        reset(E, (DX - 0.4, DY - 2.0, 0), R(185))
        k = smooth(u)
        screen_cam(rect_lerp((40, 400, 2760, 3700), (200, 700, 2650, 3100), k), d=2.6, roll=-2 + 4 * k)
    elif name == "lr":
        reset(E, (DX - 0.65, DY - 1.5, 0), R(65))
        face("E", "wow")
        RS["root"].location = (DX + 0.75, DY - 1.5, 0)
        RS["root"].rotation_euler.z = R(-65)
        RS["shR"].rotation_euler = (R(-50) + R(10) * math.sin(t * 3), R(20), 0)
        if u < 0.35:
            k = smooth(u / 0.35)
            look2(lerpv((DX - 0.1, DY - 7.6, 1.0), (DX + 0.1, DY - 7.2, 1.05), k), (DX + 0.05, DY - 1.5, 0.95), 50,
                  focus=5.8, fstop=2.2)
        else:
            k = smooth((u - 0.35) / 0.6)
            screen_cam(rect_lerp((150, 330, 2650, 2100), (100, 1450, 2700, 3700), k), d=2.0, roll=whip(tt - dur * 0.35, 14))
    elif name == "summary":
        reset(E, (DX - 0.7, DY - 2.4, 0), R(10))
        face("E", "happy")
        E["shL"].rotation_euler = (0, R(-150) + R(15) * math.sin(t * 8), 0)
        k = smooth(u / 0.7)
        look2(lerpv((DX + 0.4, DY - 7.0, 3.0), (DX + 0.3, DY - 6.0, 1.4), k), (DX + 0.1, DY - 1.5, 1.0), 24)
    elif name == "zones":
        zones_on([smooth((u - 0.06 - i * 0.105) / 0.09) for i in range(7)])
        reset(E, (-0.85, -0.5, 0), R(165))
        face("E", "focus")
        k = smooth(u)
        look2(lerpv((0.05, -3.4, 3.4), (0.0, -2.6, 3.9), k), (0.0, 7.2 + 1.0 * k, 0.0), 26, roll=-4 + 6 * k)
    elif name == "length":
        LINE43.location = (0, 43 * FT, 0.01)
        T43.location = (-LANE_W / 2 - 0.15, 43 * FT, 0.3)
        T60.location = (-LANE_W / 2 - 0.15, LW - 0.2, 0.75)
        y = 1.0 + (LW - 1.5) * smooth((tt - 0.3) / (dur * 0.9))
        put_ball(y, trail_from=max(0.5, y - 5))
        if u < 0.5:
            k = smooth(u / 0.5)
            look2(lerpv((-0.62, 9.3, 0.3), (-0.6, 10.0, 0.32), k), (0.1, 15.5, 0.15), 22, roll=4)
        else:
            k = smooth((u - 0.5) / 0.5)
            y43 = 43 * FT
            BRK[0].location = (-LANE_W / 2 - 0.2, (y43 + LW) / 2, 0.05)
            BRK[0].scale = (1, (LW - y43), 1)
            BRK[1].location = (-LANE_W / 2 - 0.2, y43, 0.05)
            BRK[1].scale = (6, 0.03, 1)
            BRK[2].location = (-LANE_W / 2 - 0.2, LW, 0.05)
            BRK[2].scale = (6, 0.03, 1)
            T17.location = (-LANE_W / 2 - 0.25, (y43 + LW) / 2, 0.5)
            T43.location = HIDE
            look2(lerpv((-4.2, 12.2, 2.6), (-4.0, 13.4, 2.4), k), (0.0, 15.6, 0.1), 30, roll=-whip(tt - dur * 0.5, 14))
    elif name == "rule31":
        LINE43.location = (0, 43 * FT, 0.01)
        B12.location = (rboard_x(12), 43 * FT, 0.007)
        B12.scale = (1, 2.6, 1)
        T12.location = (rboard_x(12) + 0.33, 43 * FT - 0.5, 0.03)
        T43.location = (-LANE_W / 2 - 0.15, 43 * FT, 0.3)
        y = 6.0 + (LW - 7.0) * smooth((tt - 0.2) / (dur * 0.85))
        put_ball(y, trail_from=5.5)
        k = smooth(u)
        cy = min(y - 4.0, 9.5)
        look2((0.45, cy, 2.1 - 0.3 * k), (0.0, cy + 6.5, 0.0), 30, roll=-3)
    elif name in ("ratio", "calc"):
        for j, (o, uu) in enumerate(zip(BAR, T.Z[0])):
            g = smooth((tt - 0.1 - 0.015 * abs(j - 19)) / 0.5) if name == "ratio" else 1.0
            h = max(0.004, uu / 100 * 0.7 * g)
            o.location = (board_x(j), 0.9, h / 2)
            o.scale = (1, 1, h)
        lift = 0.06
        if name == "ratio" and u > 0.35 or name == "calc":
            RT["c"].location = (0.0, 0.9, 0.7 + lift + 0.06)
            RT["l"].location = (board_x(4), 0.9, 0.2 + lift + 0.06)
            RT["r"].location = (board_x(34), 0.9, 0.3 + lift + 0.06)
        RT["L"].location = (-LANE_W / 2 - 0.1, 0.9, 0.08)
        RT["R"].location = (LANE_W / 2 + 0.1, 0.9, 0.08)
        if name == "ratio":
            reset(E, (-1.05, 0.2, 0), R(-120))
            face("E", "focus")
            k = smooth(u)
            look2(lerpv((0.0, -1.9, 0.62), (0.0, -1.6, 0.66), k), (0.0, 0.9, 0.46), 46, roll=0)
        else:
            reset(E, (-1.05, 0.2, 0), R(-120))
            face("E", "wow")
            kc = ease_out((tt - 0.3) / 0.4)
            kr = ease_out((tt - dur * 0.45) / 0.4)
            if kc > 0:
                RT["cl"].location = (-0.24, 0.5, 1.02)
                RT["cl"].scale = (kc,) * 3
                RTBG["cl"].location = (-0.24, 0.52, 1.02)
                RTBG["cl"].scale = (kc,) * 3
            if kr > 0:
                RT["cr"].location = (0.24, 0.5, 0.86)
                RT["cr"].scale = (kr,) * 3
                RTBG["cr"].location = (0.24, 0.52, 0.86)
                RTBG["cr"].scale = (kr,) * 3
            k = smooth(u / 0.6)
            look2(lerpv((0.0, -1.7, 0.7), (0.1, -1.9, 1.0), k), (0.0, 0.9, 0.7 + 0.08 * k), 34, roll=4 * k)
    elif name == "zvol":
        for i, v in enumerate(T.ZONE_VOL):
            a_, b_ = ZSTART[i] * FT, ZEND[i] * FT
            g = smooth((tt - 0.1 - i * 0.18) / 0.4)
            h = max(0.01, v * 0.22 * g)
            ZB[i].location = (0, (a_ + b_) / 2, h / 2)
            ZB[i].scale = (1, (b_ - a_) - 0.06, h)
            if g > 0.5 and i < 6:
                ZBT[i].location = (-0.1, (a_ + b_) / 2, h + 0.22)
        MLT.location = (-0.1, (ZSTART[0] * FT + ZEND[0] * FT) / 2, ZB[0].scale.z + 0.5)
        if u < 0.6:
            k = smooth(u / 0.6)
            look2(lerpv((-3.4, -2.2, 2.0), (-3.5, 2.6, 1.7), k), lerpv((0.0, 4.2, 0.5), (0.0, 8.6, 0.3), k), 24, roll=-5)
        else:
            k = smooth((u - 0.6) / 0.4)
            y7 = (ZSTART[6] + ZEND[6]) / 2 * FT
            ZBT7.location = (-0.05, y7, 0.2)
            look2(lerpv((-1.35, y7 - 1.2, 0.42), (-1.2, y7 - 0.9, 0.38), k), (0.0, y7, 0.12), 45, roll=whip(tt - dur * 0.6, 12))


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료 bg.png: 볼링장 레인 위 구역 띠(43 강조)와 놀란 앤볼"""
    hide_lane()
    ceiling(False)
    screen("none")
    zones_on([1.0] * 7)
    LINE43.location = (0, 43 * FT, 0.01)
    reset(E, (0.6, 0.9, 0), R(18))
    face("E", "wow")
    E["shL"].rotation_euler = (0, R(-140), 0)
    look2((0.25, -2.6, 2.6), (0.15, 6.5, 0.2), 24, roll=-5)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and sys.argv[3] == "thumb":
    thumb()
elif __name__ == "__main__":
    for f in parse(sys.argv[3]):
        frame(f)
        sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", f, flush=True)
