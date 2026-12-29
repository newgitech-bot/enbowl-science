"""EP.29 오일패턴 공략 1편: 2026 KBA 38. 샷 타이밍은 timeline.json(초)을 따른다.
사용법: python anim_ep29.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)
1부 = 정비표 비행(sheet_fly.py), 2부 = 정비표 로드 표대로 쌓은 3D 오일 레인(oil_lane.py)
장소: 정비표 · 볼링장 world.alley() 기본(레인 x=0) · 프로샵 sets.proshop(60)
등장인물: 앤볼(오른손, 주황 라인) · 청소년 볼러 kid(왼손, 파랑 라인) · 프로샵 사장(proshop)
샷: hook·info·ratio(정비표) / fresh(오일이 자라나는 옆 낮은 광각 → 볼 옆 추적 → 38피트 경계 망원)
    rule(뒤 높은 망원: 9번 보드) / right(발 자리 낮은 광각 → 뒤 높은 라인 → 핀 덱) / left(보드별 막대 비교 정면 → 왼쪽 뒤 라인 → 핀 덱)
    rev(빠져나가는 구간 비스듬한 부감) / burn(오일 골이 파이는 접사 → 핀 앞) / burnR(뒤 높은 데서 라인 이동) / burnL(왼쪽 뒤)
    carry(38피트 뒤 접사 → 핀 앞) / fix(프로샵) / tell(두 길 비교) / summary(크레인 다운)
"""
import json
import math
import os
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W        # noqa: E402
import sets as S         # noqa: E402
import oil_lane as O     # noqa: E402
import sheet_fly as SF   # noqa: E402
from ep29_beats import BEATS, FIELDS, FWD, REV, LENGTH   # noqa: E402

R = math.radians
FPS = 24
tl = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], round(s["start"] * FPS), round(s["end"] * FPS)) for s in tl["shots"]]
TIMES = {s["name"]: (s["start"], s["end"]) for s in tl["shots"]}
SHEET_SHOTS = ("hook", "info", "ratio")

bpy.ops.wm.read_factory_settings(use_empty=True)
L, BR, FT = W.L, 0.17, O.FT
HIDE = (0, 0, -9)
scn = bpy.context.scene
STAGE = {}


def stage(name, build):
    """build() 가 만든 물체를 따로 묶어, 안 쓰는 무대는 렌더에서 뺀다."""
    before = set(bpy.data.objects)
    r = build()
    c = bpy.data.collections.new(name)
    scn.collection.children.link(c)
    for o in set(bpy.data.objects) - before:
        for u in list(o.users_collection):
            u.objects.unlink(o)
        c.objects.link(o)
    STAGE[name] = c
    return r


def build_sheet():
    st = SF.SheetStage(os.path.join(W.ROOT, "assets/oilsheets/kba38_2026_pad.png"), (2550, 3300), FIELDS, BEATS, TIMES)
    st.lights()
    return st


def build_alley():
    W.alley()
    W.lights_world()
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.energy = 1.35
        elif o.type == "LIGHT" and o.name.startswith("a") and o.data.type == "AREA":
            o.data.energy *= 0.66
    return W.pin_set(0.0, "m")


SHEET = stage("sheet", build_sheet)
PINS = stage("alley", build_alley)
P0 = {p.name: p.location.copy() for p in PINS}
PP = [P0[p.name] for p in PINS]
Y1 = PP[0].y
SHX = 60.0
stage("shop", lambda: S.proshop(SHX))


def _cover():
    out = []
    for o in STAGE["alley"].objects:
        if o.type != "MESH":
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        x, y, z = ([v[i] for v in bb] for i in range(3))
        if min(x) < 0.9 and max(x) > -0.9 and min(y) < 18.8 and max(y) > 16.9 and max(z) > 0.5 and min(z) < 6:
            out.append(o)
    return out


bpy.context.view_layer.update()
COVER = _cover()
HIGH = [o for o in STAGE["alley"].objects if o.type == "MESH" and -3 < o.location.y < 1 and o.location.z > 2.2 and abs(o.location.x) < 6]  # 점수 모니터

