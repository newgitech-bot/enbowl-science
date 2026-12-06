"""사람 모델 시안 10종 (2026-12-06). python concept_models.py OUT_DIR  → OUT_DIR/m01.png ... m10.png"""
import math, os, sys
import bpy, bmesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa
import detail as D  # noqa
from world import box, sphere, empty, mat, R, WHITE, ORANGE
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)

SKIN = (246, 214, 186); SHIRT = (46, 110, 200); PANTS = (52, 54, 64); HAIR = (34, 30, 30); SHOE = (240, 240, 236); SOLE = (220, 60, 50)
EYE = (24, 22, 26)


def cyl(loc, r, d, c, rot=(0, 0, 0), verts=24, flat=False, rough=0.5):
    o = D.cyl(loc, r, d, c, rot=rot, verts=verts, rough=rough)
    if flat:
        for p in o.data.polygons: p.use_smooth = False
    return o


def capsule(loc, r, h, c, rot=(0, 0, 0)):
    E = empty("cap", loc, rot=rot)
    cyl((0, 0, 0), r, h, c).parent = E
    sphere((0, 0, h / 2), r, c, 0.5, 0, P=E, seg=24); sphere((0, 0, -h / 2), r, c, 0.5, 0, P=E, seg=24)
    return E


def ico(loc, r, c, sub=1, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object; o.scale = scale
    o.data.materials.append(mat(c, 0.6)); return o


def eyes(x, y, z, dx=0.07, r=0.025, smile=True):
    for k in (-1, 1):
        sphere((x + dx * k, y, z), r, EYE, 0.3, 0, seg=16)
    if smile:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.04, minor_radius=0.008, location=(x, y + 0.005, z - 0.07), rotation=(R(90), 0, 0))
        t = bpy.context.object; t.data.materials.append(mat((150, 60, 60), 0.5))
        bm = bmesh.new(); bm.from_mesh(t.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.005], context="VERTS")   # 아래 반원만 (토러스 로컬 y = 월드 z)
        bm.to_mesh(t.data); bm.free()


def shoes(x, z=0.0, sole=SOLE, w=0.13, l=0.24):
    box((x, -0.03, z + 0.02), (w, l, 0.04), sole, 0.01); box((x, -0.02, z + 0.06), (w * 0.95, l * 0.92, 0.06), SHOE, 0.02)


# 1 치비 블록: 머리 아주 크고 몸 짧게
def m01():
    for k in (-1, 1):
        box((0.08 * k, 0, 0.17), (0.12, 0.13, 0.22), PANTS, 0.03); shoes(0.08 * k, 0, w=0.13, l=0.2)
    box((0, 0, 0.42), (0.34, 0.24, 0.3), SHIRT, 0.04)
    for k in (-1, 1):
        box((0.06 * k, -0.122, 0.55), (0.1, 0.02, 0.05), WHITE, 0.01, rot=(0, R(-22 * k), 0))
        box((0.21 * k, 0, 0.44), (0.09, 0.1, 0.24), SHIRT, 0.03); box((0.21 * k, 0, 0.29), (0.08, 0.09, 0.08), SKIN, 0.02)
    box((0, 0, 0.88), (0.62, 0.56, 0.6), SKIN, 0.06)
    box((0, 0.02, 1.2), (0.64, 0.58, 0.12), HAIR, 0.04); box((0, 0.25, 1.0), (0.64, 0.08, 0.4), HAIR, 0.03)
    box((0, -0.29, 1.12), (0.64, 0.04, 0.08), HAIR, 0.02)
    for k in (-1, 1):
        box((0.12 * k, -0.282, 0.86), (0.06, 0.012, 0.09), EYE, 0.01); box((0.2 * k, -0.282, 0.76), (0.08, 0.008, 0.04), (255, 160, 140), 0.01)
    box((0, -0.282, 0.7), (0.1, 0.01, 0.025), (150, 60, 60), 0.006)


