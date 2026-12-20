"""EP.22 손가락이 공에서 안 빠질 때 (Fukui et al. 2009 사례 보고) 릴스 애니메이션. 샷 타이밍은 timeline.json(초)을 따른다.
사용법: python anim_ep22.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)
장소: 볼링장 world.alley() 기본(하얀 톤·레인 30개, 레인 x=0 사용) · 연구실 sets.lab(90) · 프로샵 sets.proshop(60)
      + 확대 모형 스튜디오(X=150: 반으로 자른 큰 볼 + 블록 손가락)
등장인물: 앤볼(enbowl) · 루키(rookie, 사례의 20살 남성 역) · 연구원(researcher) · 프로샵(proshop) · 친구 1명
샷: hook(뒤 바닥 광각: 투구 중 볼이 손에서 안 떨어짐 → 앞 망원 심도: 손을 감싸 쥔 루키)
    case(높은 비스듬한 광각: 친구들과 → 파울라인 옆 슬로모션 다시 보기, 손에 빨간 고리)
    xray(연구실 화면으로 돌리 인 → 엑스레이 망원)
    mech(확대 모형 옆 → 마디 접사 심도: 볼이 꺾이며 가장자리가 손등 쪽을 침, 손바닥 쪽으로 빠짐)
    treat(나사 고정 엑스레이 → 볼링장: 다시 던져 스트라이크)
    cause(프로샵 바닥 광각 기울임 → 볼 구멍 접사)
    grip(확대 모형 두 개: 컨벤셔널 가운데 마디까지 / 핑거팁 끝마디까지)
    limit(연구실 천장 수직 부감: 힘판 위 한 사람 → 연구원 망원)
    tip(볼 거치대 앞 앤볼: 볼 고르기 → 낮은 접사)
    warn(소파에 앉아 손을 쥔 루키 망원 → 높은 부감)
    summary(앤볼 크레인 다운)
"""
import json
import math
import os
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
xs = W.alley()
PINS = W.pin_set(LX, "m")
P0 = {p.name: p.location.copy() for p in PINS}
LABX, SHOPX, STX = 90.0, 60.0, 150.0
LAB = S.lab(LABX)
SHOP = S.proshop(SHOPX)
LAB_CEIL = [o for o in bpy.data.objects if o.type == "MESH" and o.location.z > 3.3 and abs(o.location.x - LABX) < 7]
LAB_CEIL_L = [o for o in bpy.data.objects if o.type == "LIGHT" and o.location.z > 3.3 and abs(o.location.x - LABX) < 7]