# ---------------- 라인 (그 손 기준 보드 번호, 피트) ----------------
POC = 57.2          # 1번 핀에 닿는 거리(피트)
RB = 16.0           # 포켓에 들어갈 때 볼 가운데 보드(그림 기준)
P_R = O.Path([(0, 10.6), (15, 8), (30, 6.9), (38, 7.0), (POC, RB)], "R")
P_L = O.Path([(0, 10.6), (15, 8), (30, 6.9), (38, 7.0), (POC, RB)], "L")
P_REV = O.Path([(0, 14.0), (15, 10.6), (30, 8.6), (38, 9.0), (POC, RB)], "R")       # 회전 많은 볼러
P_EARLY = O.Path([(0, 10.6), (15, 8), (26, 7.6), (38, 11.0), (POC, 21.0)], "R")      # 마른 레인: 일찍 꺾임
P_EARLY_L = O.Path([(0, 10.6), (15, 8), (26, 7.6), (38, 11.0), (POC, 21.0)], "L")
P_R2 = O.Path([(0, 12.6), (15, 9), (30, 7.6), (38, 8.0), (POC, RB)], "R")            # 발 2 · 보는 곳 1
P_L2 = O.Path([(0, 11.6), (15, 8.5), (30, 7.2), (38, 7.6), (POC, RB)], "L")
P_LATE = O.Path([(0, 10.6), (15, 8), (30, 6.7), (44, 6.5), (POC, 12.0)], "R")        # 캐리다운: 늦게 꺾임

EARLY, LATE = (255, 205, 40), (176, 96, 255)


def build_play():
    g = {"oil": O.OilLane(FWD, REV, LENGTH)}
    g["ln"] = {k: O.Line(c, r, halo=k != "old") for k, c, r in (("R", O.RIGHT, 0.017), ("L", O.LEFT, 0.017), ("old", (250, 250, 250), 0.009),
                                               ("early", EARLY, 0.017), ("late", LATE, 0.017), ("rev", (235, 30, 110), 0.017))}
    lb = {}
    for k, txt, c in (("feetR", "발 18번", O.RIGHT), ("arrR", "8번", O.RIGHT), ("exR", "7번", O.RIGHT), ("feetL", "발 18번", O.LEFT),
                      ("arrL", "8번", O.LEFT), ("exL", "7번", O.LEFT), ("ft40", "38피트", (32, 36, 72)), ("ex9", "7번 보드", O.RIGHT),
                      ("low", "회전 적음", O.RIGHT), ("high", "회전 많음", (225, 40, 100)), ("f2", "발 2보드", O.RIGHT), ("a1", "보는 곳 1보드", O.RIGHT),
                      ("f1L", "발 1보드", O.LEFT), ("early", "일찍 · 두껍게", (205, 140, 0)), ("late", "늦게 · 얇게", (130, 60, 215)),
                      ("b500", "550", O.LEFT), ("b650", "550", O.RIGHT), ("sideL", "왼손 쪽 8 · 9번", O.LEFT), ("sideR", "오른손 쪽 8 · 9번", O.RIGHT),
                      ("cd", "묻어 나간 오일", (32, 36, 72))):
        lb[k] = O.Label(txt, c)
    g["lb"] = lb
    # 38피트 경계선, 발 자리 표시, 화살표 자리 고리
    g["l40"] = W.box(HIDE, (1.3, 0.035, 0.012), None, 0.0, m=O.glow((255, 50, 50)))
    g["foot"] = {}
    for h, c in (("R", O.RIGHT), ("L", O.LEFT)):
        e = W.empty("foot" + h, HIDE)
        for dx in (-0.075, 0.075):
            W.box((dx, 0, 0), (0.1, 0.26, 0.012), None, 0.004, m=O.glow(c), P=e)
        g["foot"][h] = e
    g["ring"] = []
    for c in (O.RIGHT, O.LEFT):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.013, location=HIDE)
        o = bpy.context.object
        o.data.materials.append(O.glow(c, 1.3))
        g["ring"].append(o)
    # 보드별 총량 막대 (정비표 그래프 값 그대로)
    tot, *_ = O.totals(FWD, REV)
    g["bars"] = []
    for i, v in enumerate(tot):
        hot = i + 1 == 7 or 39 - i == 7
        col = (O.LEFT if i < 19 else O.RIGHT) if hot else (196, 208, 232)
        o = W.box(HIDE, (1, 1, 1), col, 0.0, emit=0.7 if hot else 0.1)
        g["bars"].append((o, v))
    g["E"] = S.person("enbowl", HIDE, math.pi, "focus")
    g["K"] = S.person("kid", HIDE, math.pi, "focus")
    g["be"] = W.ball(W.CHAR)
    g["bk"] = W.ball((90, 40, 170))
    return g


