"""EP.20 브런스윅 정비표 읽기 (2026 PERFECT KOREA-2) 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep20.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb 또는 check)
환경변수: RW, RH (해상도), SPP (샘플 수)

형식(2026-12-18 준서님: 케겔 편 EP.17 처럼): 화면은 항상 정비표로 꽉 찬다(배경 없음).
준서님이 올린 원본 패턴표(assets/oilsheets/brunswick_perfectkorea2.png, PDF 450dpi)를 세워 둔 평면에 원본 색 그대로(Emission)
붙이고 정면 직교(ORTHO) 카메라로 본다. 학사모를 쓴 작은 앤볼이 떠서 칸 사이를 날아다니며 노란 지시봉으로 짚고, 짚는 칸에 주황 테두리.
컷 없이 이어지는 카메라: 비트마다 카메라 중심·확대가 0.7초에 걸쳐 부드럽게 바뀐다. 코드는 anim_ep17.py 를 바탕으로 했다.
비트 목록은 ep20_beats.py (build_ep20.py 효과음과 같이 씀).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402
import sets as S   # noqa: E402
from ep20_beats import BEATS  # noqa: E402

R = math.radians
FPS = 24
tl = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SHOTS = [(s["name"], s["start"], s["end"]) for s in tl["shots"]]
SH = {n: (a, b) for n, a, b in SHOTS}
TOTAL = tl["total"]

bpy.ops.wm.read_factory_settings(use_empty=True)
HIDE = (0, 30, -30)
# 원본 3721x5262 px. 좌표는 가로 930 px 로 줄인 그림 기준으로 적고, 시트는 가로 637 = 6.37 m (1 = 1cm)
K = 637.0 / 930.0
PW, PH = 6.37, 5262 / 3721 * 6.37
PAD_L, PAD_R, PAD_T, PAD_B = 1.0, 1.5, 1.0, 4.0
PWP, PHP = PW + PAD_L + PAD_R, PH + PAD_T + PAD_B
BX0, BX1, BZ0, BZ1 = -PW / 2 - PAD_L, PW / 2 + PAD_R, -PH / 2 - PAD_B, PH / 2 + PAD_T
# 릴스 안전 영역(1080x1920): 오른쪽 버튼(x≈930~), 아래 프로필(y≈1500~), 칩·자막 띠(y 1150~1380), 위 단계 알약(y 250~335) 을 피해
# 앤볼·짚는 칸은 x 50~920, y 350~1110 안에 둔다.
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = 50 / 1080, 920 / 1080, 350 / 1920, 1110 / 1920
ASPECT = 9 / 16

IMG = os.path.join(W.ROOT, "assets/oilsheets/brunswick_perfectkorea2_pad.png")   # 원본 + 흰 여백(PAD_*)


def flat_mat(path, name):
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
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


SHEET = W.plane(((BX0 + BX1) / 2, 0, (BZ0 + BZ1) / 2), (PWP, PHP), flat_mat(IMG, "sheet"), rot=(R(90), 0, 0))


def P(x, y, depth=0.0):
    """930 기준 픽셀 (x, y) → 종이 앞 좌표 (X, depth, Z)"""
    return Vector((-PW / 2 + x * K / 100.0, depth, PH / 2 - y * K / 100.0))


# 짚는 곳: (중심 x, 중심 y, 폭, 높이)  ※ 모두 930 기준 픽셀
F930 = {
    "ptype": (157, 305, 258, 17), "pdiff": (157, 320, 258, 16), "pvol": (157, 337, 258, 17),
    "zend": (435, 485, 762, 28), "z43": (697, 485, 66, 26),
    "map": (462, 1064, 848, 156), "dry": (730, 1064, 232, 156), "m43": (598, 1064, 34, 156),
    "btab": (465, 677, 872, 178), "r1c": (484, 618, 190, 16), "r1l": (112, 618, 88, 16),
    "graph": (470, 858, 862, 176),
    "zratio": (434, 531, 762, 40), "rl1": (183, 523, 60, 16), "rr1": (183, 540, 60, 16),
    "l4": (145, 618, 19, 16), "r4": (826, 618, 19, 16), "usbc": (431, 407, 214, 54),
    "zvolrow": (434, 557, 762, 17), "zv7": (697, 557, 66, 18),
}
F = {k: (x, y, w * K / 100.0, h * K / 100.0) for k, (x, y, w, h) in F930.items()}
# 두 번째 테두리 (같이 짚는 칸)
HDR930 = {}
HDR = {k: (x, y, w * K / 100.0, h * K / 100.0) for k, (x, y, w, h) in HDR930.items()}
# 지시봉 끝이 닿을 곳(930 px). 없으면 칸 아래 가운데.
TIP = {"zend": (215, 499), "map": (598, 1142), "m43": (598, 1142), "btab": (200, 627), "graph": (300, 800),
       "zratio": (183, 549), "zvolrow": (186, 566), "dry": (730, 1100), "usbc": (431, 434)}

# 가로로 긴 칸은 왼쪽 절반만 화면에 담는다 (세로 화면에서 글자가 읽히게): 카메라 영역 (x0, y0, x1, y1), 930 px
CAMBOX = {"zend": (40, 455, 390, 505), "btab": (30, 586, 330, 770), "graph": (35, 770, 470, 948),
          "zratio": (40, 503, 330, 568), "zvolrow": (40, 503, 330, 568)}

# ---------------- 주황 테두리 ----------------
M_HL = W.mat((255, 100, 0), 0.3, emit=2.5)


class Frame:
    def __init__(self):
        self.e = [W.box(HIDE, (1.0, 1.0, 1.0), None, 0.0, m=M_HL) for _ in range(4)]

    def set(self, cx, cz, w, h, th=0.022):
        if w <= 0.002 or h <= 0.002:
            return self.hide()
        y = -0.03
        for i, o in enumerate(self.e):
            if i < 2:
                o.location = (cx, y, cz + (h / 2 if i == 0 else -h / 2))
                o.scale = (w + th, 0.01, th)
            else:
                o.location = (cx + (w / 2 if i == 2 else -w / 2), y, cz)
                o.scale = (th, 0.01, h + th)

    def hide(self):
        for o in self.e:
            o.location = HIDE


HL = [Frame(), Frame()]

# ---------------- 앤볼 (작게, 학사모 + 노란 손가락 지시봉) ----------------
SC = 0.36
E = S.person("enbowl", HIDE, 0, "smile", scale=SC)
hz = E["hz"]
CAP = W.empty("cap", (0, 0.0, hz + 0.33), E["head"])
W.box((0, 0, 0.0), (0.5, 0.5, 0.14), (24, 24, 28), 0.01, P=CAP)
W.box((0, 0, 0.09), (0.7, 0.7, 0.035), (24, 24, 28), 0.006, P=CAP, rot=(0, 0, R(8)))
W.box((0, 0, 0.115), (0.07, 0.07, 0.03), W.ORANGE, 0.005, P=CAP)
W.box((0.16, -0.16, 0.105), (0.34, 0.025, 0.012), W.ORANGE, 0.0, P=CAP, rot=(0, 0, R(-37)))
TASSEL = W.empty("tassel", (0.29, -0.29, 0.1), CAP)
W.box((0, 0, -0.12), (0.05, 0.05, 0.24), W.ORANGE, 0.01, P=TASSEL)
YEL = (255, 214, 40)


def make_ptr(hand):
    e = W.empty("ptr" + hand, (0, 0, 0), E["hand" + hand])
    W.box((0, 0, -0.55), (0.06, 0.06, 1.0), YEL, 0.01, P=e)
    W.box((0, 0, -1.12), (0.2, 0.14, 0.2), YEL, 0.03, P=e)
    W.box((0, 0, -1.3), (0.06, 0.06, 0.2), YEL, 0.02, P=e)
    W.box((0.08 if hand == "R" else -0.08, 0, -1.08), (0.05, 0.06, 0.1), YEL, 0.015, P=e)
    return e


PTR = {"R": make_ptr("R"), "L": make_ptr("L")}
FACE = {"E": "smile"}


def add_outline(root, px=5.0):
    """Freestyle 선으로 앤볼(지시봉·학사모 포함) 윤곽에 진한 남색 외곽선."""
    col = bpy.data.collections.new("enbowl_line")
    bpy.context.scene.collection.children.link(col)
    for o in [root] + list(root.children_recursive):
        if o.type == "MESH":
            col.objects.link(o)
    scn = bpy.context.scene
    scn.render.use_freestyle = True
    scn.render.line_thickness_mode = "ABSOLUTE"
    scn.render.line_thickness = 1.0
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = R(150)
    for ls in list(fs.linesets):
        fs.linesets.remove(ls)
    ls = fs.linesets.new("enbowl")
    ls.select_by_collection = True
    ls.collection = col
    ls.select_by_visibility = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = False
    ls.select_external_contour = True
    st = ls.linestyle
    st.color = (0.03, 0.035, 0.12)
    st.thickness = px * int(os.environ.get("RW", 1080)) / 1080
    st.thickness_position = "OUTSIDE"


add_outline(E["root"])


def shadow_tex():
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("L", (256, 360), 0)
    ImageDraw.Draw(im).rounded_rectangle((48, 40, 208, 320), radius=60, fill=255)
    im = im.filter(ImageFilter.GaussianBlur(26))
    rgba = Image.new("RGBA", im.size, (20, 24, 60, 0))
    rgba.putalpha(im.point(lambda v: int(v * 0.38)))
    os.makedirs(W.TEX, exist_ok=True)
    path = os.path.join(W.TEX, "ep20_shadow.png")
    rgba.save(path)
    return path


sm = bpy.data.materials.new("shadow")
sm.use_nodes = True
nt = sm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
o_ = nt.nodes.new("ShaderNodeOutputMaterial")
mx = nt.nodes.new("ShaderNodeMixShader")
tx = nt.nodes.new("ShaderNodeTexImage")
tx.image = bpy.data.images.load(shadow_tex())
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.02, 0.025, 0.08, 1)
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
nt.links.new(tx.outputs["Alpha"], mx.inputs["Fac"])
nt.links.new(tr.outputs[0], mx.inputs[1])
nt.links.new(em.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], o_.inputs["Surface"])
SHADOW = W.plane(HIDE, (0.62, 0.9), sm, rot=(R(90), 0, 0))
DEPTH_E = -0.6

# ---------------- 조명·카메라 ----------------
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.2; sun.angle = R(20)
so = bpy.data.objects.new("sun", sun); so.rotation_euler = (R(70), R(-20), R(-15)); W.coll().objects.link(so)
for x in (-2.0, 2.0):
    ld = bpy.data.lights.new("fl", "AREA"); ld.size = 3; ld.energy = 120
    o = bpy.data.objects.new("fl", ld); o.location = (x, -4.0, 2.0); o.rotation_euler = (R(90), 0, 0)
    W.coll().objects.link(o)
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.82, 0.88, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
cam = W.camera()
cam.data.type = "ORTHO"
cam.rotation_mode = "XYZ"
cam.rotation_euler = (R(90), 0, 0)
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 24)))


# ---------------- 도구 ----------------
def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def face(kind):
    if FACE["E"] != kind:
        W.set_face(E, kind)
        FACE["E"] = kind


def set_cam(cx, cz, h):
    h = max(1.0, min(PHP, h))
    wv = h * ASPECT
    cx = max(BX0 + wv / 2, min(BX1 - wv / 2, cx))
    cz = max(BZ0 + h / 2, min(BZ1 - h / 2, cz))
    cam.location = (cx, -10.0, cz)
    cam.data.ortho_scale = h


def fit_safe(x0, x1, z0, z1, hmin):
    sw, sh = SAFE_X1 - SAFE_X0, SAFE_Y1 - SAFE_Y0
    h = max(hmin, (x1 - x0) / (sw * ASPECT), (z1 - z0) / sh)
    w_ = h * ASPECT
    fx = (SAFE_X0 + SAFE_X1) / 2
    fy = (SAFE_Y0 + SAFE_Y1) / 2
    cx = (x0 + x1) / 2 + (0.5 - fx) * w_
    cz = (z0 + z1) / 2 - (0.5 - fy) * h
    return cx, cz, h


def fpos(key):
    x, y, w_, h_ = F[key]
    p = P(x, y)
    return p.x, p.z, w_, h_


def beat_time(b):
    a, e_ = SH[b[0]]
    return a + (e_ - a) * b[1]


BT = [(beat_time(b),) + tuple(b) for b in BEATS]
UP_DX, UP_DZ = 0.507, 0.709    # 팔을 위로 든 자세(140도)에서 몸 기준점 → 지시봉 끝


def char_target(b):
    """비트에서 앤볼이 떠 있을 자리 (x, z), 지시봉 쪽"""
    key = b[3]
    if key is None:
        q = P(700, 150) if b[1] == "hook" else P(800, 1240)
        return Vector((q.x, 0, q.z)), "R", "side"
    x, y, w_, h_ = F930[key]
    tx, ty = TIP.get(key, (x, y + h_ / 2 + 4))
    tp = P(tx, ty)
    side = "L" if tx > 700 else "R"        # 오른쪽 끝 칸은 왼쪽에서 짚는다(오른쪽 버튼 영역 피하기)
    xx = tp.x + UP_DX if side == "R" else tp.x - UP_DX
    return Vector((xx, 0, tp.z - UP_DZ)), side, "up"


def char_bbox(p, side):
    tip = p.x - UP_DX if side == "R" else p.x + UP_DX
    return min(p.x - 0.3, tip - 0.05), max(p.x + 0.3, tip + 0.05), p.z - 0.1, p.z + 0.85


def cam_target(b):
    key, h = b[3], b[4]
    if key is None:
        return (0.0, -0.3, PH + 0.6)
    p, s_, _ = char_target(b)
    cx0, cx1, cz0, cz1 = char_bbox(p, s_)
    bx_, bz, w_, h_ = fpos(key)
    x0, x1, z0, z1 = bx_ - w_ / 2, bx_ + w_ / 2, bz - h_ / 2, bz + h_ / 2
    if key in CAMBOX:
        a, c = P(*CAMBOX[key][:2]), P(*CAMBOX[key][2:])
        x0, x1, z0, z1 = a.x, c.x, c.z, a.z
    if key in HDR:
        hx, hy, hw, hh_ = HDR[key]
        q = P(hx, hy)
        x0, x1, z0, z1 = min(x0, q.x - hw / 2), max(x1, q.x + hw / 2), min(z0, q.z - hh_ / 2), max(z1, q.z + hh_ / 2)
    return fit_safe(min(x0, cx0) - 0.05, max(x1, cx1) + 0.05, min(z0, cz0) - 0.05, max(z1, cz1) + 0.05, h)


def state(t):
    i = max([k for k, b in enumerate(BT) if b[0] <= t + 1e-6] or [0])
    cur = BT[i]
    prv = BT[i - 1] if i > 0 else cur
    dt = t - cur[0]
    k_e = smooth(dt / 0.7)
    k_c = smooth(dt / 0.7)
    p0, s0, m0 = char_target(prv)
    p1, s1, m1 = char_target(cur)
    if cur[1] == "hook" and cur[2] == 0.0:      # 첫 등장: 왼쪽 밖에서 날아 들어옴
        p0 = Vector((-PW / 2 - 1.5, 0, p1.z + 1.5))
        k_e = smooth((dt - 0.3) / 1.2)
    pos = p0.lerp(p1, k_e)
    c0, c1 = cam_target(prv), cam_target(cur)
    cc = tuple(a + (b_ - a) * k_c for a, b_ in zip(c0, c1))
    moving = 0.0 < k_e < 1.0
    vel = (p1 - p0).x if moving else 0.0
    side = s1 if k_e > 0.5 else s0
    mode = m1 if k_e > 0.5 else m0
    return cur, dt, pos, cc, moving, vel, side, k_e, mode


def pose(pos, t, moving, vel, side, aim, mode="side"):
    J = E
    bob = 0.04 * math.sin(t * 3.2)
    J["root"].location = (pos.x, DEPTH_E, pos.z + bob)
    SHADOW.location = (pos.x + 0.07, -0.02, pos.z + bob + 0.3)
    roll = max(-18, min(18, -vel * 9)) if moving else 0.0
    J["root"].rotation_euler = (0, R(roll), 0)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)
    J["legL"].rotation_euler.x = R(14) + R(6) * math.sin(t * 4)
    J["legR"].rotation_euler.x = R(8) - R(6) * math.sin(t * 4)
    TASSEL.rotation_euler = (R(18) * math.sin(t * 5), 0, 0)
    tap = 0.07 * math.sin(t * 10) * aim
    ang = 140 if mode == "up" else 100
    ang = 165 + (ang - 165) * aim
    if side == "R":
        J["shR"].rotation_euler = (R(-8) * aim, R(ang) + tap, 0)
        J["shL"].rotation_euler = (R(-15), 0, 0)
        J["head"].rotation_euler.z = R(-22) * aim
    else:
        J["shL"].rotation_euler = (R(-8) * aim, R(-ang) - tap, 0)
        J["shR"].rotation_euler = (R(-15), 0, 0)
        J["head"].rotation_euler.z = R(22) * aim
    for s, e_ in PTR.items():
        e_.scale = (1, 1, 1) if s == side else (0, 0, 0)


# ---------------- 프레임 ----------------
FACES = {"hook": "happy", "summary": "happy", "length": "wow", "calc": "wow", "lr": "wow", "zvol": "wow"}


def frame(f):
    t = f / FPS
    name = next((n for n, a, b in SHOTS if a <= t < b), SHOTS[-1][0])
    for h in HL:
        h.hide()
    cur, dt, pos, cc, moving, vel, side, k_e, mode = state(t)
    key = cur[3]
    aim = 0.0 if (moving or not key) else smooth((dt - 0.6) / 0.25)
    face(FACES.get(name, "smile"))
    pose(pos, t, moving, vel, side, aim, mode)
    if not key and not moving and dt > 0.2:
        E["shL"].rotation_euler = (0, R(-150) + R(20) * math.sin(t * 9), 0)   # 손 흔들기
    if key and not moving and dt > 0.55:
        cx, cz, w_, h_ = fpos(key)
        kk = ease_out((dt - 0.55) / 0.25)
        HL[0].set(cx, cz, w_ * kk, h_ * kk)
        if key in HDR:
            hx, hy, hw, hh_ = HDR[key]
            q = P(hx, hy)
            HL[1].set(q.x, q.z, hw * kk, hh_ * kk)
    set_cam(*cc)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료 bg.png: 구역 표의 '43' 을 짚는 놀란 학사모 앤볼"""
    b = next(x for x in BT if x[3] == "z43")
    p, s_, m_ = char_target(b)
    pose(p, 0.0, False, 0.0, s_, 1.0, m_)
    face("wow")
    cx, cz, w_, h_ = fpos("z43")
    HL[0].set(cx, cz, w_, h_)
    set_cam(cx - 0.3, cz + 0.25, 5.0)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    bpy.ops.render.render(write_still=True)


