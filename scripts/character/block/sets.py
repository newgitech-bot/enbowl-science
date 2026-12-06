"""블록 월드 추가 장소(세트)와 등장인물(캐스트).

세트는 서로 멀리 떨어진 x 위치에 지어서, 한 장면 파일 안에서 샷마다 장소를 바꿀 수 있다.
  기존 볼링장   world.alley()            x≈0 (레인 30개, 폭 약 68m: x -34~34)
  프로샵        proshop(X=60)
  연구실        lab(X=90)
  트레이닝실    gym(X=120)
  코스믹 볼링장 cosmic(X=-70)
각 함수는 {"spots": {이름: (x, y, z)}, "cams": {이름: (위치, 바라볼 곳, 렌즈)}} 를 돌려준다.
캐릭터 정면은 -y. 방 안쪽 벽은 +y 쪽, 카메라는 보통 -y 쪽에서 본다.
"""
import math
import os
import random

import bpy

import world as W
from world import R, box, sphere, plane, mat, img_mat, empty, coll, srgb

ORANGE = W.ORANGE
SKIN = [(240, 238, 230), (238, 212, 186), (214, 176, 140), (172, 126, 92)]


# ---------------- 등장인물 ----------------
CAST = {
    # 이름: (셔츠, 머리, 바지, 피부, 소품들)
    "enbowl":     (ORANGE, "band", W.NAVY, SKIN[0], []),
    "coach":      ((40, 52, 96), "short", (40, 52, 96), SKIN[1], ["whistle", "stripe"]),
    "researcher": ((250, 250, 250), "bob", (70, 76, 96), SKIN[0], ["labcoat", "glasses"]),
    "physio":     ((90, 200, 180), "pony", (90, 200, 180), SKIN[2], ["badge"]),
    "proshop":    ((120, 124, 136), "short", (60, 56, 52), SKIN[3], ["apron", "glasses", "beard"]),
    "pro":        ((220, 40, 60), "spike", (30, 30, 36), SKIN[1], ["stripe", "wrist"]),
    "rookie":     ((255, 214, 60), "cap", W.NAVY, SKIN[0], []),
    "kid":        ((90, 200, 120), "bob", (60, 120, 200), SKIN[1], []),
    "veteran":    ((150, 120, 230), "gray", (70, 70, 80), SKIN[2], ["glasses"]),
}


def _hair(J, style):
    head = J["head"]; hz = J["hz"]
    if style == "short":
        box((0, 0.01, hz + 0.27), (0.645, 0.6, 0.1), (28, 26, 30), P=head)
        box((0, 0.3, hz + 0.12), (0.64, 0.04, 0.26), (28, 26, 30), P=head)
    elif style == "pony":
        box((0, 0.02, hz + 0.27), (0.65, 0.61, 0.12), (60, 36, 24), P=head)
        box((0, 0.34, hz + 0.1), (0.14, 0.12, 0.32), (60, 36, 24), P=head)
        box((0, 0.31, hz + 0.24), (0.1, 0.06, 0.05), (90, 200, 180), 0.01, P=head)
    elif style == "gray":
        box((0, 0.02, hz + 0.27), (0.645, 0.6, 0.08), (196, 196, 200), P=head)
        for k in (-1, 1):
            box((0.31 * k, 0.05, hz + 0.12), (0.05, 0.4, 0.22), (196, 196, 200), P=head)


