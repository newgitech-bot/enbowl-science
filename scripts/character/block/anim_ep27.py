"""EP.27 새해 인사 릴스: 산 사이로 떠오르는 볼링공 해.
  fly     운해 위 저공 비행 (어두운 새벽, 아주 넓은 화각)
  climb   능선을 타고 올라가 꼭대기에서 시야가 열림
  rise    두 봉우리 사이로 볼링공 해가 올라옴 (망원, 아래에서 올려다봄). T_HIT 에 구멍이 드러남
  summary 뒤로·위로 빠지며 능선 끝 앤볼과 산맥 전체 (인사 문구는 compose.py 의 greet).
          파이프라인이 summary 라는 이름을 찾지만 render.json 의 full_fps 로 24fps 를 그대로 쓴다.
사용법: python anim_ep27.py timeline.json OUT_DIR "0,30,60-65"   (RW, RH, SPP 환경변수)
"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import sunrise as S  # noqa: E402
import world as W  # noqa: E402
import sets  # noqa: E402
from world import R  # noqa: E402

FPS = 24
TL = json.load(open(sys.argv[1]))
OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
RW, RH = int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920))
SPP = int(os.environ.get("SPP", 20))
SHOT = {s["name"]: s for s in TL["shots"]}
T_CREST, T_HIT = TL["crest"], TL["hit"]
A = np.array


def smooth(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def smoother(x):
    x = min(1.0, max(0.0, x)); return x ** 3 * (x * (x * 6 - 15) + 10)


# ================= 빛 상태 (시간에 따라 이어서 변함) =================
# cool/warm: 안개 색(해 반대쪽/해 쪽), mid/zen: 하늘 가운데/꼭대기, sunL: 해 조명, amb: 구름 위·아래 주변광
def _L(**k):
    return {a: (np.array(b, float) if isinstance(b, (tuple, list)) else float(b)) for a, b in k.items()}


DAWN = _L(cool=(.020, .036, .085), warm=(.135, .085, .105), mid=(.018, .034, .088), zen=(.004, .009, .030),
          e1=.16, e2=.35, hp=5, glow=(.10, .045, .03), cir=.55, cirA=(.03, .045, .09), cirB=(.16, .075, .085), stars=.22,
          sunL=(.10, .10, .16), amb_t=(.060, .085, .165), amb_b=(.010, .017, .042), rays=0, rayth=.3, raycol=(1, .6, .3),
          bloom=.5, blth=.7, exp=1.62, haze=.00075, bars=0, world=(.05, .08, .17))
PRE = _L(cool=(.050, .062, .125), warm=(.62, .27, .13), mid=(.055, .070, .150), zen=(.010, .020, .062),
         e1=.14, e2=.38, hp=9, glow=(1.0, .42, .12), cir=.7, cirA=(.07, .07, .13), cirB=(.75, .27, .16), stars=.10,
         sunL=(1.1, .52, .24), amb_t=(.085, .095, .165), amb_b=(.022, .026, .056), rays=.9, rayth=.35, raycol=(1, .55, .22),
         bloom=.7, blth=.8, exp=1.45, haze=.00055, bars=0, world=(.09, .11, .20))
OPEN = _L(cool=(.090, .080, .145), warm=(.70, .20, .050), mid=(.115, .095, .19), zen=(.018, .030, .100),
          e1=.15, e2=.38, hp=10, glow=(1.2, .38, .075), cir=.8, cirA=(.15, .12, .18), cirB=(1.0, .33, .13), stars=0,
          sunL=(2.6, 1.30, .55), amb_t=(.15, .135, .20), amb_b=(.045, .040, .070), rays=1.2, rayth=.5, raycol=(1, .58, .22),
          bloom=.75, blth=.9, exp=1.15, haze=.00042, bars=1, world=(.15, .15, .23))
GOLD = _L(cool=(.150, .110, .155), warm=(.62, .20, .055), mid=(.185, .145, .225), zen=(.028, .050, .145),
          e1=.17, e2=.42, hp=7, glow=(.60, .21, .045), cir=.8, cirA=(.24, .15, .19), cirB=(.95, .30, .12), stars=0,
          sunL=(2.7, 1.30, .52), amb_t=(.16, .135, .19), amb_b=(.075, .062, .090), rays=1.0, rayth=.6, raycol=(1, .62, .27),
          bloom=.5, blth=1.0, exp=.95, haze=.00030, bars=1, world=(.22, .20, .27))


def light(t, shot):
    a, b = SHOT["climb"]["start"], T_CREST
    c, d = SHOT["rise"]["start"], SHOT["summary"]["start"]
    keys = [(0, DAWN), (a, S_mix(DAWN, PRE, .35)), (b - 1.5, PRE), (b + .55, OPEN), (c + 1.0, OPEN), (d + 2.5, GOLD), (99, GOLD)]
    for (t0, L0), (t1, L1) in zip(keys, keys[1:]):
        if t < t1:
            L = S_mix(L0, L1, smooth((t - t0) / (t1 - t0))); break
    L["bars"] = smooth((t - (T_CREST - .3)) / 1.0)
    if shot == "climb":      # 꼭대기를 넘는 순간 눈부심 → 눈이 적응
        x = t - T_CREST
        L["exp"] *= 1 + .55 * math.exp(-((x - .12) / .28) ** 2)
    if shot == "rise":       # 구멍이 드러나는 순간 전까지는 눈부신 빛 덩어리
        x = t - T_HIT
        L["bloom"] *= .8 + .5 * (1 - smooth((x + .15) / .55)) + .5 * math.exp(-max(x, 0) / .5) * (x >= 0)
        L["rays"] *= .75 + .8 * math.exp(-max(x, 0) / .9) * smooth((x + .4) / .4)
    return L


def S_mix(a, b, k):
    return {n: a[n] * (1 - k) + b[n] * k for n in a}


# ================= 재질 노드 =================
class N:
    """짧게 쓰는 셰이더 노드 도우미"""
    def __init__(self, m):
        m.use_nodes = True; self.nt = m.node_tree; self.nt.nodes.clear()

    def new(self, typ, **kw):
        n = self.nt.nodes.new(typ)
        for a, v in kw.items():
            setattr(n, a, v)
        return n

    def put(self, sock, v):
        if hasattr(v, "is_output") or hasattr(v, "links"):
            self.nt.links.new(v, sock)
        else:
            sock.default_value = v

    def math(self, op, *a, clamp=False):
        n = self.new("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate(a):
            self.put(n.inputs[i], v)
        return n.outputs[0]

    def vmath(self, op, *a, out=0):
        n = self.new("ShaderNodeVectorMath", operation=op)
        for i, v in enumerate(a):
            self.put(n.inputs[i], v)
        return n.outputs[out]

    def mix(self, k, a, b):
        n = self.new("ShaderNodeMix", data_type="RGBA")
        self.put(n.inputs[0], k); self.put(n.inputs[6], a); self.put(n.inputs[7], b)
        return n.outputs[2]

    def smap(self, x, a, b):
        n = self.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(n.inputs[0], x); n.inputs[1].default_value = a; n.inputs[2].default_value = b
        return n.outputs[0]


HAZE = []   # 프레임마다 값을 바꿀 노드 묶음


def add_haze(q, shader, near=0.0, scale=1.0):
    """거리 안개: 1-exp(-(거리)*k) 만큼 안개 색으로. 낮은 곳일수록 짙다."""
    geo = q.new("ShaderNodeNewGeometry"); cam = q.new("ShaderNodeCameraData")
    v = {n: q.new("ShaderNodeRGB") for n in ("cool", "warm")}
    sun = q.new("ShaderNodeCombineXYZ"); hp = q.new("ShaderNodeValue"); k = q.new("ShaderNodeValue")
    c = q.math("MULTIPLY", q.vmath("DOT_PRODUCT", geo.outputs["Incoming"], sun.outputs[0], out=1), -1.0)
    c = q.math("POWER", q.math("MAXIMUM", c, 0.0), hp.outputs[0])
    col = q.mix(c, v["cool"].outputs[0], v["warm"].outputs[0])
    z = q.new("ShaderNodeSeparateXYZ"); q.put(z.inputs[0], geo.outputs["Position"])
    low = q.math("EXPONENT", q.math("MULTIPLY", q.math("MAXIMUM", z.outputs[2], 0.0), -1 / 420.0))
    kk = q.math("MULTIPLY", k.outputs[0], q.math("ADD", 0.35, q.math("MULTIPLY", low, 0.9)))
    dist = q.math("MAXIMUM", q.math("SUBTRACT", cam.outputs["View Distance"], near), 0.0)
    f = q.math("SUBTRACT", 1.0, q.math("EXPONENT", q.math("MULTIPLY", q.math("MULTIPLY", dist, kk), -scale)))
    em = q.new("ShaderNodeEmission"); q.put(em.inputs[0], col)
    mx = q.new("ShaderNodeMixShader"); q.put(mx.inputs[0], f); q.put(mx.inputs[1], shader); q.put(mx.inputs[2], em.outputs[0])
    HAZE.append((v, sun, hp, k))
    return mx.outputs[0]


def rock_mat(name, snow=(150, 330), tex=0.02, haze=1.0, bump=1.0):
    m = bpy.data.materials.new(name); q = N(m)
    geo = q.new("ShaderNodeNewGeometry")
    n = q.new("ShaderNodeSeparateXYZ"); q.put(n.inputs[0], geo.outputs["Normal"])
    p = q.new("ShaderNodeSeparateXYZ"); q.put(p.inputs[0], geo.outputs["Position"])
    nz = q.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = tex; nz.inputs["Detail"].default_value = 11
    nz.inputs["Roughness"].default_value = .62; q.put(nz.inputs["Vector"], geo.outputs["Position"])
    nn = q.math("SUBTRACT", nz.outputs[0], .5)
    slope = q.smap(q.math("ADD", n.outputs[2], q.math("MULTIPLY", nn, .7)), .50, .70)
    hgt = q.smap(q.math("ADD", p.outputs[2], q.math("MULTIPLY", nn, 260.0)), *snow)
    sn = q.math("MULTIPLY", slope, hgt)
    rock = q.mix(nz.outputs[0], (.022, .024, .032, 1), (.095, .088, .092, 1))
    col = q.mix(sn, rock, (.70, .74, .82, 1))
    b = q.new("ShaderNodeBsdfDiffuse"); q.put(b.inputs[0], col); b.inputs[1].default_value = .6
    bp = q.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55 * bump; bp.inputs["Distance"].default_value = .25 / tex
    q.put(bp.inputs["Height"], nz.outputs[0]); q.put(b.inputs["Normal"], bp.outputs[0])
    o = q.new("ShaderNodeOutputMaterial"); q.put(o.inputs[0], add_haze(q, b.outputs[0], scale=haze))
    return m


def grid_mesh(name, h, sx, sy, sz):
    """높이 지도 → 메시. 가로 -sx~sx, 세로 -sy~sy."""
    ny, nx = h.shape
    x, y = np.meshgrid(np.linspace(-sx, sx, nx), np.linspace(-sy, sy, ny))
    co = np.stack([x, y, h * sz], -1).reshape(-1, 3).astype(np.float32)
    i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel()
    f = np.stack([i, i + 1, i + nx + 1, i + nx], -1).astype(np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel())
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(len(f), dtype=np.int32) * 4)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update(calc_edges=True)
    return me


GROUP = {}


def put(shot, me, loc, scale=(1, 1, 1), rot=0.0):
    o = bpy.data.objects.new(me.name, me); W.coll().objects.link(o)
    o.location = loc; o.scale = scale if isinstance(scale, tuple) else (scale,) * 3; o.rotation_euler = (0, 0, R(rot))
    for s in shot.split():
        GROUP.setdefault(s, []).append(o)
    return o


# ================= 장면 만들기 =================
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = W.setup_render(RW, RH, SPP)
sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 1
sc.render.use_persistent_data = True
sc.render.film_transparent = True
sc.view_settings.view_transform = "Raw"
sc.render.image_settings.media_type = "MULTI_LAYER_IMAGE"
sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
sc.render.image_settings.color_depth = "32"
vl = bpy.context.view_layer; vl.use_pass_position = True
CAM = W.camera(30); CAM.data.clip_end = 60000; CAM.data.clip_start = .05
CAM.data.sensor_width = 36; CAM.data.sensor_fit = "VERTICAL"; CAM.data.sensor_height = 36
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
BG = wd.node_tree.nodes["Background"]
sd = bpy.data.lights.new("sun", "SUN"); sd.angle = R(3); SUN = bpy.data.objects.new("sun", sd); W.coll().objects.link(SUN)

MTN = rock_mat("mtn")
MM = []
for sd_, sh, st in ((1, 1.35, 1.0), (2, 1.25, 1.15), (3, 1.5, 1.0), (4, 1.3, .9), (5, 1.45, 1.1), (6, 1.35, 1.0)):
    me = grid_mesh(f"mt{sd_}", S.mountain_map(sd_, sharp=sh, stretch=st), 1, 1, 1); me.materials.append(MTN); MM.append(me)

# --- fly: 양옆 봉우리 사이 골짜기
rr = np.random.default_rng(11)
for i, (x, y, r_, h) in enumerate(((-250, 330, 230, 300), (215, 520, 210, 260), (-330, 760, 300, 430), (300, 900, 260, 380), (-230, 1130, 200, 260),
                                   (330, 1350, 300, 470), (-420, 1500, 380, 560), (120, 2500, 520, 520), (-700, 2700, 700, 780), (760, 2900, 700, 860),
                                   (-150, 3900, 900, 760), (1100, 4400, 900, 900), (-1500, 4300, 1000, 1050))):
    put("fly", MM[i % 6], (x, y, -35), (r_, r_, h), rr.uniform(0, 360))

# --- climb: 큰 능선 벽 + 넘은 뒤 보이는 먼 산맥 (rise·summary 와 같은 쌍봉)
RID = S.ridge_map(3)
RX, RY, RZ = 700, 460, 520
rme = grid_mesh("ridge", RID, RX, RY, RZ); rme.materials.append(rock_mat('ridge', snow=(60, 330), tex=.085, haze=1.0, bump=.8))
put("climb", rme, (0, 0, -60))
for x, y, s_, h in ((-1150, 160, 620, 760), (1150, 120, 640, 820)):
    put("climb", MM[2 if x < 0 else 4], (x, y, -60), (s_, s_, h), 40)


def far_range(shot, y0, tag=0, twin=None):
    """겹겹이 멀어지는 산맥. y0 만큼 떨어진 곳부터."""
    for i, (x, y, r_, h) in enumerate(((-620, 700, 330, 290), (700, 850, 360, 330), (-1050, 1500, 620, 560), (1080, 1650, 640, 600),
                                       (-1700, 2600, 900, 820), (1750, 2700, 950, 860), (-560, 4300, 800, 560), (640, 4500, 850, 600), (0, 5200, 1100, 470),
                                       (-2600, 4800, 1500, 1250), (2700, 5000, 1500, 1300), (-1500, 7000, 1700, 980), (1600, 7200, 1800, 1040))):
        put(shot, MM[(i + tag) % 6], (x, y + y0, -60), (r_, r_, h), 57 * i + tag * 40)
    for x, y, r_, h, k, rz in twin or ((-560, 2500, 560, 700, 0, 20), (590, 2600, 600, 760, 3, 200)):
        put(shot, MM[k], (x, y + y0, -60), (r_, r_, h), rz)


far_range("climb", 700)

# --- rise: 망원으로 압축한 쌍봉. 앞쪽 낮은 능선 + 뒤쪽 겹
for x, y, r_, h, k, rz in ((-318, 2100, 360, 560, 0, 20), (345, 2200, 380, 640, 3, 205), (-10, 3600, 520, 190, 5, 80),
                           (-560, 3000, 420, 520, 2, 10), (600, 3100, 430, 560, 4, 120), (-150, 1150, 170, 78, 1, 0), (170, 1000, 150, 62, 2, 90),
                           (-820, 5200, 700, 640, 1, 0), (860, 5400, 720, 660, 5, 90), (60, 5600, 800, 260, 2, 45)):
    put("rise", MM[k], (x, y, -45), (r_, r_, h), rz)

# --- summary: 앤볼이 선 바위 능선 + 먼 산맥
far_range("summary", 300, 2, ((-640, 1750, 520, 560, 0, 20), (680, 1850, 560, 620, 3, 205)))


def spur_map(nx=420, ny=640):
    """카메라 쪽에서 해 쪽으로 뻗다 끝이 솟은 바위 능선. 가로 40, 세로 70 단위 (사람 키 1.4)."""
    x, y = np.meshgrid(np.linspace(-20, 20, nx), np.linspace(-50, 20, ny))
    cx = 1.6 * np.sin(y * .11 + .4) + .9 * S.fbm(y * .12, y * 0 + 3, 5, 3)
    cx = cx - np.interp(0, y[:, 0], cx[:, 0])
    top = 0.0 - .085 * np.maximum(-y, 0) - .0035 * np.maximum(-y, 0) ** 1.5 - .55 * np.maximum(y - 1.2, 0) ** 1.35
    d = np.abs(x - cx)
    h = top - np.maximum(d - .7, 0) ** .92 * 1.35
    rd = S.ridged(x * .16, y * .16, 12, 7)
    amp = np.clip((d - .5) / 3, 0, 1)
    h = h + (rd - .62) * (1.0 + 4.2 * amp) * np.clip(d / 1.2 + np.clip(np.abs(y) - 1.0, 0, 1) * .25, 0, 1)
    h = h + .22 * S.fbm(x * .9, y * .9, 4, 5) * np.clip(np.hypot(x - cx, y) - .5, 0, 1)
    return h


SP_MAP = spur_map()
sme = grid_mesh("spur", SP_MAP, 20, 35, 1)
SPM = rock_mat("spur", snow=(-900, -800), tex=.55, haze=.4, bump=.9); sme.materials.append(SPM)
SPX, SPY, SPZ = 0.0, 0.0, 330.0                       # 앤볼이 선 자리
SPUR = put("summary", sme, (SPX, SPY - 15, SPZ))
_i0 = int(np.argmin(np.abs(np.linspace(-50, 20, 640))))
FOOT = float(SP_MAP[_i0 - 2:_i0 + 3, 206:214].max()) - .02
EN = sets.person("enbowl", (SPX, SPY, SPZ + FOOT + .0), R(180 - 14), "happy")
BB = W.ball((52, 60, 120), r=.17); sets.hold(EN, BB, "R", (0, -.03, -.20))
EN["shR"].rotation_euler = (R(4), R(9), 0); EN["shL"].rotation_euler = (0, R(-9), 0)


def kids(o):
    out = [o]
    for c in o.children:
        out += kids(c)
    return out


GROUP["summary"] += [o for o in kids(EN["root"]) if o.type != "EMPTY" and not o.hide_render]

# ================= 볼링공 해 =================


def ball_sun():
    """스스로 빛나는 볼링공. 반지름 1, 구멍은 -y 쪽(엄지 1 + 중지·약지 2). 특정 제품 무늬가 아닌 소용돌이 무늬."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=1)
    b = bpy.context.object; b.name = "ballsun"
    for p in b.data.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new("ballsun"); q = N(m)
    tc = q.new("ShaderNodeTexCoord"); lw = q.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5
    w1 = q.new("ShaderNodeTexNoise"); w1.inputs["Scale"].default_value = 1.15; w1.inputs["Detail"].default_value = 3
    q.put(w1.inputs["Vector"], tc.outputs["Object"])
    off = q.vmath("SCALE", q.vmath("SUBTRACT", w1.outputs["Color"], (.5, .5, .5)))
    off.node.inputs["Scale"].default_value = 2.6
    v = q.vmath("ADD", tc.outputs["Object"], off)
    n1 = q.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.5; n1.inputs["Detail"].default_value = 5
    n1.inputs["Distortion"].default_value = 1.6; q.put(n1.inputs["Vector"], v)
    rp = q.new("ShaderNodeValToRGB"); q.put(rp.inputs[0], n1.outputs[0]); cr = rp.color_ramp
    cols = [(.30, (.30, .022, .004)), (.41, (.62, .075, .006)), (.50, (.98, .20, .012)), (.56, (1.45, .52, .060)), (.61, (1.02, .22, .014)), (.72, (.50, .055, .005))]
    cr.elements[0].position, cr.elements[1].position = cols[0][0], cols[-1][0]
    cr.elements[0].color = cols[0][1] + (1,); cr.elements[1].color = cols[-1][1] + (1,)
    for p_, c_ in cols[1:-1]:
        cr.elements.new(p_).color = c_ + (1,)
    # 가장자리로 갈수록 밝은 금빛 테
    rim = q.math("POWER", lw.outputs["Facing"], 2.6)
    col = q.mix(q.math("MULTIPLY", rim, .85, clamp=True), rp.outputs[0], (1.7, .66, .12, 1))
    # 유약 같은 윗빛 (볼 느낌): 위 왼쪽에 부드러운 하이라이트
    geo = q.new("ShaderNodeNewGeometry")
    hl = q.vmath("DOT_PRODUCT", geo.outputs["Normal"], tuple(Vector((-.42, -.72, .55)).normalized()), out=1)
    hl = q.math("MULTIPLY", q.smap(hl, .93, 1.0), .28)
    col = q.mix(hl, col, (1.9, 1.15, .45, 1))
    # 아래쪽은 짙은 노을 안개에 잠김
    z = q.new("ShaderNodeSeparateXYZ"); q.put(z.inputs[0], geo.outputs["Position"])
    fz = q.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); q.put(fz.inputs[0], z.outputs[2])
    fz.inputs[3].default_value = .85; fz.inputs[4].default_value = 0.0
    glowc = q.new("ShaderNodeRGB")
    st = q.new("ShaderNodeValue")
    white = q.new("ShaderNodeValue")
    em = q.new("ShaderNodeEmission")
    c2 = q.mix(white.outputs[0], col, (2.1, .86, .20, 1))
    q.put(em.inputs[0], q.mix(fz.outputs[0], c2, glowc.outputs[0])); q.put(em.inputs[1], st.outputs[0])
    o = q.new("ShaderNodeOutputMaterial"); q.put(o.inputs[0], em.outputs[0])
    b.data.materials.append(m)
    # 구멍: 실제 볼 비율(지름 21.8cm, 구멍 약 2.5cm)보다 조금 키워 멀리서도 읽히게
    dark = bpy.data.materials.new("hole"); qd = N(dark); e2 = qd.new("ShaderNodeEmission")
    e2.inputs[0].default_value = (.050, .010, .004, 1); od = qd.new("ShaderNodeOutputMaterial"); qd.put(od.inputs[0], e2.outputs[0])
    ringm = bpy.data.materials.new("holering"); qr = N(ringm); e3 = qr.new("ShaderNodeEmission")
    e3.inputs[0].default_value = (.36, .060, .008, 1); oo = qr.new("ShaderNodeOutputMaterial"); qr.put(oo.inputs[0], e3.outputs[0])
    wh2 = []
    for q_, e_, dk in ((qd, e2, (.030, .005, .002, 1)), (qr, e3, (.30, .040, .005, 1))):   # 드러나기 전에는 구멍도 빛에 묻혀 있다
        wv = q_.new("ShaderNodeValue"); wh2.append(wv)
        q_.put(e_.inputs[0], q_.mix(wv.outputs[0], dk, (2.1, .86, .20, 1)))
    hs = []
    ca, sa = math.cos(R(27)), math.sin(R(27))      # 비스듬히 기울여 사람 얼굴처럼 보이지 않게
    for hx, hz, hr in ((-.150, .43, .112), (.150, .43, .112), (0.0, -.40, .132)):
        hx, hz = hx * ca + hz * sa, -hx * sa + hz * ca
        d = Vector((hx, -math.sqrt(1 - hx * hx - hz * hz), hz))
        quat = d.to_track_quat("Z", "Y")
        for rr_, dep, mt, lift in ((hr * 1.13, .012, ringm, 1.0), (hr, .016, dark, 1.0)):
            bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rr_, depth=dep, location=d * (lift - rr_ * rr_ / 2 + dep / 2 + .001))
            c = bpy.context.object; c.rotation_mode = "QUATERNION"; c.rotation_quaternion = quat
            c.data.materials.append(mt); c.parent = b; hs.append(c)
    return b, hs, dict(st=st, white=white, fz=fz, glow=glowc, wh2=wh2)


