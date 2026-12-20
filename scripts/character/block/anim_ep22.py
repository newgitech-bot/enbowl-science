"""EP.22 손가락이 공에서 안 빠질 때 (Fukui et al. 2009 사례 보고) 릴스 애니메이션 rev 2. 샷 타이밍은 timeline.json(초)을 따른다.
사용법: python anim_ep22.py TIMELINE.json OUT_DIR FRAMES   (FRAMES 예: 0,5,10 또는 0-100 또는 thumb)
환경변수: RW, RH (해상도), SPP (샘플 수)
rev 2 (2026-12-20 준서님: 캐릭터는 그대로, 배경·상황을 더 잘): 손가락이 따로 움직이는 손 + 구멍 뚫린 볼로 릴리스 접사,
  단면 모형은 연구실 홀로그램 테이블 위 반투명 볼, 엑스레이는 손뼈 모양으로 다시 그림(정상·다친 손가락 나란히),
  진료실 세트 추가, 친구들이 달려오는 반응, 프로샵 지공 장면, 볼링장 노출 낮춤·볼 리턴 등 앞쪽 소품. 레인 광택은 넣지 않음.
장소: 볼링장 world.alley() 기본(하얀 톤·레인 30개, 레인 x=0) · 진료실 clinic(X=180) · 연구실 sets.lab(90) · 프로샵 sets.proshop(60)
등장인물: 앤볼(enbowl) · 루키(rookie, 사례의 20살 남성 역) · 의사(researcher 역할: 흰 가운·안경) · 프로샵(proshop) · 친구 1명
샷: hook(뒤 바닥 광각 투구 → 릴리스 접사: 엄지·약지는 빠지고 가운뎃손가락만 걸림 → 앞에서: 손을 쥔 루키, 친구들이 달려옴)
    case(높은 비스듬한 광각: 친구들과 → 릴리스 접사 슬로모션, 마디가 꺾이고 빨간 빛)
    xray(진료실 판독기로 돌리 인 → 판독기 망원: 정상·다친 손가락 엑스레이)
    mech(연구실 홀로그램 테이블: 반투명 볼 속 손가락 옆 → 마디 접사, 구멍 가장자리가 닿는 곳 빨간 빛)
    treat(진료실: 나사 고정 엑스레이 + 부목 찬 루키 → 볼링장: 다시 던져 스트라이크)
    cause(프로샵 바닥 광각: 직원이 볼을 들어 보임 → 볼 구멍 접사)
    grip(홀로그램 테이블 위 두 모형: 컨벤셔널 가운데 마디까지 / 핑거팁 끝마디까지)
    limit(연구실 높은 부감: 힘판 위 한 사람 → 연구원 망원)
    tip(볼 거치대: 빨강 볼 안 빠짐 → 초록 볼 쏙 → 프로샵 지공기)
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
LABX, SHOPX, CLX = 90.0, 60.0, 180.0
LAB = S.lab(LABX)
SHOP = S.proshop(SHOPX)
LAB_CEIL = [o for o in bpy.data.objects if o.type == "MESH" and o.location.z > 3.3 and abs(o.location.x - LABX) < 7]
LAB_CEIL_L = [o for o in bpy.data.objects if o.type == "LIGHT" and o.location.z > 3.3 and abs(o.location.x - LABX) < 7]
LAB_L = {o: o.data.energy for o in bpy.data.objects if o.type == "LIGHT" and abs(o.location.x - LABX) < 7}
SKIN_K = S.CAST["rookie"][3]
SHIRT_K = S.CAST["rookie"][0]

# ---------------- 볼링장 앞쪽 소품 (흐림 처리용) ----------------
RET = D.ball_return((-1.0, -4.6, 0), 0.0)
for i, (x, y, c) in enumerate(((1.45, -6.25, (40, 52, 96)), (-1.5, -6.15, (150, 40, 60)))):   # 볼 가방
    W.box((x, y, 0.16), (0.5, 0.26, 0.3), c, 0.06)
    W.box((x, y, 0.36), (0.3, 0.03, 0.08), (30, 30, 36), 0.02)
for x, y in ((1.7, -6.0), (-1.2, -6.4)):                                                       # 벗어 둔 신발
    for k in (0, 1):
        W.box((x + 0.13 * k, y, 0.05), (0.11, 0.26, 0.09), (250, 250, 248), 0.03)
        W.box((x + 0.13 * k, y - 0.02, 0.1), (0.112, 0.2, 0.012), (230, 60, 60), 0.004)


# ---------------- 엑스레이 (코드로 그린 손뼈, 원문 그림 아님) ----------------
def xray_tex(name, injured=True, fixed=False):
    """두 칸: 위 정상 가운뎃손가락, 아래 다친(또는 고정한) 손가락. 글자 없음."""
    from PIL import Image, ImageDraw, ImageFilter
    path = os.path.join(W.TEX, name + ".png")
    Wd, Hd = 1000, 1600
    out = Image.new("RGB", (Wd, Hd), (6, 10, 22))

    def bone_poly(d, a, b, wb, ws, wh, fill):
        a, b = Vector((a[0], a[1])), Vector((b[0], b[1]))
        v = (b - a)
        n = Vector((-v.y, v.x)).normalized()
        pts = []
        for t, w in ((0.0, wb), (0.18, ws * 1.05), (0.5, ws), (0.82, ws * 1.05), (1.0, wh)):
            p = a + v * t
            pts.append(p + n * w / 2)
        for t, w in ((1.0, wh), (0.82, ws * 1.05), (0.5, ws), (0.18, ws * 1.05), (0.0, wb)):
            p = a + v * t
            pts.append(p - n * w / 2)
        d.polygon([(p.x, p.y) for p in pts], fill=fill)
        for p, w in ((a, wb), (b, wh)):
            d.ellipse((p.x - w / 2, p.y - w / 2, p.x + w / 2, p.y + w / 2), fill=fill)

    def chain(ox, oy, bent, screw=False):
        soft = Image.new("L", (Wd, Hd), 0); sd = ImageDraw.Draw(soft)
        bone = Image.new("L", (Wd, Hd), 0); bd = ImageDraw.Draw(bone)
        mc0, mc1 = (ox, oy + 8), (ox + 230, oy)
        p0, p1 = (ox + 252, oy), (ox + 430, oy)
        if bent:
            a = R(100)
            m0 = (p1[0] + 26, p1[1] + 44)                                   # 손바닥 쪽으로 빠진 가운데 마디뼈
            m1 = (m0[0] + 120 * math.cos(a), m0[1] + 120 * math.sin(a))
            a2 = R(120)
            d0 = (m1[0] + 18 * math.cos(a2), m1[1] + 18 * math.sin(a2))
            d1 = (d0[0] + 80 * math.cos(a2), d0[1] + 80 * math.sin(a2))
        else:
            m0, m1 = (p1[0] + 22, oy + 1), (p1[0] + 142, oy + 3)
            d0, d1 = (m1[0] + 18, m1[1] + 1), (m1[0] + 98, m1[1] + 4)
        for (a_, b_, w) in ((mc0, mc1, 150), (p0, p1, 112), (m0, m1, 100), (d0, d1, 90)):
            sd.line([a_, b_], fill=120, width=w)
            for p in (a_, b_):
                sd.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=120)
        bone_poly(bd, mc0, mc1, 66, 44, 60, 215)
        bone_poly(bd, p0, p1, 56, 36, 46, 235)
        bone_poly(bd, m0, m1, 46, 30, 38, 235)
        bone_poly(bd, d0, d1, 36, 24, 34, 235)
        return soft, bone, (p1, m0)

    panels = [(140, 420, False), (140, 1060, injured and not fixed)]
    for i, (ox, oy, bent) in enumerate(panels):
        soft, bone, (p1, m0) = chain(ox, oy, bent)
        soft = soft.filter(ImageFilter.GaussianBlur(22))
        glow = bone.filter(ImageFilter.GaussianBlur(10))
        tissue = Image.merge("RGB", [soft.point(lambda v: int(v * 0.45)), soft.point(lambda v: int(v * 0.62)), soft.point(lambda v: int(v * 0.9))])
        out = Image.composite(tissue, out, soft.point(lambda v: min(255, v * 2)))
        out = Image.composite(Image.new("RGB", (Wd, Hd), (80, 140, 220)), out, glow.point(lambda v: int(v * 0.35)))
        out = Image.composite(Image.new("RGB", (Wd, Hd), (214, 232, 250)), out, bone)
        d = ImageDraw.Draw(out)
        if i == 1 and bent:
            fx, fy = p1[0] + 8, p1[1] - 36                                   # 손등 쪽 뼈 조각
            d.polygon([(fx, fy), (fx + 40, fy - 6), (fx + 46, fy + 14), (fx + 6, fy + 20)], fill=(230, 242, 255))
            d.ellipse((fx - 50, fy - 60, fx + 96, fy + 64), outline=(255, 70, 70), width=10)
            cx, cy = p1
            d.arc((cx - 150, cy - 150, cx + 150, cy + 150), 0, 100, fill=(255, 214, 60), width=10)
            d.line([p1, (p1[0] + 200, p1[1])], fill=(255, 214, 60), width=6)
        if i == 1 and fixed:
            a, b = (p1[0] + 14, p1[1] - 52), (p1[0] + 64, p1[1] + 20)          # 나사 1개
            d.line([a, b], fill=(252, 252, 255), width=14)
            d.ellipse((a[0] - 16, a[1] - 16, a[0] + 16, a[1] + 16), fill=(252, 252, 255))
            for k in range(1, 6):
                px = a[0] + (b[0] - a[0]) * k / 6; py = a[1] + (b[1] - a[1]) * k / 6
                d.line([(px - 11, py + 8), (px + 11, py - 8)], fill=(150, 170, 200), width=4)
            d.ellipse((p1[0] - 60, p1[1] - 110, p1[0] + 130, p1[1] + 80), outline=(60, 224, 122), width=10)
    d = ImageDraw.Draw(out)
    d.line([(60, 800), (940, 800)], fill=(60, 80, 120), width=4)
    d.ellipse((40, 40, 84, 84), fill=(60, 224, 122))                          # 위: 정상 (초록 점)
    d.ellipse((40, 840, 84, 884), fill=(60, 224, 122) if fixed else (255, 70, 70))
    out.save(path)
    return path


# ---------------- 진료실 세트 ----------------
def clinic(X=CLX):
    Y0 = 0.0
    S._room(X, Y0, 8, 6, (226, 230, 234), (214, 236, 230), light=50, warm=(0.97, 1.0, 1.0))
    sign = S.tex_sign("sign_clinic", "CLINIC", (255, 255, 255), fg=(40, 120, 110), w=900, size=120)
    W.plane((X + 1.6, Y0 + 5.98, 3.05), (2.2, 0.6), W.img_mat(sign, 0.5), rot=(R(90), 0, 0))
    # 엑스레이 판독기 (뒷벽 왼쪽)
    W.box((X - 1.2, Y0 + 5.93, 1.6), (1.45, 0.1, 2.15), (60, 64, 76), 0.03)
    # 진찰 침대 (오른쪽)
    bx, by = X + 1.7, Y0 + 3.0
    W.box((bx, by, 0.3), (1.9, 0.75, 0.5), (250, 250, 252), 0.04)
    W.box((bx, by, 0.61), (1.9, 0.75, 0.12), (110, 200, 186), 0.05)
    W.box((bx, by, 0.675), (1.7, 0.5, 0.01), (252, 252, 252), 0.0)
    W.box((bx + 0.75, by, 0.73), (0.35, 0.55, 0.1), (252, 252, 252), 0.04)
    W.box((bx - 1.25, by - 0.2, 0.24), (0.36, 0.36, 0.04), (200, 204, 214), 0.02)        # 발판
    # 책상 + 모니터 + 의자 (왼쪽 앞)
    dx, dy = X - 2.7, Y0 + 2.6
    W.box((dx, dy, 0.76), (1.4, 0.7, 0.05), (236, 226, 210), 0.01)
    for a in (-1, 1):
        W.box((dx + a * 0.62, dy, 0.38), (0.05, 0.6, 0.76), (180, 184, 196), 0)
    W.box((dx, dy + 0.18, 1.12), (0.7, 0.05, 0.44), (24, 26, 34), 0.02)
    W.plane((dx, dy + 0.15, 1.12), (0.64, 0.38), W.img_mat(S.tex_chart("chart_clinic", "skeleton", 21), 1.2), rot=(R(90), 0, 0))
    W.box((dx + 0.1, dy - 0.6, 0.45), (0.5, 0.5, 0.08), (70, 150, 140), 0.04)
    W.box((dx + 0.1, dy - 0.82, 0.75), (0.5, 0.06, 0.55), (70, 150, 140), 0.04)
    # 약장 + 세면대 + 화분 + 포스터
    W.box((X + 3.3, Y0 + 5.55, 1.0), (1.0, 0.5, 2.0), (250, 250, 252), 0.03)
    for z in (0.7, 1.2, 1.7):
        W.box((X + 3.3, Y0 + 5.29, z), (0.9, 0.02, 0.02), (200, 210, 220), 0)
        for j in range(4):
            W.box((X + 2.98 + j * 0.2, Y0 + 5.42, z + 0.1), (0.1, 0.1, 0.18), [(255, 255, 255), (90, 160, 240), (255, 200, 60), (240, 110, 110)][j], 0.02)
    W.box((X + 0.2, Y0 + 5.75, 0.85), (0.7, 0.45, 0.12), (250, 250, 252), 0.04)
    W.box((X + 0.2, Y0 + 5.75, 0.4), (0.25, 0.25, 0.8), (230, 232, 238), 0.02)
    W.box((X - 3.5, Y0 + 5.4, 0.25), (0.45, 0.45, 0.5), (220, 120, 80), 0.03)
    for j, (ddx, dz) in enumerate(((0, 0.75), (0.15, 0.62), (-0.14, 0.66), (0, 0.95))):
        W.box((X - 3.5 + ddx, Y0 + 5.4, dz), (0.32, 0.32, 0.32), (70, 170, 90), 0.04, rot=(0, 0, R(j * 20)))
    S._wall_pic(S.tex_poster("poster_hand", "HAND", "손 · 손가락", (250, 240, 230)), (X + 1.6, Y0 + 5.97, 1.8), (0.8, 1.1))
    S._fill_light((X, Y0 - 3.5, 3.0), 120, color=(0.97, 1.0, 1.0))


clinic()
XR = {}
for k, (inj, fx) in (("xr1", (True, False)), ("xr2", (True, True))):
    XR[k] = W.plane((CLX - 1.2, 5.87, 1.6), (1.25, 2.0), W.img_mat(xray_tex(f"ep22_{k}", inj, fx), 1.5), rot=(R(90), 0, 0))
    XR[k].hide_render = True

# ---------------- 연구실 홀로그램 테이블 ----------------
TBX, TBY = LABX, 4.55
W.box((TBX, TBY, 0.42), (2.0, 1.0, 0.84), (240, 242, 248), 0.04)
W.box((TBX, TBY, 0.845), (2.02, 1.02, 0.02), (60, 200, 255), 0.005, emit=3.0)
W.box((TBX, TBY, 0.86), (1.8, 0.82, 0.01), (30, 60, 110), 0.0, emit=0.6)


# ---------------- 손가락이 따로 움직이는 손 + 구멍 뚫린 볼 ----------------
BALL_RR = 0.115
FING = {  # 이름: (x, z, (첫마디, 가운데 마디, 끝마디), 굵기)
    "index": (-0.034, 0.04, (0.042, 0.026, 0.021), 0.0165),
    "middle": (-0.0115, 0.04, (0.046, 0.029, 0.022), 0.0175),
    "ring": (0.0115, 0.04, (0.043, 0.027, 0.021), 0.0165),
    "pinky": (0.033, 0.04, (0.033, 0.020, 0.018), 0.014),
}


def ball_mat(rgb, swirl, alpha=1.0):
    m = bpy.data.materials.new("rigball"); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Distortion"].default_value = 2.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = W.srgb(rgb); ramp.color_ramp.elements[1].color = W.srgb(swirl)
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.62
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.2; bs.inputs["Coat Weight"].default_value = 0.6 if alpha >= 1 else 0.0
    if alpha < 1:
        bs.inputs["Alpha"].default_value = alpha
        bs.inputs["Emission Color"].default_value = W.srgb(swirl); bs.inputs["Emission Strength"].default_value = 0.12
    return m


def rig(name, deep="pip", scale=1.0, rgb=(40, 70, 160), swirl=(90, 150, 240), alpha=1.0, skin=SKIN_K, sleeve=SHIRT_K):
    """손 좌표: 손가락 +y, 손등 +z (손바닥은 아래). 가운뎃손가락·약지는 위쪽 구멍, 엄지는 아래 구멍.
    deep: 'pip' 이면 가운데 마디까지(컨벤셔널), 'dip' 이면 끝마디까지(핑거팁) 구멍에 들어간다."""
    root = W.empty(name, HIDE)
    root.rotation_mode = "XYZ"
    W.box((0, -0.045, 0.04), (0.085, 0.09, 0.028), skin, 0.008, P=root)                       # 손바닥
    W.box((0, -0.17, 0.035), (0.06, 0.17, 0.048), skin, 0.01, P=root)                          # 팔뚝
    if sleeve:
        W.box((0, -0.29, 0.04), (0.085, 0.1, 0.075), sleeve, 0.012, P=root)                    # 반팔 소매
    W.box((-0.006, -0.03, -0.012), (0.034, 0.05, 0.07), skin, 0.008, P=root)                   # 엄지 두덩
    J = {"root": root, "deep": deep}
    for f, (x, z, Ls, w) in FING.items():
        mcp = W.empty(f + "_mcp", (x, 0, z), root)
        W.box((0, Ls[0] / 2, 0), (w, Ls[0] - 0.003, w * 0.95), skin, 0.004, P=mcp)
        pip = W.empty(f + "_pip", (0, Ls[0], 0), mcp)
        mid = W.empty(f + "_mid", (0, 0, 0), pip)
        W.box((0, Ls[1] / 2, 0), (w * 0.97, Ls[1] - 0.003, w * 0.92), skin, 0.004, P=mid)
        dip = W.empty(f + "_dip", (0, Ls[1], 0), mid)
        W.box((0, Ls[2] / 2, 0), (w * 0.94, Ls[2] - 0.002, w * 0.88), skin, 0.005, P=dip)
        W.box((0, Ls[2] * 0.6, w * 0.45), (w * 0.66, Ls[2] * 0.5, 0.0015), (250, 214, 210), 0.0005, P=dip)
        W.box((0, Ls[0] - 0.002, w * 0.48), (w * 0.6, 0.0025, 0.001), (190, 170, 160), 0.0, P=mcp)   # 마디 주름
        J[f] = {"mcp": mcp, "pip": pip, "mid": mid, "dip": dip}
    for f in ("index", "pinky"):     # 구멍에 안 넣는 손가락은 말아 쥔다
        J[f]["mcp"].rotation_euler = (R(-70), 0, R(8 if f == "index" else -8))
        J[f]["pip"].rotation_euler = (R(-85), 0, 0)
        J[f]["dip"].rotation_euler = (R(-40), 0, 0)
    th = W.empty("thumb", (-0.004, 0.0, -0.045), root)
    W.box((0, 0.018, 0), (0.021, 0.036, 0.02), skin, 0.005, P=th)
    th2 = W.empty("thumb2", (0, 0.036, 0), th)
    W.box((0, 0.019, 0), (0.02, 0.038, 0.019), skin, 0.005, P=th2)
    W.box((0, 0.026, 0.0095), (0.013, 0.016, 0.0015), (250, 214, 210), 0.0005, P=th2)
    J["thumb"] = th
    # 볼: 가운뎃손가락 PIP 를 중심으로 도는 피벗 아래
    mx, mz, mL, _ = FING["middle"]
    hole_z = mz
    off = math.sqrt(BALL_RR ** 2 - mx ** 2 - hole_z ** 2)
    ins_y = mL[0] if deep == "pip" else mL[0] + mL[1]      # 구멍 입구 y
    yc = ins_y + off
    piv = W.empty(name + "_piv", (mx, mL[0], mz), root)
    bh = W.empty(name + "_ball", (0, 0, 0), piv)
    cen = W.empty(name + "_cen", (-mx, yc - mL[0], -mz), bh)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=BALL_RR, location=(0, 0, 0))
    b = bpy.context.object
    bpy.ops.object.shade_smooth()
    b.parent = cen
    b.data.materials.append(ball_mat(rgb, swirl, alpha))
    holes = [(mx, hole_z, 0.0105), (FING["ring"][0], hole_z, 0.0105), (-0.004, -0.045, 0.0125)]
    for hx, hz, hr in holes:
        ye = -math.sqrt(BALL_RR ** 2 - hx ** 2 - hz ** 2)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=hr, depth=0.09, location=(0, 0, 0), rotation=(R(90), 0, 0))
        c = bpy.context.object
        c.parent = cen
        c.location = (hx, ye + 0.035, hz)
        mod = b.modifiers.new("hole", "BOOLEAN"); mod.object = c; mod.operation = "DIFFERENCE"
        c.hide_render = True; c.hide_viewport = True
        if alpha >= 1:
            bpy.ops.mesh.primitive_torus_add(major_radius=hr, minor_radius=0.0014, location=(0, 0, 0), rotation=(R(90), 0, 0))
            t = bpy.context.object; t.parent = cen; t.location = (hx, ye + 0.001, hz)
            t.data.materials.append(W.mat((20, 20, 24), 0.4))
        else:   # 반투명 볼: 구멍 안쪽 벽을 옅게 보이게
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=hr + 0.0006, depth=0.07, location=(0, 0, 0), rotation=(R(90), 0, 0))
            t = bpy.context.object; t.parent = cen; t.location = (hx, ye + 0.035, hz)
            m = bpy.data.materials.new("holewall"); m.use_nodes = True
            bs = m.node_tree.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = W.srgb((255, 255, 255))
            bs.inputs["Alpha"].default_value = 0.22
            t.data.materials.append(m)
    # 강조 고리 (구멍 입구에 걸리는 마디)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0135, minor_radius=0.0016, location=(0, 0, 0), rotation=(R(90), 0, 0))
    ring = bpy.context.object
    ring.parent = J["middle"]["mcp"] if deep == "pip" else J["middle"]["mid"]
    ring.location = (0, mL[0], 0) if deep == "pip" else (0, mL[1], 0)
    ring.data.materials.append(W.mat(W.ORANGE if deep == "pip" else (120, 230, 140), 0.4, emit=5.0))
    ring.hide_render = True
    J.update({"piv": piv, "ball": bh, "hl": ring})
    root.scale = (scale,) * 3
    return J


def rig_pose(J, thumb_out=0.0, ring_out=0.0, flex=0.0, ball_off=0.0, slip=0.0, drop=False):
    """thumb_out·ring_out: 엄지·약지가 빠진 정도(0~1), flex: 가운뎃손가락 PIP 굽힘(도, 볼이 함께 돈다),
    ball_off: 볼이 손가락에서 빠져나간 정도(0~1), slip: 가운데 마디가 손바닥 쪽으로 빠진 정도(0~1)"""
    J["thumb"].location = (-0.004, -0.045 * thumb_out, -0.045 - 0.012 * thumb_out)
    rx, rz = FING["ring"][0], FING["ring"][1]
    J["ring"]["mcp"].location = (rx, -0.04 * ring_out, rz)
    J["ring"]["pip"].rotation_euler = (R(-50) * ring_out, 0, 0)
    J["ring"]["dip"].rotation_euler = (R(-30) * ring_out, 0, 0)
    J["middle"]["pip"].rotation_euler = (R(-flex), 0, 0)
    J["middle"]["mid"].location = (0, 0, -0.006 * slip)
    J["piv"].rotation_euler = (R(-min(flex, 45.0)), 0, 0)
    if drop:
        J["ball"].location = (0, 0.06 * ball_off, -0.35 * ball_off * ball_off)
        J["ball"].rotation_euler = (R(-50) * ball_off, 0, 0)
    else:
        J["ball"].location = (0, 0.07 * ball_off, 0)
        J["ball"].rotation_euler = (0, 0, 0)


def release_seq(J, u, drop=True):
    """릴리스 한 번: 0~1. 엄지 → 약지가 빠지고 가운뎃손가락만 걸려 마디가 꺾인 뒤 볼이 떨어진다.
    반환: 충격 강도(0~1, 빨간 빛)"""
    th = smooth((u - 0.12) / 0.16)
    rg = smooth((u - 0.26) / 0.16)
    fl = 100 * smooth((u - 0.42) / 0.26)
    off = smooth((u - 0.66) / 0.3)
    rig_pose(J, th, rg, fl, off, slip=smooth((u - 0.6) / 0.15), drop=drop)
    return max(0.0, 1 - abs(u - 0.58) / 0.12)


FLASH = W.sphere(HIDE, 1.0, (255, 60, 60), 0.4, 0.0, seg=24)
FLASH.data.materials[0] = W.mat((255, 60, 60), 0.4, emit=14.0)


def flash_at(J, k, size):
    """가운뎃손가락 가운데 마디뼈 손등 쪽(구멍 가장자리가 닿는 곳)에 빨간 빛"""
    if k <= 0.01:
        FLASH.location = HIDE
        return
    bpy.context.view_layer.update()
    w = FING["middle"][3]
    FLASH.location = J["middle"]["mid"].matrix_world @ Vector((0, 0.004, w * 0.55))
    FLASH.scale = (size * (0.5 + 0.8 * k),) * 3


REL = rig("rel", "pip", 1.0)                                       # 볼링장 릴리스 접사 (실제 크기)
MECH = rig("mech", "pip", 3.0, rgb=(60, 110, 220), swirl=(140, 190, 255), alpha=0.32, sleeve=None)
GP = rig("gpip", "pip", 2.4, rgb=(60, 110, 220), swirl=(140, 190, 255), alpha=0.32, sleeve=None)
GD = rig("gdip", "dip", 2.4, rgb=(220, 60, 80), swirl=(255, 150, 160), alpha=0.32, sleeve=None)
for J_ in (GP, GD):
    J_["hl"].hide_render = False
REL_AT = Vector((16.0, -0.9, 0.3))                                # 빈 레인(x=16) 파울라인 앞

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
BALL_A = W.ball((230, 70, 70), r=0.15, slash=None)
BALL_B = W.ball((90, 200, 120), r=0.15, slash=None)
SHOPBALL = D.ball_hd((200, 40, 50), swirl=(255, 130, 120), name="shopball")
SHOPBALL.scale = (1.5, 1.5, 1.5)
SPLINT = W.box(HIDE, (0.13, 0.13, 0.16), (250, 250, 250), 0.02)
# 지공기 드릴 날 + 깎인 조각
BIT = D.cyl(HIDE, 0.022, 0.22, (200, 204, 214), rough=0.2)
CHIPS = [W.box(HIDE, (0.025, 0.025, 0.012), (90, 150, 255), 0.004) for _ in range(10)]

W.lights_world()
for o in bpy.data.objects:          # 볼링장 노출 낮추기 (하얀 톤은 그대로)
    if o.type == "LIGHT" and o.data.type == "SUN":
        o.data.energy = 1.5
    elif o.type == "LIGHT" and o.name.startswith("a") and o.data.type == "AREA":
        o.data.energy *= 0.78
sc_world = bpy.context.scene.world
sc_world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.36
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



def run_pose(J, a, b, t, T, rz):
    """a→b 로 T초 동안 뛰어온다"""
    k = ease_out(t / T)
    reset(J, lerpv(a, b, k), rz)
    ph = t * 13
    amp = R(38) * (1 - smooth((t - T * 0.85) / (T * 0.3)))
    J["legL"].rotation_euler.x = amp * math.sin(ph)
    J["legR"].rotation_euler.x = -amp * math.sin(ph)
    J["shL"].rotation_euler.x = -amp * math.sin(ph) * 1.2
    J["shR"].rotation_euler.x = amp * math.sin(ph) * 1.2
    J["hips"].rotation_euler.x = R(-10) * (1 - k)
    J["root"].location.z = 0.04 * abs(math.sin(ph)) * (1 - k)


def place(J, loc, pitch=0.0):
    J["root"].location = loc
    J["root"].rotation_euler = (R(pitch), 0, 0)


def frame(f):
    name, f0, f1 = next(s for s in SHOTS if s[1] <= f < s[2]) if f < SHOTS[-1][2] else SHOTS[-1]
    t = (f - f0) / FPS
    dur = (f1 - f0) / FPS
    for k, J in CH.items():
        J["root"].location = HIDE
        face(k, "happy" if k == "F" else "smile")
    for b in (BALL_K, BALL_E, BALL_A, BALL_B, SHOPBALL, BIT, SPLINT):
        b.location = HIDE
        b.rotation_euler = (0, 0, 0)
    for o in CHIPS:
        o.location = HIDE
    for J in (REL, MECH, GP, GD):
        J["root"].location = HIDE
        rig_pose(J)
    FLASH.location = HIDE
    for o in XR.values():
        o.hide_render = True
    lab_ceiling(True)
    for o, e in LAB_L.items():
        o.data.energy = e * (0.22 if name in ("mech", "grip") else 1.0)
    SPOT.data.energy = 0
    pins_reset()
    cam.rotation_mode = "QUATERNION"
    cam.data.dof.use_dof = False
    K, E, F_ = CH["K"], CH["E"], CH["F"]

    if name == "hook":
        c, tc = cut(t, [1.95, 3.15])
        td = throw_stuck(K, BALL_K, t, 0.15)
        face("K", "focus" if td < 0 else "wow")
        if c == 0:   # 뒤 바닥 광각: 투구
            kk = smooth(tc / 1.95)
            look2((LX + 0.55, -5.15 + 0.5 * kk, 0.32), (LX, 0.5, 0.9 + 0.3 * kk), 18, roll=-8 + 4 * kk)
        elif c == 1:  # 릴리스 접사: 엄지·약지는 빠지고 가운뎃손가락만 걸림
            u = 0.05 + 0.9 * tc / 1.2
            place(REL, REL_AT + Vector((0, 0.12 * u, 0.02 * u)), 4 * u)
            k = release_seq(REL, u)
            flash_at(REL, k, 0.012)
            a = REL["root"].location
            look2((a.x - 0.46, a.y - 0.2, a.z + 0.13), (a.x, a.y + 0.05, a.z + 0.02), 42, roll=-5 + whip(tc, 14),
                  focus=0.53, fstop=4.0)
        else:        # 앞에서: 손을 감싸 쥔 루키, 친구들이 달려옴
            face("K", "nervous" if tc > 0.5 else "wow")
            run_pose(E, (LX + 1.4, -3.9, 0), (LX + 0.75, -1.95, 0), tc, 1.4, math.pi + R(15)); face("E", "wow")
            run_pose(F_, (LX - 1.9, -3.2, 0), (LX - 0.85, -2.2, 0), tc + 0.15, 1.4, math.pi - R(15)); face("F", "nervous")
            look2((LX + 0.6, 3.4, 0.75), (LX - 0.1, -0.9, 0.9), 30, roll=6 + whip(tc, 16), focus=4.2, fstop=4.0)
    elif name == "case":
        c, tc = cut(t, [dur * 0.4])
        if c == 0:   # 친구들과: 높은 비스듬한 광각
            reset(K, (LX, Y0 + 0.2, 0), R(30)); hold_pose(K); ball_at_chest(K, BALL_K)
            K["root"].location.z += 0.02 * abs(math.sin(t * 3))
            reset(E, (LX - 2.0, -5.0, 0), R(-20)); face("E", "happy")
            E["shL"].rotation_euler = (0, R(-150), 0); E["shR"].rotation_euler = (0, R(150), 0)
            reset(F_, (LX - 2.7, -5.6, 0), R(15))
            F_["shR"].rotation_euler = (R(-150) * abs(math.sin(t * 2.2)), 0, 0)
            face("K", "happy")
            u = smooth(tc / (dur * 0.4))
            look2((LX - 3.4 + 0.5 * u, -9.2 + 0.4 * u, 2.8), (LX - 1.1, -4.7, 0.75), 24, roll=-5)
        else:        # 릴리스 접사 슬로모션
            sd = dur * 0.6
            u = 0.02 + 0.98 * smooth(tc / sd) * 0.6 + 0.98 * 0.4 * (tc / sd)
            u = min(1.0, u)
            place(REL, REL_AT + Vector((0, 0.08 * u, 0.015 * u)), 3 * u)
            k = release_seq(REL, u)
            flash_at(REL, k, 0.012)
            a = REL["root"].location
            v = tc / sd
            look2((a.x - 0.42 + 0.06 * v, a.y - 0.22 + 0.08 * v, a.z + 0.12), (a.x, a.y + 0.05 + 0.02 * v, a.z + 0.0), 48,
                  roll=-6 + 4 * v, focus=0.49, fstop=4.0)
    elif name == "xray":
        XR["xr1"].hide_render = False
        Rs = CH["Rs"]
        reset(Rs, (CLX + 0.2, 5.1, 0), R(-25)); face("Rs", "focus")
        Rs["shR"].rotation_euler = (R(-20), R(95), 0)
        reset(K, (CLX + 1.5, 2.95, 0.43), R(-25)); face("K", "nervous"); grab_hand(K)
        K["legL"].rotation_euler.x = R(-80); K["legR"].rotation_euler.x = R(-80)
        c, tc = cut(t, [dur * 0.45])
        if c == 0:   # 진료실 판독기로 돌리 인
            u = ease_out(tc / (dur * 0.45))
            look2(lerpv((CLX + 1.4, -2.2, 1.15), (CLX + 0.3, 1.0, 1.5), u), (CLX - 0.6, 5.87, 1.45), 22,
                  roll=8 * (1 - u) + whip(tc, -14))
        else:        # 판독기 망원: 정상(왼쪽) · 다친 손가락(오른쪽)
            u = smooth(tc / (dur * 0.55))
            look2((CLX - 1.2, 2.9 - 0.2 * u, 1.6), (CLX - 1.2, 5.87, 1.6), 47 + 3 * u, roll=-2)
    elif name == "mech":
        Rs = CH["Rs"]
        reset(Rs, (TBX + 1.9, TBY - 0.2, 0), R(-55)); face("Rs", "focus")
        Rs["shR"].rotation_euler = (R(-70), R(20), 0)
        place(MECH, Vector((TBX, TBY - 0.32, 1.42)))
        u = t / dur
        k = release_seq(MECH, u, drop=False)
        flash_at(MECH, k, 0.035)
        c, tc = cut(t, [dur * 0.42])
        if c == 0:   # 홀로그램 테이블 옆
            v = smooth(tc / (dur * 0.42))
            look2((TBX - 1.9 + 0.2 * v, TBY - 0.45 + 0.1 * v, 1.78 - 0.08 * v), (TBX, TBY - 0.05, 1.42), 34, roll=-5 + 3 * v)
        else:        # 마디 접사
            bpy.context.view_layer.update()
            p = MECH["middle"]["pip"].matrix_world.translation
            look2((p.x - 0.72, p.y - 0.3, p.z + 0.22), (p.x, p.y + 0.06, p.z - 0.06), 50, roll=5 + whip(tc, 14),
                  focus=0.8, fstop=3.2)
    elif name == "treat":
        c, tc = cut(t, [dur * 0.52])
        if c == 0:   # 진료실: 나사 고정 엑스레이 + 부목 찬 루키
            XR["xr2"].hide_render = False
            Rs = CH["Rs"]
            reset(Rs, (CLX + 0.2, 5.1, 0), R(-25)); face("Rs", "smile")
            Rs["head"].rotation_euler.x = R(8) * math.sin(tc * 5)
            reset(K, (CLX + 1.5, 2.95, 0.43), R(-35)); face("K", "smile")
            K["legL"].rotation_euler.x = R(-80); K["legR"].rotation_euler.x = R(-80)
            K["shR"].rotation_euler = (R(-100), 0, R(-10))
            bpy.context.view_layer.update()
            SPLINT.location = K["handR"].matrix_world.translation
            SPLINT.rotation_euler = K["shR"].matrix_world.to_euler()
            u = smooth(tc / (dur * 0.52))
            look2((CLX + 0.4 - 0.3 * u, 0.4, 1.3), (CLX - 0.1, 5.4, 1.35), 24, roll=-4 + whip(tc, 12))
        else:        # 1년 뒤: 다시 던져 스트라이크
            after = throw(K, BALL_K, tc, 0.05)
            face("K", "focus" if after < 0.2 else "happy")
            u = smooth(tc / (dur * 0.48))
            look2((LX + 0.7, -5.1 + 0.6 * u, 0.3 + 0.4 * u), (LX, 6.0 + 6 * u, 0.7), 22, roll=7 + whip(tc, -18))
    elif name == "cause":
        P = CH["P"]
        reset(P, (SHOPX + 2.25, 2.35, 0), 0); face("P", "focus")
        P["shR"].rotation_euler = (R(-80), 0, 0)
        bpy.context.view_layer.update()
        SHOPBALL.location = P["handR"].matrix_world.translation + Vector((0, -0.2, 0.12))
        SHOPBALL.rotation_euler = (R(-10), 0, R(10) + 0.25 * t)
        reset(K, (SHOPX + 1.2, 1.35, 0), R(135)); face("K", "nervous")
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 바닥 광각: 직원이 볼을 들어 보임
            u = smooth(tc / (dur * 0.5))
            look2((SHOPX + 2.3 + 0.1 * u, 0.2, 0.4), (SHOPX + 2.0, 2.3, 1.25), 20, roll=-8 + whip(tc, -18))
        else:        # 볼 구멍 접사
            sb = SHOPBALL.location
            look2((sb.x + 0.15, sb.y - 0.62, sb.z + 0.08), (sb.x, sb.y, sb.z + 0.02), 62, roll=4,
                  focus=0.52 + 0.12 * (1 - smooth(tc / 0.8)), fstop=2.0)
    elif name == "grip":
        place(GP, Vector((TBX - 0.5, TBY - 0.3, 1.3)))
        place(GD, Vector((TBX + 0.5, TBY - 0.3, 1.3)))
        kk = 1 + 0.25 * math.sin(t * 7)
        GP["hl"].scale = (kk,) * 3
        GD["hl"].scale = (kk,) * 3
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 컨벤셔널: 가운데 마디까지
            u = smooth(tc / (dur * 0.5))
            look2((TBX - 0.5 - 1.25, TBY - 0.5 + 0.15 * u, 1.48), (TBX - 0.5, TBY - 0.12, 1.33), 40, roll=4 - 3 * u)
        else:        # 두 모형: 왼쪽 컨벤셔널 · 오른쪽 핑거팁
            u = smooth(tc / (dur * 0.5))
            look2((TBX - 0.1, TBY - 1.85 + 0.15 * u, 2.25), (TBX, TBY + 0.05, 1.3), 30, roll=whip(tc, -14))
    elif name == "limit":
        Rs = CH["Rs"]
        c, tc = cut(t, [dur * 0.5])
        if c == 0:   # 높은 부감: 힘판 위 한 사람
            lab_ceiling(False)
            SPOT.data.energy = 600
            reset(K, (LABX, 2.4, 0), math.pi + 0.3 * math.sin(t)); face("K", "smile")
            reset(Rs, (LABX + 2.6, 3.6, 0), R(-60))
            u = smooth(tc / (dur * 0.5))
            look2((LABX - 1.6 + 0.4 * u, -0.9, 5.4 - 0.6 * u), (LABX, 2.4, 0.6), 28, roll=-6 * u)
        else:        # 연구원 망원: 어깨 으쓱
            reset(Rs, (LABX + 1.0, 3.2, 0), R(-10)); face("Rs", "nervous")
            sh = 0.5 + 0.5 * math.sin(min(tc, 1.2) / 1.2 * math.pi)
            Rs["shL"].rotation_euler = (R(-30), R(-35) * sh, 0)
            Rs["shR"].rotation_euler = (R(-30), R(35) * sh, 0)
            Rs["head"].rotation_euler.y = R(10) * sh
            look2((LABX + 0.6, -1.6, 1.3), (LABX + 1.0, 3.2, 0.95), 70, roll=-3, focus=4.8, fstop=2.4)
    elif name == "tip":
        rx = -(30 * W.PITCH + 8) / 2 + 0.5
        c, tc = cut(t, [dur * 0.3, dur * 0.55])
        if c == 0:   # 빨강 볼: 안 빠짐 → 고개 저음
            reset(E, (rx + 0.95, -4.4, 0), R(35))
            face("E", "nervous" if tc > 0.7 else "focus")
            hold_pose(E)
            ball_at_chest(E, BALL_A, 0.4, 0.6)
            BALL_A.location.z += 0.03 * math.sin(tc * 14) * (tc > 0.5)
            E["head"].rotation_euler.z = R(20) * math.sin(tc * 8) * (tc > 0.7)
            look2((rx + 2.9, -6.6, 1.35), (rx + 0.5, -4.3, 0.9), 32, roll=5)
        elif c == 1:  # 초록 볼: 쏙 → 웃음
            reset(E, (rx + 0.95, -4.4, 0), R(35))
            face("E", "happy")
            hold_pose(E)
            ball_at_chest(E, BALL_B, 0.4, 0.6 + 0.05 * abs(math.sin(tc * 5)) * math.exp(-tc))
            look2((rx + 1.85, -5.35, 0.4), (rx + 0.65, -4.35, 1.05), 24, roll=-10 + whip(tc, 20))
        else:        # 프로샵 지공기: 내 손에 맞게 지공
            dx, dy = SHOPX - 2.3, 3.0
            P = CH["P"]
            reset(P, (dx + 0.8, dy - 0.1, 0), R(-70)); face("P", "focus")
            P["shR"].rotation_euler = (R(-70) + R(15) * math.sin(tc * 3), 0, 0)
            reset(E, (dx + 1.55, dy - 1.35, 0), R(-131)); face("E", "happy")
            k = smooth((tc - 0.2) / 1.0)
            BIT.location = (dx, dy - 0.25, 1.5 - 0.12 * k)
            BIT.rotation_euler = (0, 0, tc * 40)
            for i, o in enumerate(CHIPS):
                s_ = ((tc * 1.7 + i * 0.13) % 1.0)
                if k < 0.6:
                    continue
                ang = i * 2.39
                o.location = (dx + 0.25 * s_ * math.cos(ang), dy - 0.25 + 0.25 * s_ * math.sin(ang), 1.32 + 0.12 * s_ - 0.5 * s_ * s_)
                o.rotation_euler = (s_ * 9, i, s_ * 7)
            u = smooth(tc / (dur * 0.45))
            look2((dx + 0.5 - 0.1 * u, dy - 2.2 + 0.15 * u, 1.7), (dx + 0.4, dy - 0.3, 1.2), 26, roll=5)
    elif name == "warn":
        reset(K, (LX + 0.25, -7.15, 0.2), math.pi); face("K", "nervous")
        K["legL"].rotation_euler.x = R(-80); K["legR"].rotation_euler.x = R(-80)
        grab_hand(K)
        reset(E, (LX + 1.25, -6.25, 0), R(-48)); face("E", "focus")
        E["shR"].rotation_euler = (R(-80), 0, R(-25) * (1 + 0.15 * math.sin(t * 4)))
        c, tc = cut(t, [dur * 0.5])
        if c == 0:
            look2((LX + 0.2, -3.6, 1.15), (LX + 0.5, -7.0, 0.75), 50, roll=3, focus=3.5, fstop=2.4)
        else:
            look2((LX + 2.6, -4.6, 3.3), (LX + 0.5, -7.0, 0.55), 22, roll=8 + whip(tc, -16))
    else:  # summary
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
    """썸네일 재료: bg.png(릴리스 접사: 가운뎃손가락만 걸린 순간) + face.png(놀란 앤볼, 배경 투명)"""
    for k, J in CH.items():
        J["root"].location = HIDE
    u = 0.56
    place(REL, REL_AT + Vector((0, 0.08 * u, 0.015 * u)), 3 * u)
    k = release_seq(REL, u)
    flash_at(REL, k, 0.012)
    a = REL["root"].location
    look2((a.x - 0.42, a.y - 0.2, a.z + 0.12), (a.x, a.y + 0.05, a.z + 0.0), 44, roll=-6, focus=0.5, fstop=4.5)
    sc.render.filepath = os.path.join(OUT, "bg.png")
    bpy.ops.render.render(write_still=True)
    FLASH.location = HIDE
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