# 2 8등신 블록: 사람 비율, 각진 블록
def m02():
    for k in (-1, 1):
        box((0.09 * k, 0, 0.43), (0.13, 0.14, 0.8), PANTS, 0.02); shoes(0.09 * k, 0, w=0.12, l=0.26)
    box((0, 0, 1.08), (0.38, 0.2, 0.52), SHIRT, 0.02)
    box((0, 0, 0.85), (0.385, 0.205, 0.05), (36, 34, 36), 0.01)
    for k in (-1, 1):
        box((0.06 * k, -0.102, 1.33), (0.1, 0.02, 0.05), WHITE, 0.01, rot=(0, R(-22 * k), 0))
        box((0.24 * k, 0, 1.18), (0.1, 0.11, 0.3), SHIRT, 0.02); box((0.24 * k, 0, 0.88), (0.08, 0.09, 0.32), SKIN, 0.02)
    box((0, 0, 1.38), (0.09, 0.09, 0.08), SKIN, 0.01)
    box((0, 0, 1.53), (0.2, 0.22, 0.24), SKIN, 0.03)
    box((0, 0.02, 1.66), (0.21, 0.23, 0.05), HAIR, 0.015); box((0, 0.1, 1.56), (0.21, 0.05, 0.2), HAIR, 0.01)
    for k in (-1, 1):
        box((0.05 * k, -0.112, 1.55), (0.025, 0.01, 0.035), EYE, 0.005)
    box((0, -0.112, 1.48), (0.05, 0.01, 0.012), (150, 60, 60), 0.003)


# 3 콩 캐릭터: 캡슐 하나가 몸통+머리, 짧은 팔다리
def m03():
    for k in (-1, 1):
        capsule((0.12 * k, 0, 0.16), 0.07, 0.14, PANTS); shoes(0.12 * k, 0, w=0.14, l=0.22)
    body = capsule((0, 0, 0.78), 0.3, 0.6, SHIRT)
    sphere((0, -0.02, 1.02), 0.27, SKIN, 0.5, 0, seg=32).scale = (1, 0.9, 0.62)                   # 얼굴 창
    eyes(0, -0.3, 1.06, 0.08, 0.035, True)
    for k in (-1, 1):
        capsule((0.34 * k, 0, 0.72), 0.06, 0.2, SHIRT, rot=(0, R(18 * k), 0))
        sphere((0.38 * k, 0, 0.58), 0.065, SKIN, 0.5, 0, seg=16)
    sphere((0, 0.02, 1.34), 0.18, HAIR, 0.6, 0, seg=24).scale = (1.5, 1.4, 0.6)


# 4 클레이 동글이: 둥근 머리·몸, 큰 눈
def m04():
    for k in (-1, 1):
        cyl((0.09 * k, 0, 0.2), 0.07, 0.32, PANTS); shoes(0.09 * k, 0, w=0.14, l=0.22)
    o = sphere((0, 0, 0.58), 0.25, SHIRT, 0.6, 0, seg=32); o.scale = (1, 0.8, 1.05)
    for k in (-1, 1):
        o = sphere((0.26 * k, 0, 0.6), 0.07, SHIRT, 0.6, 0, seg=16); o.scale = (1, 1, 2.1)
        sphere((0.28 * k, 0, 0.42), 0.06, SKIN, 0.6, 0, seg=16)
    sphere((0, 0, 1.08), 0.3, SKIN, 0.6, 0, seg=40)
    o = sphere((0, 0.04, 1.2), 0.31, HAIR, 0.6, 0, seg=32); o.scale = (1, 1, 0.7)
    for k in (-1, 1):
        sphere((0.1 * k, -0.27, 1.06), 0.05, WHITE, 0.3, 0, seg=20); sphere((0.1 * k, -0.31, 1.05), 0.03, EYE, 0.3, 0, seg=16)
        sphere((0.18 * k, -0.24, 0.98), 0.035, (255, 160, 140), 0.6, 0, seg=12).scale = (1.4, 0.4, 0.8)
    eyes(0, -0.29, 0.99, 0.0, 0.0001, True)