# ---------------- 엑스레이 화면 텍스처 (코드로 그린 그림, 원문 그림 아님) ----------------
def xray_tex(name, bent=True):
    from PIL import Image, ImageDraw, ImageFilter
    path = os.path.join(W.TEX, name + ".png")
    Wd, Hd = 1600, 875
    im = Image.new("RGB", (Wd, Hd), (8, 14, 30))
    soft = Image.new("L", (Wd, Hd), 0)
    sd = ImageDraw.Draw(soft)
    bone = Image.new("L", (Wd, Hd), 0)
    bd = ImageDraw.Draw(bone)

    def seg(d, a, b, w, fill):
        d.line([a, b], fill=fill, width=w)
        for p in (a, b):
            d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=fill)

    y0 = 300
    mcp, pip = (520, y0), (930, y0)
    if bent:
        a = R(100)
        base = (pip[0] + 18, pip[1] + 46)                   # 손바닥 쪽으로 빠진 가운데 마디뼈
        dip = (base[0] + 250 * math.cos(a), base[1] + 250 * math.sin(a))
        a2 = R(118)
        tip = (dip[0] + 170 * math.cos(a2), dip[1] + 170 * math.sin(a2))
    else:
        base = (pip[0] + 14, pip[1])
        dip = (base[0] + 250, base[1] + 6)
        tip = (dip[0] + 175, dip[1] + 16)
    # 살 (희미하게)
    seg(sd, (60, y0 + 10), mcp, 230, 110)
    seg(sd, mcp, pip, 170, 110)
    seg(sd, base, dip, 150, 110)
    seg(sd, dip, tip, 134, 110)
    # 뼈
    seg(bd, (90, y0 + 6), (480, y0), 92, 215)
    seg(bd, (562, y0), (892, y0), 84, 230)
    seg(bd, (base[0] + 10 * (1 if not bent else 0), base[1]), dip, 74, 230)
    seg(bd, dip, tip, 62, 230)
    bd.ellipse((tip[0] - 26, tip[1] - 26, tip[0] + 26, tip[1] + 26), fill=230)
    glow = bone.filter(ImageFilter.GaussianBlur(10))
    soft = soft.filter(ImageFilter.GaussianBlur(18))
    base_im = Image.merge("RGB", [soft.point(lambda v: v * 0.55), soft.point(lambda v: v * 0.7), soft])
    im = Image.blend(im, base_im, 0.6)
    col = Image.new("RGB", (Wd, Hd), (205, 228, 250))
    im = Image.composite(col, im, bone)
    gl = Image.new("RGB", (Wd, Hd), (90, 150, 230))
    im = Image.composite(gl, im, glow.point(lambda v: int(v * 0.35)))
    d = ImageDraw.Draw(im)
    if bent:
        # 손등 쪽으로 떨어진 뼈 조각 + 빨간 표시
        d.polygon([(915, y0 - 44), (968, y0 - 50), (975, y0 - 26), (922, y0 - 20)], fill=(225, 240, 255))
        d.ellipse((880, y0 - 92, 1010, y0 + 16), outline=(255, 70, 70), width=9)
        # 각도 호 (약 100도)
        cx, cy = pip
        d.arc((cx - 150, cy - 150, cx + 150, cy + 150), 0, 100, fill=(255, 214, 60), width=10)
        d.line([pip, (pip[0] + 210, pip[1])], fill=(255, 214, 60), width=6)
    else:
        # 나사 (가는 막대 + 머리 + 나사산)
        a, b = (912, y0 - 58), (1000, y0 + 22)
        d.line([a, b], fill=(250, 250, 255), width=16)
        d.ellipse((a[0] - 18, a[1] - 18, a[0] + 18, a[1] + 18), fill=(250, 250, 255))
        for k in range(1, 6):
            px = a[0] + (b[0] - a[0]) * k / 6
            py = a[1] + (b[1] - a[1]) * k / 6
            d.line([(px - 12, py + 9), (px + 12, py - 9)], fill=(150, 170, 200), width=4)
        d.ellipse((860, y0 - 110, 1050, y0 + 70), outline=(60, 224, 122), width=9)
    d.rectangle((0, 0, Wd, 34), fill=(255, 114, 0))
    im.save(path)
    return path


XR = {}
for k, bent in (("xr1", True), ("xr2", False)):
    XR[k] = W.plane((LABX, 6.29, 1.75), (3.2, 1.75), W.img_mat(xray_tex(f"ep22_{k}", bent), 1.4), rot=(R(90), 0, 0))
    XR[k].hide_render = True


# ---------------- 확대 모형 스튜디오 ----------------
def studio():
    W.box((STX, 2.0, -0.05), (24, 24, 0.1), (46, 52, 88), 0.0, 0.6)
    W.box((STX, 7.5, 4.0), (24, 0.2, 8.0), (34, 38, 70), 0.0, 0.8)
    W.box((STX + 12, 2.0, 4.0), (0.2, 24, 8.0), (34, 38, 70), 0.0, 0.8)
    W.box((STX, 7.38, 0.6), (24, 0.04, 0.08), W.ORANGE, 0.0, emit=1.5)
    for loc, e in (((STX - 5, -2.0, 6.0), 520), ((STX + 4, -3.0, 4.0), 220), ((STX - 2, 5.0, 6.5), 260)):
        ld = bpy.data.lights.new("st", "AREA"); ld.size = 5; ld.energy = e
        o = bpy.data.objects.new("st", ld); o.location = loc
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (Vector((STX, 0, 1.5)) - Vector(loc)).to_track_quat("-Z", "Y")
        W.coll().objects.link(o)


SKIN = (226, 186, 150)
LP, LM, LD, TH = 0.46, 0.30, 0.24, 0.14
BALL_R = 0.8