G = stage("play", build_play)
oil, LN, LB, E, K = G["oil"], G["ln"], G["lb"], G["E"], G["K"]
FACE = {}


def build_fix():
    g = {"O": S.person("proshop", HIDE, 0, "smile"), "E": S.person("enbowl", HIDE, 0, "smile")}
    g["shiny"] = W.sphere(HIDE, 0.2, (40, 110, 255), 0.03, 1.0, seg=64)
    g["dull"] = W.sphere(HIDE, 0.2, (40, 110, 255), 0.95, 0.0, seg=64)
    # 거친 표면: 잔 흠집 무늬(노이즈 범프)
    m = bpy.data.materials.new("sanded")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = W.srgb((86, 122, 190))
    p.inputs["Roughness"].default_value = 0.95
    nz, bp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    nz.inputs["Scale"].default_value = 60
    bp.inputs["Strength"].default_value = 0.35
    nt.links.new(nz.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    g["dull"].data.materials[0] = m
    for x, c in ((-0.42, (40, 110, 255)), (0.42, (86, 122, 190))):
        W.box((SHX + 0.3 + x, 1.5, 0.45), (0.5, 0.5, 0.9), (246, 246, 250), 0.03)
        W.box((SHX + 0.3 + x, 1.24, 0.6), (0.4, 0.02, 0.1), W.ORANGE, 0.0)
    g["l1"], g["l2"] = O.Label("광이 나는 표면", (96, 100, 120)), O.Label("거친 표면", O.RIGHT)
    return g


FX = stage("fix", build_fix)
cam = W.camera()
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))
BG = scn.world.node_tree.nodes["Background"]


def show(*names):
    for k, c in STAGE.items():
        c.hide_render = k not in names


# ---------------- 도구 ----------------
smooth = SF.smooth


def look2(loc, target, lens, roll=0.0, focus=None, fstop=2.8):
    cam.data.type = "PERSP"
    W.look(cam, loc, target, lens)
    if roll:
        d = (Vector(target) - Vector(loc)).normalized()
        cam.rotation_quaternion = Quaternion(d, R(roll)) @ cam.rotation_quaternion
    cam.data.dof.use_dof = focus is not None
    if focus is not None:
        cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = focus, fstop


def lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def whip(t, amt=18.0, d=0.18):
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


def face(J, kind):
    if FACE.get(id(J)) != kind:
        W.set_face(J, kind)
        FACE[id(J)] = kind


def reset(J, loc, rz=math.pi):
    J["root"].location, J["root"].rotation_euler = loc, (0, 0, rz)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)


def hold_pose(J, b=None):
    J["shR"].rotation_euler, J["shL"].rotation_euler = (R(-35), 0, R(8)), (R(-35), 0, R(-8))
    if b:
        bpy.context.view_layer.update()
        b.location = J["root"].matrix_world @ Vector((0, -0.42, 0.62))


def eye(J):
    bpy.context.view_layer.update()
    return J["head"].matrix_world @ Vector((0, -0.32, J["hz"] + 0.02))


Y0, YF, REL, TA = -4.0, -0.6, 0.86, 1.9


def approach(J, x, u, hand="R"):
    reset(J, (x, Y0 + (YF - Y0) * min(1, u / 0.9) ** 1.2, -0.03 * smooth((u - 0.7) / 0.2)))
    J["hips"].rotation_euler.x = R(-20) * smooth((u - 0.6) / 0.3)
    ph = min(u, 0.75) / 0.75 * 4 * math.pi
    amp, k = R(26) * (1 - smooth((u - 0.7) / 0.1)), smooth((u - 0.7) / 0.2)
    a, b = ("L", "R") if hand == "R" else ("R", "L")      # a = 미끄러지는 발
    J["leg" + a].rotation_euler.x = amp * math.sin(ph) + R(35) * k
    J["leg" + b].rotation_euler.x = -amp * math.sin(ph) - R(55) * k
    J["sh" + b].rotation_euler = (R(keys(u, [(0, 35), (0.18, 50), (0.38, -5), (0.62, -75), (0.82, 5), (REL, 35), (1.0, 125)])), 0, 0)
    sg = 1 if hand == "R" else -1
    J["sh" + a].rotation_euler = (R(-20) * (1 - smooth((u - 0.3) / 0.3)), sg * R(-75) * smooth((u - 0.3) / 0.4), 0)