BALL, HOLES, BM = ball_sun()
GROUP.setdefault("rise", []).extend([BALL] + HOLES); GROUP["summary"].extend([BALL] + HOLES)
CT = S.cloud_tex()
for g in GROUP.values():
    for o in g:
        o.hide_render = True
print("scene", round(time.time() - t0, 1), "s", flush=True)


# ================= 능선 넘기 카메라 길 =================
def _ridge_path():
    ys = np.linspace(-RY, RY, RID.shape[0])
    col = RID[:, RID.shape[1] // 2 - 12: RID.shape[1] // 2 + 13].max(1) * RZ - 60
    n = len(ys); env = np.array([col[max(0, i - 6):min(n, i + 14)].max() for i in range(n)])
    k = np.exp(-(np.arange(-24, 25) / 11.0) ** 2); k /= k.sum()
    env = np.convolve(np.pad(env, 24, mode="edge"), k, mode="valid")
    return ys, col, env


PYS, PCOL, PENV = _ridge_path()
YC = float(PYS[np.argmax(PCOL)])       # 꼭대기 y


def set_ball(center, r, spin_z, tilt, strength, white, fog0, fog1, L):
    BALL.location = center; BALL.scale = (r,) * 3; BALL.rotation_euler = (R(tilt), 0, R(spin_z))
    BM["st"].outputs[0].default_value = strength; BM["white"].outputs[0].default_value = white
    for v_ in BM["wh2"]:
        v_.outputs[0].default_value = min(1.0, white * 1.07)
    BM["fz"].inputs[1].default_value = fog0; BM["fz"].inputs[2].default_value = fog1
    BM["glow"].outputs[0].default_value = tuple(L["warm"] * 1.15 / max(strength, .01)) + (1,)


def shot_state(t):
    """(장면 이름, 카메라 위치, 바라볼 곳, 렌즈, 기울기, 해 방향, 구름 설정)"""
    name = next((s["name"] for s in TL["shots"] if s["start"] <= t < s["end"]), "summary")
    s = SHOT[name]; tt = t - s["start"]; dur = s["end"] - s["start"]; u = tt / dur
    L = light(t, name)
    cl = dict(zb=-30.0, zt=26.0, S=150.0, sig=.075)
    if name == "fly":
        y = -120 + 118 * tt + 3.5 * tt * tt
        x = 34 * math.sin(tt * .55 - .5); z = 39 + 6 * math.sin(tt * .8 + .6) + 10 * smooth((u - .6) / .4)
        cam = (x, y, z); tgt = (x + 38 * math.cos(tt * .55 - .5) + 8, y + 300, z + 28 + 18 * u); lens = 19
        roll = -7 * math.cos(tt * .55 - .5)
        sun = A([.05, 1, .035]); L["glow"] = L["glow"] * (.6 + .5 * u)
        cl.update(S=125.0, zt=30.0, zb=-34); L["cloudk"] = .8; L["amb_t"] = L["amb_t"] * .72
    elif name == "climb":
        k = tt / (T_CREST - s["start"])                       # 1 = 꼭대기
        y0 = YC - 395
        y = y0 + (YC - y0) * (k * .82 + .18 * k * k if k < 1 else 1 + (k - 1) * 1.18)
        z = float(np.interp(min(y, YC), PYS, PENV)) + 13 + 16 * smooth((k - .8) / .5) + 10 * smooth((k - 1) / .3)
        z = max(z, 8)
        x = 10 * math.sin(tt * .5)
        pit = 25 - 6 * smooth(k / .6) - 25 * smooth((k - .74) / .42)      # 처음엔 벽을 올려다보다가 넘으며 수평으로
        cam = (x, y, z); tgt = (x * .4, y + 300, z + 300 * math.tan(R(pit))); lens = 21 + 5 * smooth((k - .9) / .4)
        roll = 5 * math.sin(tt * .6)
        ang = math.atan2(PCOL.max() - z - 4, max(YC - y, 60.0)) if y < YC else 0.0             # 능선 바로 뒤에서 빛이 새어 나오게
        sun = A([.06, 1, max(.045, math.tan(max(0, ang)) + .02)])
        L["world"] = L["world"] * 2.0; L["glow"] = L["glow"] * 1.25
        cl.update(S=230.0, zt=44.0, zb=-50, sig=.05)
    elif name == "rise":
        # 볼 화면 반지름 = 0.89 * 반폭. 볼은 8000 떨어진 곳
        lens = 84 - 5 * u; D = 8000.0; r = D * .105
        zc = 240 + (1060 - 240) * (1 - (1 - min(1, tt / dur)) ** 1.35)
        cam = (-14 + 26 * u, 0, 84 + 6 * u); tgt = (0 + 6 * u, 1000, 84 + 6 * u + 1000 * math.tan(R(6.6 + .6 * u)))
        roll = 0
        x = t - T_HIT
        wh = 1 - smooth((x + .06) / .42)
        set_ball((10, D, zc), r, -16 + 5.2 * tt, 6, 1.0 + .25 * wh, .93 * wh, zc - r * 1.0, zc - r * .15, L)
        sun = A([10, D, zc + 40]) - A(cam)
        cl.update(S=210.0, zt=62.0, zb=-70, sig=.05); L["haze"] = .00011; L["exp"] *= .80; L["cloudk"] = .42
    else:
        x = min(1.0, (tt + .25) / (dur * .82)); k = (1 - (1 - x) ** 2.6) * .95 + .05 * u                      # 뒤로, 위로
        back = 5.5 + 23.5 * k; up = 2.0 + 5.0 * k
        cam = (SPX + 1.3 + 1.6 * k, SPY - back, SPZ + up)
        lens = 80 - 45 * k
        D = 9000.0; r = D * .168; zc = SPZ + D * math.tan(R(5.0 + 1.7 * smooth(u)))
        # 볼 윗선이 화면 y 330 → 500 으로 내려오게 (위쪽은 인사 문구 자리)
        ytop = 330 + 170 * k
        aim = math.atan2(zc - cam[2], D) + math.asin(.168) - math.atan((960 - ytop) / 960 * 18 / lens)
        tgt = (cam[0] + (-.030 - .035 * k) * 100 * 1.0 + 3.2, cam[1] + 100, cam[2] + 100 * math.tan(aim)); roll = 0
        set_ball((-60, D, zc), r, 2 + 2.0 * tt, 5, .98, 0, zc - r * 1.02, zc - r * .25, L)
        sun = A([-60, D, zc + r * .3]) - A(cam)
        cl.update(S=330.0, zt=70.0, zb=-80, sig=.035); L["cloudk"] = .55; L["haze"] = .00015; L["exp"] *= .88
    L["sun"] = sun / np.linalg.norm(sun)
    return name, cam, tgt, lens, roll, L, cl


_vis = [None]


def frame(f):
    t = f / FPS
    name, cam, tgt, lens, roll, L, cl = shot_state(t)
    if _vis[0] != name:
        for g in GROUP.values():
            for o in g:
                o.hide_render = True
        for o in GROUP[name]:
            o.hide_render = False
        _vis[0] = name
    W.look(CAM, cam, tgt, lens)
    if roll:
        from mathutils import Quaternion
        CAM.rotation_quaternion = CAM.rotation_quaternion @ Quaternion((0, 0, 1), R(roll))
    BG.inputs[0].default_value = tuple(L["world"]) + (1,); BG.inputs[1].default_value = 1.0
    ls = L["sun"].copy(); ls[2] = max(ls[2], .10); ls /= np.linalg.norm(ls)      # 산 조명은 살짝 높여 능선 테두리가 살게
    e = float(L["sunL"].max()); sd.energy = e * 3.2; sd.color = tuple(L["sunL"] / e)
    SUN.rotation_mode = "QUATERNION"; SUN.rotation_quaternion = Vector(ls).to_track_quat("Z", "Y")
    for v, sn, hp, k in HAZE:
        v["cool"].outputs[0].default_value = tuple(L["cool"]) + (1,); v["warm"].outputs[0].default_value = tuple(L["warm"]) + (1,)
        for i in range(3):
            sn.inputs[i].default_value = float(L["sun"][i])
        hp.outputs[0].default_value = L["hp"]; k.outputs[0].default_value = L["haze"]
    if name == "summary":     # 옷자락이 흔들리듯 아주 작은 숨쉬기
        EN["head"].rotation_euler = (R(-5), 0, R(2 * math.sin(t * .8)))
        EN["shL"].rotation_euler = (R(2 * math.sin(t * 1.1)), R(-9 - 1.5 * math.sin(t * 1.3)), 0)
    exr = os.path.join(OUT, f"_{f:04d}.exr"); sc.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    import OpenEXR
    with OpenEXR.File(exr, separate_channels=True) as fh:
        ch = fh.parts[0].channels if len(fh.parts) == 1 else {k: c for p in fh.parts for k, c in p.channels.items()}
        get = lambda s: next(np.array(c.pixels, np.float32) for k, c in ch.items() if k.endswith(s))  # noqa: E731
        rgb = np.dstack([get("Combined." + c) for c in "RGB"]); al = np.clip(get("Combined.A"), 0, 1); pos = np.dstack([get("Position." + c) for c in "XYZ"])
    os.remove(exr)
    # --- 합성: 하늘 → 산·볼 → 운해 → 빛줄기·번짐
    q = CAM.rotation_quaternion
    rt, upv, fw = (np.array(q @ Vector(v)) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1)))
    thy = 18.0 / lens; thx = thy * RW / RH
    jj, ii = np.mgrid[0:RH, 0:RW]
    d = fw + rt * ((2 * (ii + .5) / RW - 1) * thx)[..., None] + upv * ((1 - 2 * (jj + .5) / RH) * thy)[..., None]
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    o = A(cam, float) if not isinstance(cam, np.ndarray) else cam
    hit = np.any(pos != 0, axis=2)
    dist = np.where(hit, np.linalg.norm(pos - o, axis=2), 1e9)
    sk = S.sky(d, L, CT, t)
    im = rgb + sk * (1 - al[..., None])
    C = S.clouds(CT, o, rt, upv, fw, thx, thy, dist, L["sun"], L["sunL"] * .85 * L.get("cloudk", 1.0), L["amb_t"] * 2.2, L["amb_b"] * 2.0, cl["zb"], cl["zt"], cl["S"], cl["sig"],
                 t, RW, RH, 14000.0, L["haze"], 0)
    C = S.undither(C)
    a = C[..., 3:4]
    hz = S.haze_col(d, L); fk = 1 - np.exp(-C[..., 4:5] * L["haze"] * 1.15)
    im = im * (1 - a) + C[..., :3] * (1 - fk) + hz * a * fk
    farball = (dist > 7000) & hit
    mask = np.where(farball, 1.0, 1 - al) * (1 - C[..., 3])
    s = L["sun"]; px = ((s @ rt) / (s @ fw) / thx + 1) / 2 * RW; py = (1 - (s @ upv) / (s @ fw) / thy) / 2 * RH
    out = S.finish(im, mask, (px, py), L, f)
    from PIL import Image
    Image.fromarray(out).save(os.path.join(OUT, f"{f:04d}.png"))


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


if __name__ == "__main__":
    for f in parse(sys.argv[3]):
        t1 = time.time(); frame(f); print("frame", f, round(time.time() - t1, 1), "s", flush=True)