def macro(X0, Y0, Z0, deep="pip", ball_rgb=(40, 70, 160)):
    """손가락 끝이 +y, 손등 +z. 볼은 x<X0 쪽 반을 잘라 낸 단면(카메라는 -x 쪽에서 본다)."""
    ins = LM + LD if deep == "pip" else LD
    ye = Y0                                   # 구멍 입구
    pip_y = ye - (0.0 if deep == "pip" else LM)
    mcp_y = pip_y - LP
    root = W.empty("mroot", (X0, mcp_y, Z0))
    W.box((0, -0.26, 0), (0.5, 0.5, 0.17), SKIN, 0.04, P=root)                       # 손바닥
    W.box((-0.17, -0.12, -0.06), (0.12, 0.3, 0.12), SKIN, 0.03, P=root)              # 다른 손가락 뿌리
    W.box((0, LP / 2, 0), (TH, LP - 0.02, TH), SKIN, 0.03, P=root)
    W.box((0, LP - 0.01, TH / 2 + 0.001), (TH * 0.7, 0.012, 0.004), (200, 160, 140), 0.0, P=root)   # 주름
    pip = W.empty("mpip", (0, LP, 0), root)
    mid = W.empty("mmid", (0, 0, 0), pip)
    W.box((0, LM / 2, 0), (TH * 0.96, LM - 0.02, TH * 0.96), SKIN, 0.03, P=mid)
    dip = W.empty("mdip", (0, LM, 0), mid)
    W.box((0, LD / 2, 0), (TH * 0.92, LD - 0.02, TH * 0.92), SKIN, 0.035, P=dip)
    W.box((0, LD * 0.62, TH * 0.46), (TH * 0.66, LD * 0.5, 0.012), (250, 214, 210), 0.004, P=dip)   # 손톱
    # 볼: PIP 를 중심으로 도는 피벗 아래
    piv = W.empty("mpiv", (X0, pip_y, Z0))
    bh = W.empty("mball", (0, 0, 0), piv)
    yc_rel = ye + BALL_R - pip_y
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=BALL_R, location=(0, 0, 0))
    b = bpy.context.object
    bpy.ops.object.shade_smooth()
    b.parent = bh
    b.location = (0, yc_rel, 0)
    b.data.materials.append(W.mat(ball_rgb, 0.25, coat=0.6))
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=TH * 0.62, depth=1.0, location=(0, 0, 0), rotation=(R(90), 0, 0))
    hole = bpy.context.object
    hole.parent = bh
    hole.location = (0, ye - pip_y + 0.3, 0)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    cutb = bpy.context.object
    cutb.parent = bh
    cutb.scale = (2.0, 3.0, 3.0)
    cutb.location = (-1.0, yc_rel, 0)
    for o, op in ((hole, "DIFFERENCE"), (cutb, "DIFFERENCE")):
        m = b.modifiers.new("cut", "BOOLEAN"); m.object = o; m.operation = op
        o.hide_render = True; o.hide_viewport = True
    # 구멍 안쪽을 어둡게 (반원 홈)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=TH * 0.61, depth=ins + 0.12, location=(0, 0, 0), rotation=(R(90), 0, 0))
    inner = bpy.context.object
    inner.parent = bh
    inner.location = (0.004, ye - pip_y + (ins + 0.12) / 2 - 0.02, 0)
    inner.scale = (1, 1, 1)
    inner.data.materials.append(W.mat((18, 20, 30), 0.6))
    mi = inner.modifiers.new("half", "BOOLEAN"); mi.object = cutb; mi.operation = "DIFFERENCE"
    inner.hide_render = True                  # 기본은 숨김 (단면 홈 그림자로 충분하면 그대로)
    # 강조 고리 (마디 위치)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.014, location=(0, 0, 0), rotation=(R(90), 0, 0))
    ring = bpy.context.object
    ring.parent = root if deep == "pip" else mid
    ring.location = (0, LP, 0) if deep == "pip" else (0, LM, 0)
    ring.data.materials.append(W.mat(W.ORANGE if deep == "pip" else (150, 156, 176), 0.4, emit=4.0))
    return {"root": root, "pip": pip, "mid": mid, "dip": dip, "piv": piv, "ball": bh, "ring": ring,
            "home": (Vector((X0, mcp_y, Z0)), Vector((X0, pip_y, Z0))), "deep": deep}


studio()
MZ1, MZ2 = 2.5, 0.82
M1 = macro(STX, 0.0, MZ1, "pip")
M2 = macro(STX, 0.0, MZ2, "dip", ball_rgb=(170, 40, 60))
# 충격 표시 (빨간 빛) + 화살표 2개
FLASH = W.sphere(HIDE, 0.03, (255, 60, 60), 0.4, 0.0, seg=24)
FLASH.data.materials[0] = W.mat((255, 60, 60), 0.4, emit=12.0)


def arrow(rgb):
    E = W.empty("arrow", HIDE)
    W.box((0, 0, 0.16), (0.045, 0.045, 0.22), rgb, 0.01, P=E, emit=1.5)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.08, depth=0.12, location=(0, 0, 0.0), rotation=(R(180), 0, R(45)))
    c = bpy.context.object
    c.parent = E
    c.location = (0, 0, 0.02)
    c.data.materials.append(W.mat(rgb, 0.4, emit=1.5))
    return E


AR_RED, AR_BLUE = arrow((255, 70, 70)), arrow((70, 150, 255))