def hand_pos(J, side):
    bpy.context.view_layer.update()
    s, h = J["sh" + side].matrix_world.translation, J["hand" + side].matrix_world.translation
    return h + (h - s).normalized() * BR * 0.9


def roll_ball(b, path, s):
    """길 위 비율 s(0~1)에 볼을 둔다"""
    ft = max(0.0, min(1.0, s)) * path.end
    x, y = path.xy(ft)
    b.location = (x, y, BR + 0.55 * oil.height(x, y))
    b.rotation_euler = (-y / BR, 0, 0)


def throw(J, b, path, t, x, travel=1.9):
    """스텝 → 릴리스 → 레인. 반환: 길 위 비율(릴리스 전 0, 1 넘으면 핀)"""
    approach(J, x, min(t / TA, 1.0), path.hand)
    tr = TA * REL
    if t < tr:
        b.location = hand_pos(J, path.hand)
        return 0.0
    s = (t - tr) / travel
    roll_ball(b, path, s)
    if s < 0.12:
        b.location = hand_pos(J, path.hand).lerp(b.location, smooth(s / 0.12))
    return s


# ---------------- 핀 (EP.25 의 넘어짐 순서, 코드로 만든 그림) ----------------
def nv(x, y):
    return Vector((x, y, 0)).normalized()


STRIKE = [(0, 0.0, nv(-0.5, 0.866), 0.34), (2, 0.08, nv(0.5, 0.866), 0.34), (4, 0.3, nv(-0.5, 0.866), 0.34), (8, 0.45, nv(0.3, 1), 0.5),
          (1, 0.2, nv(-0.5, 0.866), 0.34), (3, 0.38, nv(-0.5, 0.866), 0.34), (6, 0.56, nv(-0.2, 1), 0.4), (5, 0.24, nv(0.5, 0.866), 0.34),
          (9, 0.42, nv(0.2, 1), 0.4), (7, 0.5, nv(-0.1, 1), 0.4)]
MIRROR = [0, 2, 1, 5, 4, 3, 9, 8, 7, 6]
STRIKE_L = [(MIRROR[i], a, Vector((-d.x, d.y, 0)), s) for i, a, d, s in STRIKE]
HIGH_HIT = [p for p in STRIKE if p[0] not in (3, 5)]          # 두껍게: 4번·6번이 남은 그림
LIGHT_HIT = [p for p in STRIKE if p[0] not in (4, 9)]         # 얇게: 5번·10번이 남은 그림


def pins(mode=None, ts=-1.0):
    for p in PINS:
        p.rotation_mode = "QUATERNION"
        p.location = P0[p.name].copy()
        p.rotation_quaternion = Quaternion()
    for i, a, d, dist in mode or ():
        ta = ts - a
        if ta <= 0:
            continue
        k = smooth(ta / 0.4)
        p = PINS[i]
        p.rotation_quaternion = Quaternion(Vector((0, 0, 1)).cross(d).normalized(), math.pi / 2 * k)
        p.location = PP[i] + d * (dist * k) + Vector((0, 0, 0.05 * math.sin(math.pi * k)))


def ball_through(b, path, ts):
    """핀에 닿은 뒤 뒤로 빠져나감"""
    x, y = path.xy(path.end)
    x0, y0 = path.xy(path.end - 2)
    d = Vector((x - x0, y - y0, 0)).normalized()
    q = Vector((x, y, BR)) + d * ts * 2.4
    b.location = q if q.y < L + 0.7 else HIDE


def hit(b, path, s, travel, mode):
    ts = (s - 1) * travel
    pins(mode, ts)
    if ts > 0:
        ball_through(b, path, ts)


def lab(k, x, y, z, size=0.03, a=1.0):
    LB[k].set((x, y, z), cam, size, a)


def marks(hand, feet, arrow, k=1.0):
    e = G["foot"][hand]
    e.location = (O.bx(feet, hand), -3.4, 0.012) if k > 0.02 else HIDE
    e.scale = (k, k, 1)
    r = G["ring"][0 if hand == "R" else 1]
    x = O.bx(arrow, hand)
    r.location = (x, 15 * FT, oil.height(x, 15 * FT) + 0.02) if k > 0.02 else HIDE