# 5 나무 페그 인형: 원통 몸 + 공 머리, 단순
def m05():
    cyl((0, 0, 0.3), 0.15, 0.6, PANTS, verts=40)
    cyl((0, 0, 0.78), 0.17, 0.4, SHIRT, verts=40)
    for k in (-1, 1):
        box((0.06 * k, -0.165, 0.97), (0.1, 0.02, 0.05), WHITE, 0.01, rot=(0, R(-22 * k), 0))
        cyl((0.22 * k, 0, 0.78), 0.05, 0.34, SHIRT, rot=(0, R(10 * k), 0)); sphere((0.25 * k, 0, 0.6), 0.055, SKIN, 0.5, 0, seg=16)
    sphere((0, 0, 1.2), 0.22, SKIN, 0.5, 0, seg=40)
    o = sphere((0, 0.03, 1.28), 0.225, HAIR, 0.5, 0, seg=32); o.scale = (1, 1, 0.72)
    eyes(0, -0.21, 1.2, 0.07, 0.025, True)
    box((0, -0.03, 0.02), (0.32, 0.3, 0.04), SOLE, 0.01)


# 6 마네킹: 구 관절, 매끈한 나무색
def m06():
    WD = (226, 196, 150)
    pts = {}
    for k in (-1, 1):
        cyl((0.09 * k, 0, 0.23), 0.045, 0.36, PANTS); sphere((0.09 * k, 0, 0.42), 0.055, PANTS, 0.5, 0, seg=16)
        cyl((0.09 * k, 0, 0.62), 0.06, 0.36, PANTS); shoes(0.09 * k, 0, w=0.11, l=0.24)
    sphere((0, 0, 0.84), 0.15, PANTS, 0.5, 0, seg=24).scale = (1.2, 0.8, 0.6)
    o = sphere((0, 0, 1.08), 0.2, SHIRT, 0.5, 0, seg=32); o.scale = (1.05, 0.65, 1.15)
    for k in (-1, 1):
        sphere((0.22 * k, 0, 1.24), 0.06, SHIRT, 0.5, 0, seg=16)
        cyl((0.24 * k, 0, 1.08), 0.04, 0.26, SHIRT); sphere((0.24 * k, 0, 0.94), 0.045, WD, 0.5, 0, seg=16)
        cyl((0.24 * k, 0, 0.8), 0.035, 0.24, WD); sphere((0.24 * k, 0, 0.65), 0.05, WD, 0.5, 0, seg=16)
    cyl((0, 0, 1.36), 0.04, 0.1, WD)
    o = sphere((0, 0, 1.52), 0.13, WD, 0.4, 0, seg=32); o.scale = (0.9, 1, 1.25)
    o = sphere((0, 0.02, 1.6), 0.125, HAIR, 0.5, 0, seg=24); o.scale = (0.95, 1.05, 0.8)


# 7 로우폴리 사람: 각진 삼각면
def m07():
    for k in (-1, 1):
        cyl((0.09 * k, 0, 0.42), 0.07, 0.78, PANTS, verts=6, flat=True); shoes(0.09 * k, 0, w=0.12, l=0.26)
    ico((0, 0, 1.08), 0.24, SHIRT, 1, (0.95, 0.6, 1.2))
    for k in (-1, 1):
        cyl((0.26 * k, 0, 1.05), 0.055, 0.56, SHIRT, rot=(0, R(8 * k), 0), verts=5, flat=True)
        ico((0.29 * k, 0, 0.74), 0.06, SKIN, 1)
    ico((0, 0, 1.52), 0.15, SKIN, 1, (0.9, 1, 1.15))
    ico((0, 0.03, 1.6), 0.155, HAIR, 1, (0.95, 1.05, 0.75))
    for k in (-1, 1):
        box((0.05 * k, -0.135, 1.53), (0.025, 0.01, 0.03), EYE, 0.003)


# 8 복셀 캐릭터: 작은 큐브를 쌓은 픽셀 3D
def m08():
    V = 0.08
    def vox(x0, y0, z0, nx, ny, nz, c):
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    box((x0 + (i + 0.5) * V, y0 + (j + 0.5) * V, z0 + (k + 0.5) * V), (V * 0.97, V * 0.97, V * 0.97), c, 0.006)
    for s in (-1, 1):
        x = -2 * V if s < 0 else 0
        vox(x, -V, 0, 2, 2, 1, SOLE); vox(x, -V, V, 2, 2, 5, PANTS)
    vox(-2 * V, -V, 6 * V, 4, 2, 5, SHIRT)
    vox(-3 * V, -V, 7 * V, 1, 2, 4, SHIRT); vox(2 * V, -V, 7 * V, 1, 2, 4, SHIRT)
    vox(-3 * V, -V, 6 * V, 1, 2, 1, SKIN); vox(2 * V, -V, 6 * V, 1, 2, 1, SKIN)
    vox(-2.5 * V, -1.5 * V, 11 * V, 5, 3, 4, SKIN); vox(-2.5 * V, -1.5 * V, 15 * V, 5, 3, 1, HAIR)
    for x in (-1.5 * V, 0.5 * V):
        box((x + V / 2, -1.5 * V - 0.005, 13.5 * V), (V * 0.9, 0.01, V * 0.9), EYE, 0.003)