# ---------------- 등장인물 ----------------
CH = {
    "K": S.person("rookie", HIDE, math.pi, "smile"),
    "E": S.person("enbowl", HIDE, math.pi, "smile"),
    "Rs": S.person("researcher", HIDE, 0, "smile"),
    "P": S.person("proshop", HIDE, 0, "smile"),
    "F": W.character(HIDE, math.pi, "happy", shirt=(60, 190, 150), hair="spike"),
}
FACE = {k: ("happy" if k == "F" else "smile") for k in CH}
BALL_K = W.ball((60, 130, 255), slash=None)
BALL_E = W.ball(W.CHAR)
BALL_A = W.ball((230, 70, 70), r=0.15, slash=None)       # 거치대 하우스볼 1 (안 빠짐)
BALL_B = W.ball((90, 200, 120), r=0.15, slash=None)      # 하우스볼 2 (쏙 빠짐)
SHOPBALL = D.ball_hd((200, 40, 50), swirl=(255, 130, 120), name="shopball")
SHOPBALL.scale = (1.5, 1.5, 1.5)
SPLINT = W.box(HIDE, (0.13, 0.13, 0.16), (250, 250, 250), 0.02)
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.018, location=HIDE)
RING = bpy.context.object
RING.data.materials.append(W.mat((255, 60, 60), 0.4, emit=8.0))
SPOT = None

W.lights_world()
ld = bpy.data.lights.new("spot", "SPOT"); ld.energy = 0; ld.spot_size = R(30); ld.spot_blend = 0.4
SPOT = bpy.data.objects.new("spot", ld); SPOT.location = (LABX, 2.4, 3.4); W.coll().objects.link(SPOT)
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


def grab_hand(J):
    """왼손으로 오른손을 감싸 쥔 자세"""
    J["shR"].rotation_euler = (R(-55), 0, R(-18))
    J["shL"].rotation_euler = (R(-60), 0, R(-38))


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


def path(s, x0, lane_x, out=0.38, end=0.06):
    a = Vector((x0, 0.2, BR))
    m = Vector((lane_x + out, L * 0.6, BR))
    b = Vector((lane_x + end, L - 0.95, BR))
    return (1 - s) ** 2 * a + 2 * (1 - s) * s * m + s * s * b


def pins_reset():
    for p in PINS:
        p.rotation_mode = "QUATERNION"
        p.location = P0[p.name].copy()
        p.rotation_quaternion = Quaternion()


def pins_pose(t_after):
    hit = Vector((LX + 0.06, L - 0.86, 0))
    for i, p in enumerate(PINS):
        base = P0[p.name]
        p.rotation_mode = "QUATERNION"
        p.location = base.copy()
        p.rotation_quaternion = Quaternion()
        if t_after <= 0:
            continue
        d = base - hit
        d.z = 0
        dist = d.length
        d = (d.normalized() if dist > 1e-3 else Vector((0, 1, 0))) + Vector((0, 0.6, 0))
        d.normalize()
        k = smooth((t_after - dist / 3.0) / 0.35)
        if k <= 0:
            continue
        p.rotation_quaternion = Quaternion(Vector((0, 0, 1)).cross(d).normalized(), math.pi / 2 * k + 0.25 * k * (i % 3))
        p.location = base + d * 0.4 * k + Vector((0, 0, 0.08 * math.sin(math.pi * k)))


def throw(J, b, t, t0):
    """정상 투구. 반환: 핀에 맞은 뒤 지난 시간"""
    u = (t - t0) / TA
    if u < 0:
        reset(J, (LX, Y0, 0)); hold_pose(J); ball_at_chest(J, b)
        return -9
    approach(J, LX, min(u, 1.0))
    t_rel = t0 + TA * REL_U
    if t < t_rel:
        b.location = hand_pos(J)
        return -9
    s = (t - t_rel) / TRAVEL
    if s <= 1:
        b.location = path(s, LX + 0.25, LX)
        b.rotation_euler = (-(s * L) / BR, 0, 0)
    else:
        b.location = HIDE
    after = t - t_rel - TRAVEL
    pins_pose(after)
    return after