def frame(f):
    name, f0, f1 = next((s for s in SHOTS if s[1] <= f < s[2]), SHOTS[-1])
    t, dur = (f - f0) / FPS, (f1 - f0) / FPS
    if name in SHEET_SHOTS:
        show("sheet")
        BG.inputs["Color"].default_value = (0.8, 0.82, 0.88, 1)
        BG.inputs["Strength"].default_value = 0.6
        SHEET.frame(f / FPS, cam, "happy" if name == "hook" else "wow" if name == "ratio" else "smile")
        return
    BG.inputs["Color"].default_value = W.srgb((210, 220, 245))
    BG.inputs["Strength"].default_value = 0.36
    if name == "fix":
        return fix(t, dur)
    show("alley", "play")
    for J in (E, K):
        J["root"].location = HIDE
        face(J, "focus")
    be, bk = G["be"], G["bk"]
    for b in (be, bk):
        b.location, b.rotation_euler = HIDE, (0, 0, 0)
    for o in list(LN.values()) + list(LB.values()):
        o.hide()
    for o in [G["l40"]] + G["ring"] + list(G["foot"].values()) + [x for x, _ in G["bars"]]:
        o.location = HIDE
    for o in COVER + HIGH:
        o.hide_render = False
    G["oil"].o.hide_render = False
    oil.reset()
    pins()
    SHOT[name](t, dur, be, bk)


def monitors(on):
    for o in HIGH:
        o.hide_render = not on


def cover(on):
    for o in COVER:
        o.hide_render = not on


# ---------------- 2부 장면 ----------------
def s_fresh(t, dur, be, bk):
    c, tc = cut(t, [dur * 0.36, dur * 0.7])
    G["l40"].location = (0, LENGTH * FT, 0.006)
    g = smooth((t - 0.1) / 1.4)
    oil.update(grow=max(0.02, g))
    if c == 0:       # 옆 낮은 광각: 오일이 자라남
        u = smooth(tc / (dur * 0.36))
        look2((1.15 - 0.2 * u, -1.1 + 1.0 * u, 1.05 - 0.15 * u), (0.0, 5.2, 0.0), 22, roll=6 - 4 * u)
    elif c == 1:     # 볼 옆을 따라가는 카메라
        s = 0.1 + 0.62 * tc / (dur * 0.34)
        roll_ball(be, P_R, s)
        LN["R"].set(P_R, oil, s)
        y = be.location.y
        look2((1.5, y - 1.5, 0.75), (0.1, y + 0.9, 0.12), 26, roll=-5 + whip(tc))
        lab("ft40", 0.55, LENGTH * FT, 0.42, 0.03)
    else:            # 38피트 경계 뒤에서 꺾임
        s = 0.55 + 0.45 * smooth(tc / (dur * 0.26))
        roll_ball(be, P_R, min(s, 0.985))
        LN["R"].set(P_R, oil, min(s, 0.985), thick=1.2)
        look2((-0.75, LENGTH * FT - 3.6, 1.25), (0.08, LENGTH * FT + 1.6, 0.0), 32, roll=4 + whip(tc, -14))
        lab("ft40", -0.5, LENGTH * FT, 0.36, 0.03)


def s_rule(t, dur, be, bk):
    oil.update()
    monitors(False)
    G["l40"].location = (0, LENGTH * FT, 0.006)
    x = O.bx(7)
    u = smooth(t / dur)
    look2((0.35, LENGTH * FT - 5.6 + 1.6 * u, 2.3 - 0.5 * u), (0.16, LENGTH * FT + 0.2, 0.3), 40, roll=-3)
    k = smooth((t - 1.2) / 0.3)
    G["ring"][0].location = (x, LENGTH * FT, 0.03)
    s = 1 + 0.25 * math.sin(t * 6)
    G["ring"][0].scale = (s, s, 1)
    lab("ft40", -0.42, LENGTH * FT, 0.2, 0.03)
    lab("ex9", x + 0.1, LENGTH * FT, 0.42, 0.034, k)
    LN["R"].set(P_R, oil, 0.7 * smooth((t - 0.8) / 1.6))