def person(role, loc, rot_z=0.0, face="smile", scale=None):
    """역할별 캐릭터. 기본은 카메라(-y)를 보도록 회전."""
    shirt, hair, pants, skin, props = CAST[role]
    base_hair = hair if hair in ("band", "cap", "bob", "spike") else "none"
    sc = scale or (0.78 if role == "kid" else 1.0)
    J = W.character(loc, rot_z, face, shirt=shirt, hair=base_hair, pants=pants, scale=sc, skin=skin)
    _hair(J, hair)
    hips, head, hz = J["hips"], J["head"], J["hz"]
    fy = -0.297
    if "glasses" in props:
        for k in (-1, 1):
            box((0.12 * k, fy - 0.006, hz + 0.02), (0.16, 0.012, 0.13), (30, 30, 36), 0.006, P=J["face"])
            box((0.12 * k, fy - 0.011, hz + 0.02), (0.12, 0.004, 0.09), (200, 230, 255), 0.0, rough=0.1, P=J["face"])
        box((0, fy - 0.008, hz + 0.05), (0.06, 0.01, 0.02), (30, 30, 36), 0, P=J["face"])
    if "beard" in props:
        box((0, fy + 0.02, hz - 0.17), (0.5, 0.06, 0.2), (40, 30, 26), 0.02, P=head)
    if "labcoat" in props:
        for k in (-1, 1):
            box((0.17 * k, -0.02, 0.0), (0.2, 0.38, 0.36), (248, 248, 250), 0.02, P=hips)
        box((0, -0.18, 0.25), (0.04, 0.01, 0.42), (220, 224, 232), 0, P=hips)
        box((0.15, -0.18, 0.3), (0.1, 0.012, 0.08), (60, 130, 255), 0.01, P=hips)   # 펜
    if "apron" in props:
        box((0, -0.18, 0.12), (0.42, 0.02, 0.56), (120, 70, 40), 0.02, P=hips)
        box((0, -0.19, 0.08), (0.24, 0.01, 0.12), (150, 92, 56), 0.01, P=hips)
    if "whistle" in props:
        box((0, -0.18, 0.3), (0.2, 0.01, 0.02), (240, 240, 240), 0, P=hips, rot=(0, 0, 0))
        box((0, -0.19, 0.24), (0.06, 0.03, 0.04), (255, 214, 60), 0.01, P=hips)
    if "stripe" in props:
        for k in (-1, 1):
            box((0.25 * k, -0.005, 0.22), (0.02, 0.35, 0.46), (250, 250, 250), 0, P=hips)
    if "badge" in props:
        box((-0.13, -0.18, 0.33), (0.1, 0.012, 0.07), (250, 250, 250), 0.005, P=hips)
    if "wrist" in props:
        box((0, 0, -0.27), (0.14, 0.14, 0.05), (250, 250, 250), 0.01, P=J["shR"])
    J["role"] = role
    return J


def hold(J, obj, side="R", off=(0, -0.08, -0.06)):
    obj.parent = J["hand" + side]
    obj.location = off
    return obj


# ---------------- 텍스처 ----------------
def _font(w, s):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(W.ROOT, f"fonts/Pretendard-{w}.otf"), s)