def throw_stuck(J, b, t, t0):
    """릴리스 때 볼이 손에서 안 떨어진다: 팔이 끝까지 딸려 올라가고 몸이 앞으로 쏠린 뒤 볼이 떨어진다.
    반환: 볼이 떨어진 뒤 지난 시간(음수면 아직)"""
    u = (t - t0) / TA
    if u < 0:
        reset(J, (LX, Y0, 0)); hold_pose(J); ball_at_chest(J, b)
        return -9
    approach(J, LX, min(u, 1.0))
    if u <= 1.0:
        b.location = hand_pos(J)
        return -9
    tl_ = t - (t0 + TA)
    k = ease_out(tl_ / 0.35)
    J["hips"].rotation_euler.x = R(-20 - 16 * k)
    J["root"].location.y += 0.22 * k
    J["root"].location.z = -0.03 - 0.03 * k
    drop = 0.35
    if tl_ < drop:
        J["shR"].rotation_euler.x = R(125 + 20 * k)
        b.location = hand_pos(J)
        return -9
    td = tl_ - drop
    kd = ease_out(drop / 0.35)
    J["shR"].rotation_euler.x = R(125 + 20 * kd)
    start = hand_pos(J)                       # 볼이 손에서 떨어지는 자리
    # 손을 감싸 쥠
    g = smooth(td / 0.35)
    a = R(145) * (1 - g) + R(-55) * g
    J["shR"].rotation_euler = (a, 0, R(-18) * g)
    if g > 0:
        J["shL"].rotation_euler = (R(-60) * g, R(-75) * (1 - g), R(-38) * g)
    J["hips"].rotation_euler.x = R(-36) * (1 - g) + R(-12) * g
    # 볼: 손 높이에서 떨어져 앞으로 천천히 굴러감
    z = max(BR, start.z - 4.9 * td * td)
    yy = start.y + 0.9 * td
    if z <= BR + 1e-3:
        tg = td - math.sqrt((start.z - BR) / 4.9)
        yy = start.y + 0.9 * td + 0.6 * tg
        z = BR + 0.05 * abs(math.sin(tg * 9)) * math.exp(-tg * 4)
    b.location = (start.x, yy, z)
    b.rotation_euler = (-(yy) / BR, 0, 0)
    return td


def lab_ceiling(on):
    for o in LAB_CEIL:
        o.hide_render = not on
    for o in LAB_CEIL_L:
        o.hide_render = not on


def macro_reset(M):
    M["root"].location = M["home"][0]
    M["piv"].location = M["home"][1]
    M["piv"].rotation_euler = (0, 0, 0)
    M["ball"].location = (0, 0, 0)
    M["pip"].rotation_euler = (0, 0, 0)
    M["mid"].location = (0, 0, 0)
    M["ring"].scale = (1, 1, 1)


def macro_mech(M, t, D_):
    """볼이 PIP 를 중심으로 꺾이며 가장자리가 가운데 마디뼈 손등 쪽을 친다 → 볼이 앞으로 빠져나가며 관절이 손바닥 쪽으로."""
    a1 = smooth((t - 0.30 * D_) / (0.18 * D_))          # 0~30도 함께 꺾임
    a2 = smooth((t - 0.52 * D_) / (0.22 * D_))          # 30~100도, 볼 빠져나감
    ang = 30 * a1 + 70 * a2
    M["pip"].rotation_euler = (R(-ang), 0, 0)
    M["piv"].rotation_euler = (R(-30 * a1 - 25 * a2), 0, 0)
    M["ball"].location = (0, 1.9 * a2, -0.7 * a2 * a2)
    M["mid"].location = (0, 0.0, -0.055 * a2)           # 손바닥 쪽으로 빠짐 (가운데 마디 local)
    M["ring"].scale = (0.001,) * 3
    bpy.context.view_layer.update()
    hit_t = 0.48 * D_
    pipw = M["pip"].matrix_world
    if t > hit_t - 0.05:
        f = max(0.0, 1 - (t - hit_t) / 1.2)
        FLASH.location = pipw @ Vector((0, 0.04, TH * 0.55))
        FLASH.scale = (1 + 1.2 * f,) * 3 if f > 0 else (0.001,) * 3
        AR_RED.location = pipw @ Vector((0, 0.05, TH * 0.55 + 0.22))
        AR_RED.rotation_euler = (0, 0, 0)
        AR_RED.scale = (ease_out((t - hit_t + 0.05) / 0.25),) * 3
    if t > 0.6 * D_:
        k = ease_out((t - 0.6 * D_) / 0.3)
        midw = M["mid"].matrix_world
        AR_BLUE.location = midw @ Vector((0, 0.08, -TH * 0.5 - 0.06))
        # 손바닥 쪽(가운데 마디의 -z) 을 가리킴
        q = M["mid"].matrix_world.to_quaternion()
        AR_BLUE.rotation_mode = "QUATERNION"
        AR_BLUE.rotation_quaternion = q
        AR_BLUE.scale = (k,) * 3