def line_scene(t, dur, J, b, path, hand, feet, arrow, x, fk, ak, ek, exb, t0, mode):
    """오른손·왼손 라인 공통: 발 자리 → 뒤 높은 라인 → 핀 덱"""
    sg = 1 if hand == "R" else -1
    G["ring"][0].scale = (1, 1, 1)
    oil.update()
    b1, b2 = dur * 0.34, dur * 0.78
    c, tc = cut(t, [b1, b2])
    if c == 0:       # 발 자리 낮은 광각 (뒤 옆에서)
        reset(J, (x, Y0 + 0.6, 0))
        hold_pose(J, b)
        marks(hand, feet, arrow, smooth((tc - 0.3) / 0.3))
        look2((sg * 1.35, -5.7 + 0.5 * smooth(tc / b1), 1.5), (sg * 0.02, -2.4, 0.0), 22, roll=-5 * sg)
        lab(fk, O.bx(feet, hand) + sg * 0.62, -3.4, 0.3, 0.036, smooth((tc - 0.4) / 0.25))
    elif c == 1:     # 뒤 높은 곳: 라인이 그려짐
        monitors(False)
        s = min(1.0, 0.02 + 0.98 * tc / (b2 - b1 - 0.35))
        roll_ball(b, path, min(s, 0.985))
        LN[hand].set(path, oil, min(s, 0.985), thick=1.35)
        marks(hand, feet, arrow)
        u = smooth(tc / (b2 - b1))
        look2((sg * 0.55, -2.2 + 3.2 * u, 2.7 - 0.2 * u), (sg * 0.12, 8.2 + 2.0 * u, 0.0), 30, roll=whip(tc, 14 * sg))
        lab(ak, O.bx(arrow, hand) + sg * 0.3, 15 * FT, 0.4, 0.034, smooth((s - 0.2) / 0.08))
        lab(ek, O.bx(exb, hand) + sg * 0.42, LENGTH * FT, 0.4, 0.03, smooth((s - 0.62) / 0.08))
    else:            # 핀 덱
        s = 0.9 + tc / 1.5
        roll_ball(b, path, s)
        LN[hand].set(path, oil, min(s, 0.985))
        hit(b, path, s, 1.5, mode)
        look2((sg * 0.8, Y1 - 2.7, 0.75), (0.0, Y1 + 0.35, 0.16), 38, roll=4 * sg + whip(tc, -12))


def s_right(t, dur, be, bk):
    line_scene(t, dur, E, be, P_R, "R", 18, 8, 0.05, "feetR", "arrR", "exR", 7, 0, STRIKE)


def s_left(t, dur, be, bk):
    b0 = dur * 0.4
    if t < b0:       # 보드별 총량 막대 비교 (핀 쪽에서 볼러 쪽이 아니라, 볼러 쪽에서 핀 쪽을 봄)
        oil.update(grow=0.0)
        g = SF.smooth((t - 0.1) / 0.8)
        for i, (o, v) in enumerate(G["bars"]):
            h = max(0.004, v / 1200 * 0.62 * g)
            o.location = (-O.LANE_W / 2 + (i + 0.5) * O.BW, 3.0, h / 2)
            o.scale = (O.BW * 0.8, 0.12, h)
        k = smooth((t - 0.9) / 0.3)
        u = smooth(t / b0)
        look2((0.0, 0.2 + 0.5 * u, 0.85), (0.0, 3.0, 0.2), 30, roll=-2 + 2 * u)
        lab("b500", -0.36, 2.9, 0.45, 0.034, k)
        lab("b650", 0.36, 2.9, 0.45, 0.034, k)
        return
    line_scene(t - b0, dur - b0, K, bk, P_L, "L", 18, 8, -0.05, "feetL", "arrL", "exL", 7, 0, STRIKE_L)


def s_rev(t, dur, be, bk):
    oil.update()
    monitors(False)
    G["l40"].location = (0, LENGTH * FT, 0.006)
    s = smooth((t - 0.1) / (dur * 0.6))
    LN["R"].set(P_R, oil, 0.98 * smooth((t - dur * 0.4) / (dur * 0.35)), thick=1.3)
    LN["rev"].set(P_REV, oil, 0.98 * smooth((t - 0.1) / (dur * 0.35)), thick=1.3)
    u = smooth(t / dur)
    look2((0.95 - 0.25 * u, 5.4 + 0.5 * u, 3.1), (0.12, 11.4, 0.45), 34, roll=-7 + 4 * u)
    lab("high", -0.25, 10.4, 0.25, 0.03, smooth((t - 0.6) / 0.3))
    lab("low", 0.62, 11.6, 0.25, 0.03, smooth((t - dur * 0.55) / 0.3))


def passes(t, per, path, b, s0, s1):
    """같은 길로 볼이 잇달아 지나가며 오일을 깎는다. 반환: 지나간 횟수(소수)"""
    n = int(t / per)
    s = s0 + (s1 - s0) * ((t / per) - n)
    roll_ball(b, path, s)
    return n, s