def check():
    """모든 프레임에서 앤볼(지시봉 포함)·주황 테두리가 화면 안·안전 영역 안에 있는지 확인 (렌더 없음)"""
    from bpy_extras.object_utils import world_to_camera_view
    scn = bpy.context.scene
    bad = []
    n = int(round(TOTAL * FPS))
    s0 = int(SH["summary"][0] * FPS)
    for f in range(0, n, 2):
        if f >= s0:
            break
        frame(f)
        bpy.context.view_layer.update()
        xs, ys = [], []
        for o in [o_ for o_ in E["root"].children_recursive if o_.type == "MESH"]:
            if any(abs(v) < 1e-6 for v in o.matrix_world.to_scale()):
                continue
            for c in o.bound_box:
                co = world_to_camera_view(scn, cam, o.matrix_world @ Vector(c))
                xs.append(co.x); ys.append(1 - co.y)
        for h in HL:
            for o in h.e:
                if o.location.z < -20:
                    continue
                for c in o.bound_box:
                    co = world_to_camera_view(scn, cam, o.matrix_world @ Vector(c))
                    xs.append(co.x); ys.append(1 - co.y)
        if not xs:
            continue
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        name = next((n_ for n_, a_, b_ in SHOTS if a_ <= f / FPS < b_), "")
        if x0 < 0 or x1 > 1 or y0 < 0 or y1 > 1:
            bad.append((f, name, "화면 밖", round(x0 * 1080), round(x1 * 1080), round(y0 * 1920), round(y1 * 1920)))
        elif x1 > SAFE_X1 + 0.02 or y1 > SAFE_Y1 + 0.03:
            bad.append((f, name, "안전영역", round(x0 * 1080), round(x1 * 1080), round(y0 * 1920), round(y1 * 1920)))
    for b_ in bad:
        print("BAD", *b_)
    print("checked", n, "bad", len(bad))


if __name__ == "__main__" and sys.argv[3] == "check":
    check()
elif __name__ == "__main__" and sys.argv[3] == "thumb":
    thumb()
elif __name__ == "__main__":
    for f in parse(sys.argv[3]):
        frame(f)
        sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", f, flush=True)