def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    for k, J in CH.items():
        J["root"].location = HIDE
        face(k, "happy" if k == "F" else "smile")
    for b in (BALL_K, BALL_E, BALL_A, BALL_B, SHOPBALL):
        b.location = HIDE
        b.rotation_euler = (0, 0, 0)
    for o in (FLASH, AR_RED, AR_BLUE, SPLINT, RING):
        o.location = HIDE
        o.scale = (1, 1, 1)
    for o in XR.values():
        o.hide_render = True
    lab_ceiling(True)
    SPOT.data.energy = 0
    pins_reset()
    macro_reset(M1)
    macro_reset(M2)
    cam.rotation_mode = "QUATERNION"
    cam.data.dof.use_dof = False
    K, E = CH["K"], CH["E"]

    if name == "hook":
        c, tc = cut(t, [2.55])
        td = throw_stuck(K, BALL_K, t, 0.15)
        face("K", "focus" if td < 0 else "wow")
        if c == 0:   # 뒤 바닥 광각: 투구하다 볼이 손에 걸려 딸려 감
            kk = smooth(tc / 2.55)
            look2((LX + 0.55, -5.15 + 0.5 * kk, 0.32), (LX, 0.5, 0.9 + 0.3 * kk), 18, roll=-8 + 4 * kk)
        else:        # 앞 망원 심도: 손을 감싸 쥔 루키, 뒤로 볼이 굴러감
            face("K", "nervous" if tc > 0.6 else "wow")
            look2((LX + 0.6, 3.4, 0.7), (LX - 0.1, -0.4, 0.85), 32, roll=6 + whip(tc, 16), focus=3.9, fstop=2.8)
    elif name == "case":
        c, tc = cut(t, [dur * 0.42])
        if c == 0:   # 친구들과: 높은 비스듬한 광각
            reset(K, (LX, Y0 + 0.2, 0), R(30)); hold_pose(K); ball_at_chest(K, BALL_K)
            K["root"].location.z += 0.02 * abs(math.sin(t * 3))
            reset(E, (LX + 1.35, -4.9, 0), R(-20)); face("E", "happy")
            E["shL"].rotation_euler = (0, R(-150), 0); E["shR"].rotation_euler = (0, R(150), 0)
            F_ = CH["F"]
            reset(F_, (LX - 1.3, -5.1, 0), R(15))
            F_["shR"].rotation_euler = (R(-150) * abs(math.sin(t * 2.2)), 0, 0)
            face("K", "happy")
            u = smooth(tc / (dur * 0.42))
            look2((LX - 2.9 + 0.5 * u, -8.9 + 0.4 * u, 2.7), (LX, -4.5, 0.75), 24, roll=-5)
        else:        # 슬로모션 다시 보기: 파울라인 옆, 손에 빨간 고리
            sd = dur - dur * 0.42
            tv = 0.0 + TA * 0.66 + (tc / sd) * (TA * 0.34 + 0.95)
            td = throw_stuck(K, BALL_K, tv, 0.0)
            face("K", "focus" if td < 0 else "wow")
            if td < 0:
                hp = hand_pos(K)
                RING.location = hp
                RING.rotation_euler = (R(90), 0, R(90))
                p = 1 + 0.25 * math.sin(tc * 9)
                RING.scale = (p, p, p)
            look2((LX - 2.5, -1.3, 0.9), (LX, -1.4, 0.95), 22, roll=-4, focus=2.5, fstop=2.8)
    elif name == "xray":
        XR["xr1"].hide_render = False
        Rs = CH["Rs"]
        reset(Rs, (LABX + 2.05, 5.2, 0), R(-25)); face("Rs", "focus")
        Rs["shR"].rotation_euler = (R(-20), R(95), 0)
        reset(K, (LABX - 0.9, 3.3, 0), R(-160)); face("K", "nervous"); grab_hand(K)
        c, tc = cut(t, [dur * 0.45])
        if c == 0:   # 연구실 화면으로 돌리 인
            u = ease_out(tc / (dur * 0.45))
            look2(lerpv((LABX + 1.8, -2.6, 1.0), (LABX + 0.8, 1.4, 1.55), u), (LABX + 0.2, 6.3, 1.6), 22,
                  roll=8 * (1 - u) + whip(tc, -14))
        else:        # 엑스레이 망원
            u = smooth(tc / (dur * 0.55))
            look2((LABX + 0.3, 2.3 - 0.25 * u, 1.72), (LABX + 0.3, 6.29, 1.72), 66 + 6 * u, roll=-2)
    elif name == "mech":
        M2["root"].location = HIDE
        M2["piv"].location = HIDE
        macro_mech(M1, t, dur)
        c, tc = cut(t, [dur * 0.42])
        pip = M1["home"][1]
        if c == 0:   # 확대 모형 옆 (단면)
            u = smooth(tc / (dur * 0.42))
            look2((STX - 2.3 + 0.2 * u, pip.y - 0.7 + 0.4 * u, MZ1 + 0.65 - 0.2 * u), (STX, pip.y + 0.35, MZ1 - 0.1), 30,
                  roll=-6 + 3 * u)
        else:        # 마디 접사 심도
            look2((STX - 1.6, pip.y - 0.7, MZ1 + 0.4), (STX, pip.y - 0.06, MZ1 - 0.18), 48, roll=5 + whip(tc, 14),
                  focus=1.75, fstop=3.2)
    elif name == "treat":
        c, tc = cut(t, [dur * 0.52])
        if c == 0:   # 나사로 고정한 엑스레이 + 부목 찬 루키
            XR["xr2"].hide_render = False
            reset(K, (LABX - 0.55, 4.0, 0), R(-170)); face("K", "smile")
            K["shR"].rotation_euler = (R(-100), 0, R(-10))
            bpy.context.view_layer.update()
            SPLINT.location = K["handR"].matrix_world.translation
            SPLINT.rotation_euler = K["shR"].matrix_world.to_euler()
            u = smooth(tc / (dur * 0.52))
            look2((LABX + 1.4 - 0.4 * u, 1.2, 1.25), (LABX + 0.1, 6.29, 1.55), 30, roll=-5 + whip(tc, 12))
        else:        # 1년 뒤: 다시 던져 스트라이크
            after = throw(K, BALL_K, tc, 0.05)
            face("K", "focus" if after < 0.2 else "happy")
            u = smooth(tc / (dur * 0.48))
            look2((LX + 0.7, -6.4 + 1.0 * u, 0.3 + 0.4 * u), (LX, 6.0 + 6 * u, 0.7), 22, roll=7 + whip(tc, -18))
    elif name == "cause":
        P = CH["P"]
        reset(P, (SHOPX + 2.25, 2.35, 0), 0); face("P", "focus")
        P["shR"].rotation_euler = (R(-80), 0, 0)
        bpy.context.view_layer.update()
        SHOPBALL.location = P["handR"].matrix_world.translation + Vector((0, -0.2, 0.12))
        SHOPBALL.rotation_euler = (R(-10), 0, R(10) + 0.25 * t)
        reset(K, (SHOPX + 1.6, 0.9, 0), R(156)); face("K", "nervous")
        reset(E, (SHOPX + 1.0, 1.5, 0), R(124)); face("E", "focus")
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 바닥 광각 기울임
            u = smooth(tc / (dur * 0.5))
            look2((SHOPX + 2.9 - 0.2 * u, -0.9, 0.45), (SHOPX + 1.9, 2.3, 1.1), 20, roll=9 + whip(tc, 18))
        else:        # 볼 구멍 접사 (초점이 구멍으로)
            sb = SHOPBALL.location
            look2((sb.x + 0.15, sb.y - 0.62, sb.z + 0.08), (sb.x, sb.y, sb.z + 0.02), 62, roll=4,
                  focus=0.52 + 0.12 * (1 - smooth(tc / 0.8)), fstop=2.0)
    elif name == "grip":
        c, tc = cut(t, [dur * 0.5])
        pip1 = M1["home"][1]
        k = 1 + 0.18 * math.sin(t * 7)
        M1["ring"].scale = (k, k, k)
        M2["ring"].scale = (k, k, k)
        if c == 0:   # 컨벤셔널: 가운데 마디까지 (윗 모형)
            M2["root"].location = HIDE; M2["piv"].location = HIDE
            u = smooth(tc / (dur * 0.5))
            look2((STX - 1.9, pip1.y - 0.9 + 0.3 * u, MZ1 + 0.45), (STX, pip1.y + 0.25, MZ1), 34, roll=4 - 3 * u)
        else:        # 두 모형 위아래: 컨벤셔널 / 핑거팁
            u = smooth(tc / (dur * 0.5))
            look2((STX - 3.3 - 0.3 * u, pip1.y - 0.9, (MZ1 + MZ2) / 2 + 0.2), (STX, pip1.y + 0.3, (MZ1 + MZ2) / 2 + 0.05), 30,
                  roll=whip(tc, -14))
    elif name == "limit":
        Rs = CH["Rs"]
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 천장 수직 부감: 힘판 위 한 사람
            lab_ceiling(False)
            SPOT.data.energy = 600
            reset(K, (LABX, 2.4, 0), math.pi + 0.3 * math.sin(t)); face("K", "smile")
            reset(Rs, (LABX + 2.6, 3.6, 0), R(-60))
            u = smooth(tc / (dur * 0.5))
            look2((LABX - 1.6 + 0.4 * u, -0.9, 5.4 - 0.6 * u), (LABX, 2.4, 0.6), 28, roll=-6 * u)
        else:        # 연구원 망원: 어깨 으쓱
            reset(Rs, (LABX + 1.0, 3.6, 0), R(-10)); face("Rs", "nervous")
            sh = 0.5 + 0.5 * math.sin(min(tc, 1.2) / 1.2 * math.pi)
            Rs["shL"].rotation_euler = (R(-30), R(-35) * sh, 0)
            Rs["shR"].rotation_euler = (R(-30), R(35) * sh, 0)
            Rs["head"].rotation_euler.y = R(10) * sh
            look2((LABX + 0.6, -1.6, 1.3), (LABX + 1.0, 3.6, 0.95), 70, roll=-3, focus=5.2, fstop=2.4)
    elif name == "tip":
        rx = -(30 * W.PITCH + 8) / 2 + 0.5        # 왼쪽 볼 거치대 x
        reset(E, (rx + 0.95, -4.4, 0), R(35))
        c, tc = cut(t, [dur * 0.48])
        if c == 0:   # 빨강 볼: 넣어 보니 안 빠짐 → 고개 저음
            face("E", "nervous" if tc > 0.9 else "focus")
            hold_pose(E)
            ball_at_chest(E, BALL_A, 0.4, 0.6)
            BALL_A.location.z += 0.03 * math.sin(tc * 14) * (tc > 0.6)
            E["head"].rotation_euler.z = R(20) * math.sin(tc * 8) * (tc > 0.9)
            u = smooth(tc / (dur * 0.48))
            look2((rx + 2.9, -6.6 + 0.4 * u, 1.35), (rx + 0.5, -4.3, 0.9), 32, roll=5)
        else:        # 초록 볼: 쏙 빠짐 → 웃음, 낮은 접사
            face("E", "happy")
            hold_pose(E)
            ball_at_chest(E, BALL_B, 0.4, 0.6 + 0.05 * abs(math.sin(tc * 5)) * math.exp(-tc))
            look2((rx + 1.85, -5.35, 0.4), (rx + 0.65, -4.35, 1.05), 24, roll=-10 + whip(tc, 20))
    elif name == "warn":
        # 소파에 앉아 오른손을 감싼 루키 + 걱정하는 앤볼
        reset(K, (LX + 0.25, -7.15, 0.2), math.pi); face("K", "nervous")
        K["legL"].rotation_euler.x = R(-80); K["legR"].rotation_euler.x = R(-80)
        grab_hand(K)
        reset(E, (LX + 1.25, -6.25, 0), R(-48)); face("E", "focus")
        E["shR"].rotation_euler = (R(-80), 0, R(-25) * (1 + 0.15 * math.sin(t * 4)))
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 망원 정면
            look2((LX + 0.2, -3.6, 1.15), (LX + 0.5, -7.0, 0.75), 50, roll=3, focus=3.5, fstop=2.4)
        else:        # 높은 부감
            look2((LX + 2.6, -4.6, 3.3), (LX + 0.5, -7.0, 0.55), 22, roll=8 + whip(tc, -16))
    else:  # summary: 앤볼이 볼을 들고 웃음, 크레인 다운
        reset(E, (LX, Y0 + 0.4, 0)); face("E", "happy"); hold_pose(E); ball_at_chest(E, BALL_E)
        k2 = smooth(t / 3.5)
        look2((LX + 0.9 - 0.3 * k2, -1.2 - 0.4 * k2, 2.6 - 1.4 * k2), (LX, Y0 + 0.4, 0.9), 24)


def parse(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def thumb():
    """썸네일 재료: bg.png(확대 모형: 마디가 꺾인 순간) + face.png(놀란 앤볼, 배경 투명)"""
    for k, J in CH.items():
        J["root"].location = HIDE
    M2["root"].location = HIDE; M2["piv"].location = HIDE
    D_ = 8.0
    macro_mech(M1, 0.62 * D_, D_)
    pip = M1["home"][1]
    look2((STX - 2.3, pip.y - 0.7, MZ1 + 0.55), (STX, pip.y + 0.35, MZ1 - 0.25), 34, roll=-5)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    bpy.ops.render.render(write_still=True)
    for o in (FLASH, AR_RED, AR_BLUE):
        o.location = HIDE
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