def tex_sign(name, text, bg, fg=(255, 255, 255), w=800, h=240, size=120, slash=False):
    from PIL import Image, ImageDraw
    os.makedirs(W.TEX, exist_ok=True)
    path = os.path.join(W.TEX, name + ".png")
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    x = w // 2
    if slash:
        d.polygon([(60, h * 0.2), (100, h * 0.2), (70, h * 0.8), (30, h * 0.8)], fill=ORANGE if bg != ORANGE else (255, 255, 255))
    d.text((x, h // 2), text, font=_font("Black", size), fill=fg, anchor="mm")
    im.save(path); return path


def tex_chart(name, kind="line", seed=1):
    from PIL import Image, ImageDraw
    path = os.path.join(W.TEX, name + ".png")
    random.seed(seed)
    im = Image.new("RGB", (640, 400), (18, 26, 52)); d = ImageDraw.Draw(im)
    for gx in range(40, 640, 60): d.line([(gx, 40), (gx, 370)], fill=(36, 50, 90), width=1)
    for gy in range(40, 380, 55): d.line([(30, gy), (620, gy)], fill=(36, 50, 90), width=1)
    if kind == "line":
        for col, off in (((255, 114, 0), 0), ((90, 200, 255), 60)):
            pts = [(40 + i * 29, 300 - off - 120 * math.sin(i / 4 + off) * 0.5 - i * 4 + random.randint(-12, 12)) for i in range(21)]
            d.line(pts, fill=col, width=6)
    elif kind == "bars":
        for i in range(8):
            hh = random.randint(60, 300)
            d.rectangle((50 + i * 72, 370 - hh, 100 + i * 72, 370), fill=(60, 224, 122) if i != 5 else (255, 214, 60))
    else:  # 골격·동작 분석
        for i in range(6):
            x0 = 80 + i * 95; d.ellipse((x0 - 14, 80, x0 + 14, 108), outline=(255, 255, 255), width=4)
            d.line([(x0, 108), (x0 + (i - 2) * 6, 220), (x0 - 30 + i * 4, 330)], fill=(90, 200, 255), width=5)
            d.line([(x0, 140), (x0 + 40 - i * 10, 200)], fill=(255, 114, 0), width=5)
    d.rectangle((0, 0, 640, 30), fill=(255, 114, 0))
    im.save(path); return path


def tex_poster(name, title, sub, bg, fg=(32, 30, 58)):
    from PIL import Image, ImageDraw
    path = os.path.join(W.TEX, name + ".png")
    im = Image.new("RGB", (400, 560), bg); d = ImageDraw.Draw(im)
    d.text((200, 110), title, font=_font("Black", 64), fill=fg, anchor="mm")
    d.text((200, 180), sub, font=_font("Bold", 34), fill=fg, anchor="mm")
    # 단순 인체 그림 (근육 포스터)
    d.ellipse((165, 230, 235, 300), fill=(255, 200, 170))
    d.rectangle((150, 300, 250, 430), fill=(230, 90, 80))
    for k in (-1, 1):
        d.rectangle((200 + k * 75 - 18, 305, 200 + k * 75 + 18, 420), fill=(230, 90, 80))
        d.rectangle((200 + k * 28 - 20, 430, 200 + k * 28 + 20, 540), fill=(210, 70, 70))
    im.save(path); return path


def _wall_pic(path, loc, size, emit=0.15, facing=0.0):
    plane(loc, size, img_mat(path, emit), rot=(R(90), 0, facing))


def _room(X, Y0, Wd, Dp, floor, wall, ceil=(120, 122, 132), H=3.6, light=90, warm=(1, 0.96, 0.9)):
    """바닥·뒷벽·옆벽·천장 + 천장 조명. 뒷벽은 y=Y0+Dp."""
    F = 6.0   # 카메라 쪽으로 바닥·벽·천장을 더 늘려 화면 밖이 비지 않게
    box((X, Y0 + (Dp - F) / 2, -0.05), (Wd, Dp + F, 0.1), floor, 0.0, 0.6)
    box((X, Y0 + Dp + 0.1, H / 2), (Wd, 0.2, H), wall, 0.0, 0.8)
    for k in (-1, 1):
        box((X + k * Wd / 2, Y0 + (Dp - F) / 2, H / 2), (0.2, Dp + F, H), wall, 0.0, 0.8)
    box((X, Y0 + (Dp - F) / 2, H + 0.1), (Wd, Dp + F, 0.2), ceil, 0.0)
    for i in range(3):
        for j in range(2):
            ld = bpy.data.lights.new("rl", "AREA"); ld.size = 2.2; ld.energy = light; ld.color = warm
            o = bpy.data.objects.new("rl", ld); o.location = (X - Wd / 3 + i * Wd / 3, Y0 + Dp * (0.3 + 0.4 * j), H - 0.1)
            coll().objects.link(o)
            box(o.location[:2] + (H - 0.02,), (1.2, 0.5, 0.04), (255, 250, 236), 0, emit=1.0)


def _fill_light(loc, energy=250, size=4, color=(1, 0.97, 0.92)):
    ld = bpy.data.lights.new("fl", "AREA"); ld.size = size; ld.energy = energy; ld.color = color
    o = bpy.data.objects.new("fl", ld); o.location = loc; coll().objects.link(o)
    o.rotation_euler = (R(60), 0, 0)
    return o


# ---------------- 프로샵 ----------------
def proshop(X=60.0):
    Y0 = 0.0
    _room(X, Y0, 9, 6, (214, 206, 196), (60, 66, 100))
    sign = tex_sign("sign_proshop", "PRO SHOP", (32, 34, 52))
    plane((X, Y0 + 5.98, 3.0), (3.2, 0.96), img_mat(sign, 0.8), rot=(R(90), 0, 0))
    # 볼 진열 벽 (뒷벽)
    cols = [(255, 90, 90), (60, 130, 255), (255, 200, 60), (90, 200, 120), (180, 110, 240), (255, 140, 40), (40, 40, 48), (240, 240, 240)]
    random.seed(7)
    for r in range(4):
        z = 0.45 + r * 0.52
        box((X - 0.2, Y0 + 5.75, z - 0.19), (6.6, 0.45, 0.05), (200, 204, 214), 0.01)
        for c in range(15):
            sphere((X - 3.3 + c * 0.44, Y0 + 5.75, z), 0.19, random.choice(cols), 0.2, 0.7, seg=24)
    # 지공기 (왼쪽)
    dx = X - 2.3; dy = Y0 + 3.0
    box((dx, dy, 0.45), (1.1, 1.0, 0.9), (70, 74, 90), 0.03)
    box((dx, dy + 0.35, 1.45), (0.22, 0.22, 1.1), (150, 154, 168), 0.02)
    box((dx, dy - 0.05, 1.95), (0.8, 0.95, 0.4), ORANGE, 0.04)
    box((dx, dy - 0.25, 1.62), (0.12, 0.12, 0.3), (190, 194, 206), 0.01)
    box((dx, dy - 0.25, 1.4), (0.04, 0.04, 0.16), (230, 230, 236), 0.0, 0.2)
    sphere((dx, dy - 0.25, 1.12), 0.2, (60, 130, 255), 0.2, 0.7)
    box((dx, dy - 0.25, 0.92), (0.5, 0.36, 0.06), (150, 154, 168), 0.01)
    # 작업대 + 공구 + 모니터 (오른쪽)
    bx = X + 2.6; by = Y0 + 3.2
    box((bx, by, 0.85), (2.2, 0.8, 0.08), (170, 120, 80), 0.01)
    for k in (-1, 1):
        box((bx + k * 1.0, by, 0.42), (0.08, 0.7, 0.84), (90, 70, 50), 0)
    box((bx + 0.55, by + 0.25, 1.25), (0.8, 0.06, 0.5), (24, 26, 34), 0.02)
    plane((bx + 0.55, by + 0.215, 1.25), (0.72, 0.42), img_mat(tex_chart("chart_layout", "skeleton", 3), 1.2), rot=(R(90), 0, 0))
    for i, c in enumerate(((200, 50, 50), (60, 60, 70), (255, 200, 60))):
        box((bx - 0.7 + i * 0.25, by - 0.1, 0.93), (0.06, 0.32, 0.06), c, 0.01)
    sphere((bx - 0.2, by - 0.05, 1.07), 0.18, (255, 140, 40), 0.2, 0.7)
    # 계산대 + 포스
    box((X + 3.6, Y0 + 1.4, 0.5), (1.4, 0.6, 1.0), (230, 230, 236), 0.03)
    box((X + 3.6, Y0 + 1.09, 0.5), (1.4, 0.02, 0.2), ORANGE, 0)
    box((X + 3.9, Y0 + 1.4, 1.12), (0.4, 0.3, 0.24), (40, 42, 50), 0.02)
    _fill_light((X, Y0 - 3.5, 3.0))
    return {"spots": {"drill": (dx + 0.75, dy - 0.6, 0), "bench": (bx - 0.4, by - 0.75, 0), "counter": (X + 0.6, Y0 + 1.6, 0),
                      "wall": (X - 0.5, Y0 + 4.6, 0)},
            "cams": {"wide": ((X + 0.3, Y0 - 3.2, 1.5), (X, Y0 + 3.6, 1.1), 24),
                     "drill": ((dx + 2.0, dy - 2.6, 1.6), (dx + 0.3, dy, 1.2), 34),
                     "bench": ((bx - 0.4, by - 3.2, 1.6), (bx, by, 1.0), 34)}}


# ---------------- 연구실 ----------------
def lab(X=90.0):
    Y0 = 0.0
    _room(X, Y0, 10, 6.5, (236, 238, 244), (226, 232, 242), light=80, warm=(0.95, 0.98, 1.0))
    sign = tex_sign("sign_lab", "BOWLING SCIENCE LAB", (255, 255, 255), fg=(32, 34, 52), w=1400, size=96)
    plane((X, Y0 + 6.48, 3.05), (4.6, 0.8), img_mat(sign, 0.5), rot=(R(90), 0, 0))
    # 큰 화면 (그래프)
    box((X, Y0 + 6.42, 1.75), (3.4, 0.1, 1.9), (24, 26, 34), 0.03)
    plane((X, Y0 + 6.36, 1.75), (3.2, 1.75), img_mat(tex_chart("chart_big", "bars", 4), 1.4), rot=(R(90), 0, 0))
    # 책상 + 모니터 2대 (좌우)
    for k, kind in ((-1, "line"), (1, "skeleton")):
        dx = X + k * 3.4; dy = Y0 + 4.2
        box((dx, dy, 0.78), (2.0, 0.9, 0.06), (250, 250, 252), 0.01)
        for j in (-1, 1):
            box((dx + j * 0.9, dy, 0.38), (0.06, 0.8, 0.76), (180, 184, 196), 0)
        box((dx, dy + 0.2, 1.2), (1.0, 0.06, 0.62), (24, 26, 34), 0.02)
        plane((dx, dy + 0.165, 1.2), (0.92, 0.55), img_mat(tex_chart(f"chart_{kind}", kind, 5 + k), 1.3), rot=(R(90), 0, 0))
        box((dx, dy - 0.15, 0.82), (0.5, 0.18, 0.02), (60, 62, 70), 0)
    # 동작 분석 카메라 (삼각대)
    for i, (cx, cy) in enumerate(((-4.2, 1.0), (4.2, 1.0), (-2.4, 5.6), (2.4, 5.6))):
        x, y = X + cx, Y0 + cy
        box((x, y, 1.1), (0.04, 0.04, 2.2), (60, 62, 70), 0)
        box((x, y, 2.25), (0.24, 0.2, 0.16), (36, 38, 46), 0.02)
        box((x, y - 0.11, 2.25), (0.06, 0.02, 0.06), (255, 60, 60), 0, emit=6)
    # 힘판(포스플레이트) + 측정 구역
    box((X, Y0 + 2.4, 0.01), (1.6, 1.0, 0.04), (60, 130, 255), 0.01, 0.4)
    box((X, Y0 + 2.4, 0.03), (1.5, 0.9, 0.01), (90, 160, 255), 0.0, emit=0.4)
    for k in (-1, 1):
        box((X + k * 1.6, Y0 + 2.4, 0.01), (0.06, 1.8, 0.02), (255, 214, 60), 0)
    # 화이트보드
    wb = tex_poster("wb_formula", "F = ma", "RG · 회전 · 마찰", (250, 250, 250))
    _wall_pic(wb, (X - 3.4, Y0 + 6.45, 2.2), (1.6, 1.1), 0.1)
    _fill_light((X, Y0 - 3.5, 3.0), color=(0.95, 0.98, 1.0))
    return {"spots": {"plate": (X, Y0 + 2.4, 0), "deskL": (X - 3.4, Y0 + 3.4, 0), "deskR": (X + 3.4, Y0 + 3.4, 0),
                      "screen": (X + 1.6, Y0 + 5.2, 0)},
            "cams": {"wide": ((X, Y0 - 4.0, 1.8), (X, Y0 + 4.0, 1.2), 24),
                     "plate": ((X + 1.6, Y0 - 1.2, 1.5), (X, Y0 + 2.6, 0.8), 32),
                     "screen": ((X + 0.4, Y0 + 1.6, 1.4), (X, Y0 + 6.3, 1.6), 30)}}


# ---------------- 트레이닝실·치료실 ----------------
def gym(X=120.0):
    Y0 = 0.0
    _room(X, Y0, 10, 6.5, (88, 96, 120), (244, 236, 222), light=90)
    sign = tex_sign("sign_gym", "TRAINING ROOM", (90, 200, 180), fg=(255, 255, 255), w=1200, size=110)
    plane((X, Y0 + 6.48, 3.05), (3.8, 0.76), img_mat(sign, 0.5), rot=(R(90), 0, 0))
    # 매트
    for i, c in enumerate(((255, 114, 0), (90, 200, 180), (150, 120, 230))):
        box((X - 2.4 + i * 1.3, Y0 + 2.2, 0.03), (1.1, 2.0, 0.05), c, 0.02, 0.8)
    # 폼롤러·짐볼
    for i in range(3):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.6, location=(X - 2.4 + i * 0.3, Y0 + 3.6, 0.09), rotation=(0, R(90), 0))
        bpy.context.object.data.materials.append(mat(((60, 130, 255), (255, 90, 90), (60, 60, 70))[i], 0.6))
    sphere((X - 4.0, Y0 + 3.2, 0.33), 0.33, (90, 200, 180), 0.5, 0.2)
    # 덤벨 랙
    rx = X + 3.2; ry = Y0 + 5.6
    box((rx, ry, 0.5), (2.4, 0.5, 0.06), (60, 62, 70), 0.01)
    box((rx, ry, 0.9), (2.4, 0.5, 0.06), (60, 62, 70), 0.01)
    for k in (-1, 1):
        box((rx + k * 1.15, ry, 0.5), (0.08, 0.5, 1.0), (60, 62, 70), 0)
    for i in range(6):
        for z in (0.58, 0.98):
            box((rx - 0.95 + i * 0.38, ry, z), (0.26, 0.12, 0.12), (40, 40, 46), 0.03)
    # 치료 침대
    tx = X + 2.6; ty = Y0 + 2.2
    box((tx, ty, 0.62), (2.0, 0.8, 0.16), (90, 200, 180), 0.05)
    for a in (-1, 1):
        for b_ in (-1, 1):
            box((tx + a * 0.85, ty + b_ * 0.3, 0.27), (0.06, 0.06, 0.54), (180, 184, 196), 0)
    box((tx - 0.75, ty, 0.76), (0.4, 0.5, 0.1), (250, 250, 250), 0.04)
    # 근력 측정기 (등속성 장비)
    mx = X - 3.6; my = Y0 + 5.2
    box((mx, my, 0.45), (0.8, 0.8, 0.9), (70, 74, 90), 0.04)
    box((mx, my - 0.1, 1.0), (0.7, 0.5, 0.2), (30, 32, 40), 0.04)
    box((mx + 0.6, my - 0.1, 0.8), (0.5, 0.3, 0.9), (150, 154, 168), 0.03)
    box((mx + 0.6, my - 0.32, 1.1), (0.4, 0.02, 0.3), (24, 26, 34), 0.0)
    plane((mx + 0.6, my - 0.335, 1.1), (0.36, 0.26), img_mat(tex_chart("chart_gym", "bars", 9), 1.2), rot=(R(90), 0, 0))
    # 포스터 (근육)
    _wall_pic(tex_poster("poster_muscle", "STRONG", "엉덩이 · 허벅지", (255, 214, 60)), (X - 1.0, Y0 + 6.45, 1.9), (1.0, 1.4))
    _wall_pic(tex_poster("poster_stretch", "STRETCH", "어깨 · 손목", (90, 200, 180)), (X + 0.4, Y0 + 6.45, 1.9), (1.0, 1.4))
    _fill_light((X, Y0 - 3.5, 3.0))
    return {"spots": {"mat": (X - 1.1, Y0 + 2.2, 0), "bed": (X + 2.6, Y0 + 1.5, 0), "machine": (X - 3.6, Y0 + 4.4, 0),
                      "rack": (X + 3.2, Y0 + 4.8, 0)},
            "cams": {"wide": ((X, Y0 - 4.0, 1.8), (X, Y0 + 3.8, 1.0), 24),
                     "bed": ((X + 1.2, Y0 - 1.0, 1.5), (X + 2.6, Y0 + 2.0, 0.8), 32),
                     "machine": ((X - 1.6, Y0 + 1.6, 1.5), (X - 3.6, Y0 + 5.0, 0.9), 30)}}


# ---------------- 코스믹 볼링장 ----------------
def cosmic(X=-70.0, n=3):
    """어두운 볼링장 + 네온. 레인 방향 +y, 파울라인 y=0."""
    xs = [X + (i - n // 2) * W.PITCH for i in range(n)]
    Wd = n * W.PITCH + 6
    for i, x in enumerate(xs):
        W.lane(x, i)
        box((x, W.L - 0.5, 1.5), (W.PITCH - 0.1, 0.12, 0.75), [(255, 60, 200), (60, 200, 255), (160, 255, 80)][i % 3], 0.03, emit=4.0)
        box((x, W.L - 0.55, 1.05), (W.PITCH - 0.2, 0.3, 0.04), (180, 120, 255), 0, emit=3.0)
        box((x, W.L + 0.7, 0.55), (W.PITCH - 0.1, 0.1, 1.1), (16, 14, 30), 0)
        for k in (-1, 1):   # 거터 네온
            box((x + k * (W.LANE_W / 2 + 0.24), W.L / 2, 0.0), (0.03, W.L, 0.03), (60, 200, 255), 0, emit=8)
    for i in range(n + 1):
        x = X + (i - n // 2 - 0.5) * W.PITCH
        box((x, W.L / 2 - 1, 0.02), (W.PITCH - W.LANE_W - 0.48, W.L + 2, 0.08), (30, 28, 50), 0.02)
    box((X, W.L + 1.3, 3.5), (Wd, 0.2, 7), (14, 12, 28), 0)
    box((X, 6, 4.2), (Wd, 34, 0.2), (8, 8, 18), 0)
    random.seed(11)
    for _ in range(160):   # 천장 별
        c = random.choice([(255, 255, 255), (255, 120, 220), (120, 220, 255)])
        o = sphere((X + random.uniform(-Wd / 2, Wd / 2), random.uniform(-8, 18), 4.08), 0.025, c, seg=8)
        o.data.materials[0] = mat(c, 0.5, emit=6)
    for k in (-1, 1):
        box((X + k * Wd / 2, 4, 3.5), (0.2, 34, 7), (20, 16, 40), 0)
        for j, c in enumerate(((255, 60, 200), (60, 200, 255), (255, 214, 60))):
            box((X + k * (Wd / 2 - 0.12), 4, 1.2 + j * 0.8), (0.04, 30, 0.07), c, 0, emit=8)
    box((X, -6, -0.02), (Wd, 12, 0.04), (20, 18, 40), 0)
    W._neon("COSMIC", (X, -11.05, 2.6), 0.8)
    box((X, -11.2, 3.5), (Wd, 0.2, 7), (14, 12, 28), 0)
    for i, c in enumerate(((1.0, 0.3, 0.8), (0.3, 0.8, 1.0), (0.6, 1.0, 0.3))):
        ld = bpy.data.lights.new("cz", "SPOT"); ld.energy = 2500; ld.color = c; ld.spot_size = R(50)
        o = bpy.data.objects.new("cz", ld); o.location = (X - 3 + i * 3, -2.0, 3.8); o.rotation_euler = (R(30), 0, 0)
        coll().objects.link(o)
    return {"lanes": xs,
            "spots": {"approach": (xs[n // 2] + 0.18, -3.6, 0), "seat": (X, -6.5, 0)},
            "cams": {"wide": ((X + 0.6, -9.5, 2.4), (X, 6.0, 0.6), 24),
                     "bowler": ((xs[n // 2] + 0.8, -1.2, 1.5), (xs[n // 2] + 0.18, -3.6, 0.95), 30)}}