def s_burn(t, dur, be, bk):
    c, tc = cut(t, [dur * 0.52])
    w = 1.0 * smooth(t / (dur * 0.5))
    oil.wear(P_R, 0.95 * w)
    oil.wear(P_L, 0.6 * w)
    oil.update()
    if c == 0:       # 레인 중간 접사: 골이 파임
        passes(tc, 0.62, P_R, be, 0.12, 0.62)
        look2((0.72, 2.4 + 0.5 * tc / dur, 0.95), (0.18, 6.0, 0.0), 26, roll=-7)
    else:            # 볼이 일찍 꺾여 두껍게
        monitors(False)
        T2 = 1.5
        s = 0.28 + tc / T2 * 0.72
        roll_ball(be, P_EARLY, s)
        LN["old"].set(P_R, oil, 0.985)
        LN["early"].set(P_EARLY, oil, min(s, 0.985), thick=1.4)
        hit(be, P_EARLY, s, 1.8, HIGH_HIT)
        look2((-0.35, 6.2, 2.0), (0.02, 15.2, 0.0), 40, roll=3 + whip(tc))


def move_scene(t, dur, J, b, hand, p0, p1, f0, f1, a0, a1, early, lk, ak, x0, x1, wear):
    sg = 1 if hand == "R" else -1
    oil.wear(p0, wear)
    oil.update()
    k = smooth((t - 0.5) / 0.8)
    x = x0 + (x1 - x0) * k
    c, tc = cut(t, [dur * 0.45])
    p = O.mix(p0, p1, k)
    if c == 0:       # 발 자리 옮기기: 뒤에서
        reset(J, (x, Y0 + 0.6, 0))
        J["legL"].rotation_euler.x = R(18) * math.sin(t * 12) * (1 if 0 < k < 1 else 0)
        J["legR"].rotation_euler.x = -J["legL"].rotation_euler.x
        hold_pose(J, b)
        marks(hand, f0 + (f1 - f0) * k, a0 + (a1 - a0) * k)
        look2((-sg * 0.9, -6.0, 2.2), (sg * 0.05, -1.6, -0.3), 26, roll=4 * sg)
        lab(lk, O.bx(f1, hand) - sg * 0.62, -3.4, 0.32, 0.036, smooth((t - 0.6) / 0.25))
    else:            # 새 라인
        monitors(False)
        marks(hand, f1, a1)
        s = min(1.0, 0.03 + tc / max(1.0, dur * 0.42))
        roll_ball(b, p1, min(s, 0.985))
        LN["old"].set(p0, oil, 0.985)
        LN[hand].set(p1, oil, min(s, 0.985), thick=1.35)
        look2((-sg * 0.5, -0.8, 2.9), (sg * 0.1, 8.8, 0.0), 31, roll=whip(tc, -14 * sg))
        if ak:
            lab(ak, O.bx(a1, hand) + sg * 0.42, 15 * FT, 0.42, 0.03, smooth(tc / 0.3))


def s_burnR(t, dur, be, bk):
    move_scene(t, dur, E, be, "R", P_R, P_R2, 18, 20, 8, 9, P_EARLY, "f2", "a1", 0.05, 0.05 - 2 * O.BW, 0.95)


def s_burnL(t, dur, be, bk):
    move_scene(t, dur, K, bk, "L", P_L, P_L2, 18, 19, 8, 8.5, P_EARLY_L, "f1L", None, -0.05, -0.05 + O.BW, 0.7)


def s_carry(t, dur, be, bk):
    c, tc = cut(t, [dur * 0.5])
    if c == 0:       # 볼이 늦게 꺾여 얇게
        monitors(False)
        oil.carry(P_R, 1.0)
        oil.update()
        s = 0.35 + tc / 1.7 * 0.65
        roll_ball(be, P_LATE, s)
        LN["old"].set(P_R, oil, 0.985)
        LN["late"].set(P_LATE, oil, min(s, 0.985), thick=1.4)
        hit(be, P_LATE, s, 1.7, LIGHT_HIT)
        look2((0.62, 7.4, 1.9), (0.1, 15.6, 0.0), 42, roll=-3 + whip(tc))
    else:            # 38피트 뒤 접사: 짧은 띠로 묻어 나감
        oil.carry(P_R, smooth(tc / (dur * 0.35)))
        oil.update()
        G["l40"].location = (0, LENGTH * FT, 0.004)
        passes(tc, 0.9, P_R, be, 0.6, 0.86)
        look2((-0.35, LENGTH * FT - 1.5, 0.62), (0.22, LENGTH * FT + 1.0, 0.0), 30, roll=6 + whip(tc, -12))
        lab("cd", -0.12, LENGTH * FT + 0.75, 0.2, 0.034, smooth((tc - 0.5) / 0.3))


