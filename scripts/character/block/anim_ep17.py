"""EP.17 케겔 정비표 분석하기 (2026 JINSEUNG A TYPE, 2026-12-13 준서님이 KBA 40 대신 이 패턴으로 바꿈) 릴스 애니메이션. 샷 타이밍은 timeline.json(초 단위)을 따른다.
사용법: python anim_ep17.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)

형식(2026-12-13 준서님 결정):
- 화면은 항상 정비표로 꽉 찬다(배경 없음). 원본 정비표(assets/oilsheets/jinseung_a_type.png, Kegel FLEX 시트, 450dpi)를
  세워 둔 평면에 그림자·조명 없이 원본 색 그대로(Emission) 붙이고, 정면 직교(ORTHO) 카메라로 본다.
  카메라 틀은 종이 밖으로 나가지 않게 막는다.
- 학사모를 쓴 작은 앤볼이 중력 없이 떠서 숫자 사이를 날아다니며 노란 손가락 지시봉으로 짚는다. 짚는 칸에 주황 테두리.
- 컷 없이 한 번에 이어지는 카메라: 비트(짚는 곳)마다 카메라 중심·확대가 0.9초에 걸쳐 부드럽게 바뀐다.
- 오른쪽 레인 그림 위로 작은 정비기가 오르내리며 '갈 때 한 번, 올 때 한 번'을 보여 준다(흐린 막이 걷히며 오일 색이 드러남).
- 레인 컷 없음.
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
PW, PH = 6.37, 8.25            # 시트 크기(m). 축소 이미지 637x825 px 기준 1px = 1cm
# 정비표 둘레 흰 여백(m): 오른쪽·아래 숫자도 릴스 안전 영역 안으로 옮길 수 있게 (왼쪽, 오른쪽, 위, 아래)
PAD_L, PAD_R, PAD_T, PAD_B = 1.0, 1.5, 1.0, 4.0
PWP, PHP = PW + PAD_L + PAD_R, PH + PAD_T + PAD_B
BX0, BX1, BZ0, BZ1 = -PW / 2 - PAD_L, PW / 2 + PAD_R, -PH / 2 - PAD_B, PH / 2 + PAD_T
# 릴스 안전 영역(화면 비율, 1080x1920 기준): 오른쪽 좋아요·댓글 버튼(x≈930~), 아래 프로필·문구(y≈1500~),
# 그리고 자막 위 칩·나레이션 자막 띠(y 1150~1380)를 피해, 앤볼·짚는 칸은 x 50~920, y 230~1110 안에 둔다.
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = 50 / 1080, 920 / 1080, 230 / 1920, 1110 / 1920
ASPECT = 9 / 16

# ---------------- 정비표 (원본 색 그대로) ----------------
IMG = os.path.join(W.ROOT, "assets/oilsheets/jinseung_a_type_pad.png")   # 원본 + 흰 여백(PAD_*)
DIST, STOP, RDROP, RLO = 45.0, 42.5, 38.0, 5.0    # 패턴 길이, 앞으로 오일 멈춤, 리버스 브러시 드롭(=돌아오며 오일 시작), 돌아오며 오일 끝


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


SHEET = W.plane(((BX0 + BX1) / 2, 0, (BZ0 + BZ1) / 2), (PWP, PHP), flat_mat(IMG, "sheet"), rot=(R(90), 0, 0))   # XZ 평면, 앞면 -y


def P(x, y, depth=0.0):
    """축소 이미지 픽셀 (x, y) → 종이 앞 좌표 (X, depth, Z)"""
    return Vector((-PW / 2 + x / 100.0, depth, PH / 2 - y / 100.0))


# 짚는 곳: (중심 x, 중심 y, 테두리 폭 m, 높이 m)  ※ 축소 이미지 637x825 기준 좌표
F = {   # 짚는 묶음 = 영어 이름 + 숫자 (2026-12-13 준서님: 숫자 옆 영어까지 카메라에 담기)
    "dist": (130, 71, 1.88, 0.18), "brushd": (316, 71, 1.66, 0.18), "opb": (522, 71, 1.99, 0.18),
    "fwd": (128, 86, 1.84, 0.18), "rev": (316, 86, 1.66, 0.18), "vol": (522, 86, 1.99, 0.18),
    "dry": (505, 215, 1.62, 1.35), "boards": (505, 140, 1.62, 0.22), "map": (505, 413, 1.62, 5.4),
    "ftab": (204, 172, 3.3, 0.98), "rtab": (204, 346, 3.3, 0.7),
    "r1lr": (89, 133, 1.05, 0.27), "r1ld": (125, 133, 0.34, 0.27),
    "r1cr": (205, 133, 0.42, 0.27), "r1to": (307, 133, 0.4, 0.27),
    "r2_8": (204, 175, 3.1, 0.65), "r6end": (260, 191, 0.34, 0.12),
    "ratioR": (393, 650, 0.52, 0.5), "ratioL": (124, 650, 0.58, 0.5), "ratiorow": (282, 650, 2.75, 0.5),
    "legend": (373, 510, 0.5, 0.5), "bars": (212, 745, 2.85, 1.15), "barsC": (330, 718, 2.7, 0.5),
    "barsO": (112, 785, 0.62, 0.22),
}
# 지시봉 끝이 닿을 곳(숫자 아래쪽, 축소 이미지 px). 없으면 묶음 아래 가운데.
TIP = {"dist": (214, 79), "brushd": (389, 79), "opb": (605, 79), "fwd": (198, 94), "rev": (378, 94), "vol": (602, 94),
       "r1lr": (80, 144), "r1ld": (125, 144), "r1cr": (215, 144), "r1to": (307, 144), "r2_8": (330, 206),
       "r6end": (260, 197), "ratioR": (393, 673), "ratioL": (124, 673), "ratiorow": (420, 673),
       "ftab": (330, 214), "rtab": (330, 376), "bars": (300, 798), "barsC": (330, 798), "barsO": (112, 798)}
# 두 번째 테두리(표 머리줄 등)
HDR = {"r6end": (260, 128, 0.34, 0.12)}
# 옆에서 짚는 곳(레인 그림·막대그래프·범례). 나머지는 묶음 아래에 떠서 지시봉을 위로 든다.
SIDE_KEYS = ("dry", "map", "boards", "legend")
MAPX0, MAPX1 = 427, 582


def map_y(ft):
    return 682.0 - 8.9 * ft


# ---------------- 주황 테두리 ----------------
M_HL = W.mat((255, 100, 0), 0.3, emit=2.5)


class Frame:
    def __init__(self):
        self.e = [W.box(HIDE, (1.0, 1.0, 1.0), None, 0.0, m=M_HL) for _ in range(4)]

    def set(self, cx, cz, w, h, th=0.028):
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

# ---- 하얀 정비표 위에서 잘 보이게: 진한 남색 외곽선(뒤집은 껍질) + 뒤쪽 옅은 그림자 (2026-12-13 준서님) ----
def add_outline(root, px=5.0):
    """Freestyle 선으로 앤볼(지시봉·학사모 포함) 윤곽에 진한 남색 외곽선. 앤볼만 담은 컬렉션으로 선 대상을 제한."""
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
    path = os.path.join(W.TEX, "ep17_shadow.png")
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
REACH = 0.69          # 몸 중심에서 지시봉 끝까지(가로). 팔을 살짝 위로 들어 짚는다
LIFT = 0.34           # 몸 기준점(발)에서 지시봉 끝까지(세로)
# 넓은 칸은 테두리 밖 대신 이 자리(축소 이미지 px)에 떠서 짚는다
CHAR_AT = {"ftab": (395, 160), "rtab": (395, 336), "r2_8": (395, 180), "ratiorow": (470, 640),
           "r1": (395, 138.5)}
DEPTH_E = -0.6

# ---------------- 정비기 (레인 그림 위, 위에서 본 모양) ----------------
MW = (MAPX1 - MAPX0) / 100.0
MACH = W.empty("mach", HIDE)
W.box((0, 0, 0), (MW + 0.08, 0.06, 0.3), (210, 214, 224), 0.02, P=MACH)
W.box((0, -0.035, 0.11), (MW + 0.09, 0.02, 0.05), (255, 114, 0), 0.0, emit=1.2, P=MACH)
W.box((0, -0.035, -0.04), (0.45, 0.02, 0.12), (60, 64, 80), 0.01, P=MACH)
for k in (-1, 1):
    W.box((0.62 * k, -0.04, -0.06), (0.08, 0.02, 0.06), (60, 230, 120), 0.0, emit=3.0, P=MACH)
BRUSH = W.box(HIDE, (MW, 0.02, 0.05), (60, 230, 120), 0.0, emit=2.5)

# 흐린 막 (0~DIST ft 를 덮었다가 정비기가 지나가면 걷힌다)
mm = bpy.data.materials.new("mask")
mm.use_nodes = True
nt = mm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
o_ = nt.nodes.new("ShaderNodeOutputMaterial")
mx = nt.nodes.new("ShaderNodeMixShader")
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.93, 0.94, 0.97, 1)
mx.inputs["Fac"].default_value = 0.82
nt.links.new(tr.outputs[0], mx.inputs[1])
nt.links.new(em.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], o_.inputs["Surface"])
MASK = W.plane(HIDE, (1.0, 1.0), mm, rot=(R(90), 0, 0))
LINE335 = W.box(HIDE, (MW + 0.2, 0.01, 0.03), (255, 100, 0), 0.0, emit=2.5)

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
cam.rotation_euler = (R(90), 0, 0)      # +y 를 본다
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
    h = max(1.4, min(PHP, h))
    wv = h * ASPECT
    cx = max(BX0 + wv / 2, min(BX1 - wv / 2, cx))
    cz = max(BZ0 + h / 2, min(BZ1 - h / 2, cz))
    cam.location = (cx, -10.0, cz)
    cam.data.ortho_scale = h


def fit_safe(x0, x1, z0, z1, hmin):
    """(x0..x1, z0..z1) 영역이 화면 안전 영역 안에 들어오게 하는 카메라 (중심 x, 중심 z, 높이)"""
    sw, sh = SAFE_X1 - SAFE_X0, SAFE_Y1 - SAFE_Y0
    h = max(hmin, (x1 - x0) / (sw * ASPECT), (z1 - z0) / sh)
    w = h * ASPECT
    fx = (SAFE_X0 + SAFE_X1) / 2          # 안전 영역 가운데(화면 왼쪽부터 비율)
    fy = (SAFE_Y0 + SAFE_Y1) / 2          # (화면 위부터 비율)
    cx = (x0 + x1) / 2 + (0.5 - fx) * w
    cz = (z0 + z1) / 2 - (0.5 - fy) * h
    return cx, cz, h


def fpos(key):
    x, y, w_, h_ = F[key]
    p = P(x, y)
    return p.x, p.z, w_, h_


# ---- 비트: (장면, 시작(장면 안 비율), 짚을 곳, 지시봉 쪽 'R'=앤볼이 오른쪽에서 왼쪽을 짚음 / 'L', 카메라 높이, 카메라 중심 키(없으면 짚을 곳)) ----
BEATS = [
    ("hook", 0.0, None, "R", PH, "full"),
    ("hook", 0.55, "dist", "R", 3.4, None),
    ("distance", 0.0, "dist", "R", 2.6, None),
    ("dry", 0.0, "dry", "L", 3.6, None),
    ("machine", 0.0, "map", "L", 5.4, "mapwork"),
    ("volume", 0.0, "fwd", "R", 2.6, None),
    ("volume", 0.36, "rev", "R", 2.6, None),
    ("volume", 0.66, "vol", "L", 2.6, None),
    ("board", 0.0, "boards", "L", 3.0, None),
    ("board", 0.45, "opb", "L", 2.6, None),
    ("brush", 0.0, "brushd", "R", 2.6, None),
    ("tables", 0.0, "ftab", "R", 4.6, "tables"),
    ("tables", 0.55, "rtab", "R", 4.6, "tables"),
    ("row1", 0.0, "r1lr", "R", 2.6, None),
    ("row1", 0.55, "r1ld", "R", 2.6, None),
    ("calc", 0.0, "r1cr", "R", 2.4, None),
    ("calc", 0.5, "r1to", "R", 2.4, None),
    ("narrow", 0.0, "r2_8", "R", 3.0, None),
    ("narrow", 0.3, "r6end", "R", 2.6, None),
    ("narrow", 0.55, "map", "L", 5.4, "mapwork"),
    ("reverse", 0.0, "map", "L", 5.4, "mapwork"),
    ("map", 0.0, "map", "L", 6.8, "mapwide"),
    ("map", 0.62, "legend", "R", 6.8, "mapwide"),
    ("ratio", 0.0, "ratioR", "R", 2.6, None),
    ("ratio", 0.55, "ratioL", "R", 2.6, None),
    ("hard", 0.0, "ratiorow", "R", 3.4, None),
    ("bars", 0.0, "bars", "R", 4.2, "bars"),
    ("bars", 0.45, "barsC", "R", 4.2, None),
    ("bars", 0.75, "barsO", "R", 4.2, None),
    ("summary", 0.0, None, "R", PH, "full"),
]
CAMC = {"full": (0.0, 0.0), "tables": (P(260, 250).x, P(260, 250).z), "r1left": (P(150, 150).x, P(150, 150).z),
        "r1right": (P(270, 150).x, P(270, 150).z), "r2_8": (P(204, 182).x, P(204, 182).z),
        "mapwork": (P(470, 500).x, P(470, 500).z), "mapwide": (P(470, 450).x, P(470, 450).z),
        "bars": (P(345, 742).x, P(345, 742).z)}


def beat_time(b):
    a, e_ = SH[b[0]]
    return a + (e_ - a) * b[1]


BT = [(beat_time(b),) + b for b in BEATS]


UP_DX, UP_DZ = 0.507, 0.709    # 팔을 위로 든 자세(140도)에서 몸 기준점 → 지시봉 끝


def char_target(b):
    """비트에서 앤볼이 떠 있을 자리 (x, z), 지시봉 쪽, 자세('up' 위로 / 'side' 옆으로)"""
    _, _, _, key, side, _, _ = b
    if key is None:
        q = P(400, 300) if b[1] == "hook" else P(560, 760)
        return Vector((q.x, 0, q.z)), side, "side"
    cx, cz, w_, h_ = fpos(key)
    if key in ("dry", "map", "boards"):        # 레인 그림은 왼쪽에서 오른쪽으로 짚는다
        tz = cz + (h_ * 0.25 if key == "map" else 0.0)
        return Vector((P(MAPX0, 0).x - REACH + 0.02, 0, tz - LIFT)), "L", "side"
    if key in SIDE_KEYS:
        if key in CHAR_AT:
            q = P(*CHAR_AT[key])
            return Vector((q.x, 0, q.z - LIFT)), side, "side"
        edge = cx + w_ / 2 if side == "R" else cx - w_ / 2
        x = edge + REACH - 0.02 if side == "R" else edge - REACH + 0.02
        return Vector((x, 0, cz - LIFT)), side, "side"
    tx, ty = TIP.get(key, (F[key][0], F[key][1] + F[key][3] * 50))
    tp = P(tx, ty)
    if w_ > 0.9 and key not in ("r2_8", "ftab", "rtab", "ratiorow"):
        # 숫자가 묶음 오른쪽 끝에 있으면 앤볼은 숫자 왼쪽 아래에서 오른손 반대(왼손)로 짚어 묶음 폭 안에 머문다
        side = "L" if tx > F[key][0] else "R"
    x = tp.x + UP_DX if side == "R" else tp.x - UP_DX
    return Vector((x, 0, tp.z - UP_DZ)), side, "up"


def px_box(x0, y0, x1, y1):
    a, c = P(x0, y0), P(x1, y1)
    return min(a.x, c.x), max(a.x, c.x), min(a.z, c.z), max(a.z, c.z)


# 고정 카메라 영역(축소 이미지 px: x0, y0, x1, y1)
CAMBOX = {"tables": (40, 122, 368, 382), "mapwork": (427, 270, 582, 684), "mapwide": (345, 140, 582, 684),
          "bars": (72, 688, 352, 802)}


def char_bbox(p, side, mode):
    dx, dz = (UP_DX, UP_DZ) if mode == "up" else (0.718, 0.345)
    tip = p.x - dx if side == "R" else p.x + dx
    return min(p.x - 0.3, tip - 0.05), max(p.x + 0.3, tip + 0.05), p.z - 0.1, p.z + 0.85


def cam_target(b):
    _, _, _, key, side, h, ck = b
    if ck == "full":
        return 0.0, 0.0, PH
    p, s_, m_ = char_target(b)
    cx0, cx1, cz0, cz1 = char_bbox(p, s_, m_)
    if ck:
        x0, x1, z0, z1 = px_box(*CAMBOX[ck])
    else:
        bx_, bz, w_, h_ = fpos(key)
        x0, x1, z0, z1 = bx_ - w_ / 2, bx_ + w_ / 2, bz - h_ / 2, bz + h_ / 2
        if key in HDR:     # 머리줄 테두리도 화면에
            hx, hy, hw, hh_ = HDR[key]
            q = P(hx, hy)
            x0, x1, z0, z1 = min(x0, q.x - hw / 2), max(x1, q.x + hw / 2), min(z0, q.z - hh_ / 2), max(z1, q.z + hh_ / 2)
    # 짚는 칸과 앤볼(지시봉 끝까지)이 모두 안전 영역 안에 들어오게
    return fit_safe(min(x0, cx0) - 0.05, max(x1, cx1) + 0.05, min(z0, cz0) - 0.05, max(z1, cz1) + 0.05, min(h, 2.6))


def state(t):
    """t 초의 앤볼 위치·카메라 (이전 비트 → 현재 비트로 0.7·0.9초 보간)"""
    i = max([k for k, b in enumerate(BT) if b[0] <= t + 1e-6] or [0])
    cur = BT[i]
    prv = BT[i - 1] if i > 0 else cur
    dt = t - cur[0]
    k_e = smooth(dt / 0.7)
    k_c = smooth(dt / 0.7)
    p0, s0, m0 = char_target(prv)
    p1, s1, m1 = char_target(cur)
    if cur[1] == "hook" and cur[2] == 0.0:      # 첫 등장: 화면 오른쪽 밖에서 날아 들어옴
        p0 = Vector((-PW / 2 - 1.5, 0, p1.z + 1.5))      # 왼쪽 밖에서 날아 들어옴(오른쪽 버튼 영역을 피해)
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
    SHADOW.location = (pos.x + 0.07, -0.02, pos.z + bob + 0.3)     # 종이 위, 몸 뒤에서 오른쪽 아래로 살짝
    roll = max(-18, min(18, -vel * 9)) if moving else 0.0
    J["root"].rotation_euler = (0, R(roll), 0)
    for k in ("hips", "head", "legL", "legR", "shL", "shR"):
        J[k].rotation_euler = (0, 0, 0)
    J["legL"].rotation_euler.x = R(14) + R(6) * math.sin(t * 4)       # 떠 있는 다리
    J["legR"].rotation_euler.x = R(8) - R(6) * math.sin(t * 4)
    TASSEL.rotation_euler = (R(18) * math.sin(t * 5), 0, 0)
    tap = 0.07 * math.sin(t * 10) * aim
    ang = 140 if mode == "up" else 100
    ang = 165 + (ang - 165) * aim          # 짚지 않을 때는 지시봉을 위로 들고 있다(아래로 늘어지지 않게)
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


def mach_at(ft, back=False, brush=False):
    MACH.location = (P((MAPX0 + MAPX1) / 2, 0).x, -0.12, P(0, map_y(ft)).z + (0.16 if not back else -0.16))
    MACH.rotation_euler = (0, R(180) if back else 0, 0)
    if brush:
        BRUSH.location = (MACH.location.x, -0.1, P(0, map_y(ft)).z)


def mask(lo_ft, hi_ft, k=1.0):
    if hi_ft - lo_ft < 0.05 or k <= 0:
        MASK.location = HIDE
        return
    z0, z1 = P(0, map_y(lo_ft)).z, P(0, map_y(hi_ft)).z
    MASK.location = (P((MAPX0 + MAPX1) / 2, 0).x, -0.05, (z0 + z1) / 2)
    MASK.scale = (MW / 2, (z1 - z0) / 2, 1)


# ---------------- 프레임 ----------------
def frame(f):
    t = f / FPS
    name = next((n for n, a, b in SHOTS if a <= t < b), SHOTS[-1][0])
    a, e_ = SH[name]
    tt, dur = t - a, e_ - a
    for h in HL:
        h.hide()
    MACH.location = HIDE
    BRUSH.location = HIDE
    MASK.location = HIDE
    LINE335.location = HIDE
    cur, dt, pos, cc, moving, vel, side, k_e, mode = state(t)
    key = cur[3]
    aim = smooth((dt - 0.6) / 0.25) if key and key not in ("map",) else (0.6 if key == "map" else 0.0)
    if moving:
        aim = 0.0
    face("happy" if name in ("hook", "summary") else ("wow" if name in ("hard",) else "smile"))
    pose(pos, t, moving, vel, side, aim, mode)
    if name == "hook" and not moving and dt > 0.2 and cur[2] == 0.0:
        E["shL"].rotation_euler = (0, R(-150) + R(20) * math.sin(t * 9), 0)   # 손 흔들기
    # 짚는 칸 테두리
    if key and not moving and dt > 0.55:
        cx, cz, w_, h_ = fpos(key)
        kk = ease_out((dt - 0.55) / 0.25)
        HL[0].set(cx, cz, w_ * kk, h_ * kk)
        if key in HDR:
            hx, hy, hw, hh_ = HDR[key]
            q = P(hx, hy)
            HL[1].set(q.x, q.z, hw * kk, hh_ * kk)
    # 장면별 덧붙임
    if name == "machine":
        t_up0, t_up1 = 0.6, dur * 0.48
        t_dn0, t_dn1 = dur * 0.55, dur - 0.25
        if tt < t_dn0:
            ft = smooth((tt - t_up0) / (t_up1 - t_up0)) * DIST
            mach_at(ft)
            mask(ft, DIST)
        else:
            ft = DIST - smooth((tt - t_dn0) / (t_dn1 - t_dn0)) * DIST
            mach_at(ft, back=True, brush=ft <= RDROP)
        HL[0].hide()
    elif name == "narrow" and cur[3] == "map":
        t0 = cur[0] - a
        ft = smooth((tt - t0 - 0.4) / max(0.5, dur - t0 - 0.6)) * DIST
        mach_at(ft)
        if ft > STOP:
            LINE335.location = (P((MAPX0 + MAPX1) / 2, 0).x, -0.06, P(0, map_y(STOP)).z)
        HL[0].hide()
    elif name == "reverse":
        ft = DIST - smooth((tt - 0.2) / max(0.5, dur - 0.4)) * DIST
        mach_at(ft, back=True, brush=ft <= RDROP)
        LINE335.location = HIDE
        if ft < RDROP:     # 돌아오며 바르는 RDROP → RLO ft 띠
            lo = max(ft, RLO)
            z0, z1 = P(0, map_y(lo)).z, P(0, map_y(RDROP)).z
            HL[0].set(P((MAPX0 + MAPX1) / 2, 0).x, (z0 + z1) / 2, MW + 0.1, z1 - z0)
        else:
            HL[0].hide()
    elif name == "map" and cur[3] == "legend":
        cx, cz, w_, h_ = fpos("map")
        HL[1].set(P(505, 0).x, P(0, map_y(19)).z, 0.95, 3.4)   # 남색 부분
    set_cam(*cc)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료: bg.png(Track Zone Ratio '4.29' 를 짚는 학사모 앤볼, 화면 가운데쯤)"""
    b = next(x for x in BT if x[1] == "ratio")
    p, s_, m_ = char_target(b)
    pose(p, 0.0, False, 0.0, s_, 1.0, m_)
    face("wow")
    cx, cz, w_, h_ = fpos("ratioR")
    HL[0].set(cx, cz, w_, h_)
    set_cam((cx + p.x) / 2, cz + 0.2, 3.6)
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