# 9 볼링핀 사람: 핀 모양 몸통 (브랜드 캐릭터 느낌)
def m09():
    o = D.pin_hd(0, 0, s=3.4, name="pinbody")
    for k in (-1, 1):
        capsule((0.15 * k, 0, 0.42), 0.04, 0.14, (240, 240, 236), rot=(0, R(25 * k), 0))
        sphere((0.2 * k, -0.02, 0.32), 0.05, (240, 240, 236), 0.4, 0, seg=16)
        shoes(0.08 * k, -0.0, w=0.1, l=0.18)
    eyes(0, -0.09, 1.08, 0.04, 0.018, True)
    o = sphere((0, 0.0, 1.31), 0.07, HAIR, 0.5, 0, seg=16); o.scale = (1.3, 1.3, 0.5)


# 10 둥근 머리 + 블록 몸: 몸은 각지게, 머리만 동그랗게
def m10():
    for k in (-1, 1):
        box((0.09 * k, 0, 0.27), (0.14, 0.15, 0.46), PANTS, 0.03); shoes(0.09 * k, 0, w=0.14, l=0.24)
    box((0, 0, 0.74), (0.42, 0.24, 0.5), SHIRT, 0.05)
    box((0, 0, 0.51), (0.425, 0.245, 0.05), (36, 34, 36), 0.01)
    for k in (-1, 1):
        box((0.07 * k, -0.122, 0.97), (0.12, 0.02, 0.06), WHITE, 0.01, rot=(0, R(-22 * k), 0))
        box((0.27 * k, 0, 0.8), (0.11, 0.12, 0.26), SHIRT, 0.03); box((0.27 * k, 0, 0.58), (0.09, 0.1, 0.2), SKIN, 0.03)
    sphere((0, 0, 1.24), 0.25, SKIN, 0.5, 0, seg=40)
    o = sphere((0, 0.03, 1.34), 0.255, HAIR, 0.5, 0, seg=32); o.scale = (1, 1, 0.65)
    eyes(0, -0.245, 1.24, 0.08, 0.028, True)
    for k in (-1, 1):
        sphere((0.15 * k, -0.2, 1.16), 0.03, (255, 160, 140), 0.6, 0, seg=12).scale = (1.4, 0.4, 0.8)


MODELS = [m01, m02, m03, m04, m05, m06, m07, m08, m09, m10]
only = os.environ.get("ONLY")
for i, fn in enumerate(MODELS, 1):
    if only and str(i) not in only.split(","):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    W._m.clear()
    fn()
    box((0, 0.5, -0.05), (8, 8, 0.1), (206, 212, 222), 0)
    box((0, 2.2, 2), (8, 0.1, 5), (196, 204, 218), 0)
    W.lights_world(sun=0.9, sky=0.35)
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA"]:
        bpy.data.objects.remove(o)
    ld = bpy.data.lights.new("key", "AREA"); ld.size = 3; ld.energy = 260
    lo = bpy.data.objects.new("key", ld); lo.location = (-1.8, -3, 3.2); W.coll().objects.link(lo)
    lo.rotation_euler = (R(50), 0, R(-30))
    cam = W.camera(50)
    W.look(cam, (0.7, -3.1, 1.15), (0, 0, 0.8), 50)
    sc = W.setup_render(int(os.environ.get("RW", 480)), int(os.environ.get("RH", 640)), int(os.environ.get("SPP", 24)))
    sc.render.filepath = os.path.join(out, f"m{i:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("saved", i, flush=True)