def s_tell(t, dur, be, bk):
    oil.update()
    monitors(False)
    c, tc = cut(t, [dur * 0.52])
    k1, k2 = smooth(t / (dur * 0.3)), smooth((t - dur * 0.45) / (dur * 0.3))
    LN["early"].set(P_EARLY, oil, 0.985 * k1, thick=1.4)
    LN["late"].set(P_LATE, oil, 0.985 * k2, thick=1.4)
    u = smooth(t / dur)
    look2((0.05 - 0.5 * u, 7.0, 3.0), (0.08, 14.6, 0.0), 34, roll=-4 + 8 * u)
    if k1 > 0.02:
        roll_ball(be, P_EARLY, 0.985 * k1)
    if k2 > 0.02:
        roll_ball(bk, P_LATE, 0.985 * k2)
    lab("early", -0.42, 12.0, 0.25, 0.03, smooth((t - dur * 0.15) / 0.3))
    lab("late", 0.75, 14.2, 0.25, 0.03, smooth((t - dur * 0.6) / 0.3))


def s_summary(t, dur, be, bk):
    oil.update()
    reset(E, (0.45, Y0 + 0.4, 0), 0); face(E, "happy"); hold_pose(E, be)
    reset(K, (-0.45, Y0 + 0.4, 0), 0); face(K, "happy"); hold_pose(K, bk)
    u = smooth(t / 3.5)
    look2((0.7 - 0.4 * u, -7.6, 2.8 - 1.2 * u), (0.0, Y0 + 0.4, 0.75), 28)


SHOT = {n[2:]: f for n, f in list(globals().items()) if n.startswith("s_") and callable(f)}


def fix(t, dur):
    show("shop", "fix")
    OW, E2 = FX["O"], FX["E"]
    X = SHX + 0.3
    reset(OW, (X - 1.15, 2.2, 0), R(20)); face(OW, "smile")
    reset(E2, (X + 1.15, 2.1, 0), R(-20)); face(E2, "wow" if t > dur * 0.4 else "smile")
    OW["shL"].rotation_euler = (R(-70), R(-25), 0)
    E2["shL"].rotation_euler = (0, R(-140) * smooth((t - dur * 0.5) / 0.3), 0)
    for k, x in (("shiny", X - 0.42), ("dull", X + 0.42)):
        FX[k].location = (x, 1.5, 1.1)
        FX[k].rotation_euler = (0, 0, t * 1.2)
    c, tc = cut(t, [dur * 0.55])
    if c == 0:
        look2((X - 0.4, -3.0, 1.0), (X, 1.7, 0.95), 25, roll=-5 + whip(tc))
    else:
        u = smooth(tc / (dur * 0.45))
        look2((X + 0.9 - 0.2 * u, -0.6, 1.65), (X + 0.2, 1.5, 1.08), 40, roll=4 + whip(tc, -12))
    FX["l1"].set((X - 0.5, 1.3, 1.52), cam, 0.026, smooth((t - 0.2) / 0.25) if c == 0 else 0)
    FX["l2"].set((X + 0.45, 1.3, 1.52 if c == 0 else 1.42), cam, 0.028, smooth((t - 0.7) / 0.25))


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료: bg.png(3D 오일 레인 위 오른손·왼손 라인) + face.png(놀란 앤볼, 투명)"""
    frame(next(s for s in SHOTS if s[0] == "rule")[1])
    for o in list(LN.values()) + list(LB.values()):
        o.hide()
    G["l40"].location = G["ring"][0].location = HIDE
    monitors(False)
    LN["R"].set(P_R, oil, 0.985, thick=1.6)
    LN["L"].set(P_L, oil, 0.985, thick=1.6)
    look2((0.0, -1.7, 2.15), (0.0, 7.4, -0.55), 26)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    bpy.ops.render.render(write_still=True)
    show("play")
    reset(E, (200.0, 0, 0), R(-15)); face(E, "wow")
    E["shL"].rotation_euler, E["shR"].rotation_euler = (0, R(-150), 0), (0, R(150), 0)
    BG.inputs["Strength"].default_value = 1.0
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
