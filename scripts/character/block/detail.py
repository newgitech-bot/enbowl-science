"""고디테일 모델 (2026-12-06 준서님: 사람·구조물을 더 신경 써서).
블록 스타일은 유지하되 손가락·옷 디테일·신발, 실제 생김새를 따른 볼 리턴기·핀·핀세터.
"""
import math

import bpy
from mathutils import Vector

import world as W
from world import R, box, sphere, empty, mat, ORANGE, WHITE, FACE, CHAR, NAVY

SKIN = (246, 214, 186)
SKIN_D = (226, 188, 160)


def cyl(loc, r, depth, rgb, rot=(0, 0, 0), P=None, verts=32, rough=0.5, bevel=0.0, m=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0))
    o = bpy.context.object
    o.location = loc
    o.rotation_euler = rot
    bpy.ops.object.shade_smooth()
    if bevel:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 2
    o.data.materials.append(m or mat(rgb, rough))
    if P:
        o.parent = P
    return o


def torus(loc, R_, r, rgb, rot=(0, 0, 0), P=None, rough=0.35):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=48, minor_segments=12, location=(0, 0, 0))
    o = bpy.context.object
    o.location = loc; o.rotation_euler = rot
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(rgb, rough))
    if P:
        o.parent = P
    return o


def smooth(o, level=2):
    m = o.modifiers.new("s", "SUBSURF"); m.levels = level; m.render_levels = level
    for p in o.data.polygons:
        p.use_smooth = True
    return o


# ---------------- 볼 (손가락 구멍 실제로 뚫음) ----------------
def ball_hd(rgb=(30, 60, 140), r=0.115, swirl=(90, 150, 240), name="ball"):
    """r 은 실제 볼 크기(지름 21.8cm). 구멍: 엄지 1, 중지·약지 2. 구멍 방향 -y."""
    E = empty(name)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=(0, 0, 0))
    b = bpy.context.object
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new(name + "_mat"); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Distortion"].default_value = 2.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = W.srgb(rgb); ramp.color_ramp.elements[1].color = W.srgb(swirl)
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.62
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.18; bs.inputs["Coat Weight"].default_value = 0.8
    b.data.materials.append(m)
    b.parent = E
    holes = [(-0.024, 0.05, 0.0105), (0.024, 0.05, 0.0105), (0.0, -0.045, 0.0125)]   # (x, z, 반지름)
    for hx, hz, hr in holes:
        d = Vector((hx, -math.sqrt(max(0, r * r - hx * hx - hz * hz)), hz))
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=hr, depth=0.12, location=d * 0.8)
        c = bpy.context.object
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        mod = b.modifiers.new("hole", "BOOLEAN"); mod.object = c; mod.operation = "DIFFERENCE"
        c.hide_render = True; c.hide_viewport = True; c.parent = E
        # 구멍 안쪽 어둡게 + 테두리
        torus(d * 0.995, hr, 0.0018, (20, 20, 24), rot=c.rotation_euler, P=E, rough=0.4)
    return E


# ---------------- 핀 (곡선 실루엣 + 빨간 줄 2개) ----------------
def pin_hd(x, y, s=1.0, name="pin"):
    prof = [(0, 0), (0.026, 0), (0.045, 0.02), (0.058, 0.07), (0.0605, 0.115), (0.057, 0.16), (0.045, 0.2),
            (0.031, 0.235), (0.023, 0.255), (0.021, 0.27), (0.024, 0.3), (0.029, 0.33), (0.031, 0.35),
            (0.028, 0.368), (0.018, 0.379), (0.0, 0.381)]
    N = 32
    v, f = [], []
    for rr, z in prof:
        for k in range(N):
            a = 2 * math.pi * k / N
            v.append((rr * s * math.cos(a), rr * s * math.sin(a), z * s))
    for i in range(len(prof) - 1):
        for k in range(N):
            f.append((i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    o = bpy.data.objects.new(name, me); W.coll().objects.link(o)
    o.location = (x, y, 0)
    o.data.materials.append(mat((252, 252, 248), 0.25, 0.5))
    o.data.materials.append(mat((214, 30, 40), 0.3, 0.5))
    for p in o.data.polygons:
        p.use_smooth = True
        zc = sum(o.data.vertices[i].co.z for i in p.vertices) / len(p.vertices) / s
        if 0.243 < zc < 0.252 or 0.262 < zc < 0.27:
            p.material_index = 1
    return o


def pin_set_hd(x0, y0=None, tag=""):
    y0 = W.L - 0.86 if y0 is None else y0
    sp = 0.3048; out = []
    for r_, row in enumerate([[0], [-0.5, 0.5], [-1, 0, 1], [-1.5, -0.5, 0.5, 1.5]]):
        for xx in row:
            out.append(pin_hd(x0 + xx * sp, y0 + r_ * sp * 0.866, name=f"pinhd{tag}{len(out)}"))
    return out


# ---------------- 핀세터 데크 + 스위퍼 바 ----------------
def pinsetter(x0, deck_z=0.75, sweep_down=False):
    y = W.L - 0.4
    P = empty("pinsetter", (x0, y, 0))
    box((0, 0.1, 1.35), (1.4, 1.2, 0.5), (56, 58, 70), 0.04, P=P)                  # 후드
    box((0, -0.52, 1.35), (1.42, 0.04, 0.46), (30, 30, 36), 0.01, P=P)             # 후드 앞판
    deck = empty("deck", (0, 0, deck_z), P)
    box((0, -0.15, 0), (1.1, 1.05, 0.05), (90, 94, 108), 0.01, P=deck)
    sp = 0.3048
    for r_, row in enumerate([[0], [-0.5, 0.5], [-1, 0, 1], [-1.5, -0.5, 0.5, 1.5]]):
        for xx in row:
            cyl((xx * sp, -0.46 + r_ * sp * 0.866, -0.04), 0.035, 0.05, (40, 40, 46), P=deck)
    sz = 0.08 if sweep_down else 0.6
    sw = empty("sweep", (0, -0.75, sz), P)
    box((0, 0, 0.11), (1.16, 0.05, 0.22), (240, 180, 40), 0.01, P=sw)              # 스위퍼 바 (노랑)
    for k in (-1, 1):
        box((k * 0.6, 0.15, 0.3), (0.04, 0.35, 0.04), (120, 124, 136), 0.005, P=sw)
    return {"root": P, "deck": deck, "sweep": sw}


# ---------------- 볼 리턴기 (덮개·레일·송풍구 핸드드라이어) ----------------
def ball_return(loc, rot_z=0.0, balls=((200, 40, 40), (250, 180, 30))):
    P = empty("ballreturn", loc, rot=(0, 0, rot_z))
    # 바닥 하우징 (길쭉)
    smooth(box((0, 0.2, 0.12), (0.62, 1.5, 0.24), (60, 64, 80), 0.06, P=P), 1)
    # 볼 나오는 후드 (둥근 덮개)
    hood = box((0, 0.95, 0.42), (0.6, 0.55, 0.62), (230, 232, 238), 0.12, P=P)
    smooth(hood, 2)
    box((0, 0.66, 0.36), (0.36, 0.04, 0.36), (24, 24, 30), 0.03, P=P)              # 볼 나오는 입구
    box((0, 0.95, 0.76), (0.5, 0.42, 0.05), (255, 114, 0), 0.02, P=P)              # 상판 브랜드 띠
    # 핸드드라이어 (송풍구 격자 + 작동 불빛 + 손 올리는 판)
    box((0, 0.66, 0.66), (0.4, 0.06, 0.14), (40, 42, 50), 0.02, P=P)
    for i in range(7):
        box((-0.15 + i * 0.05, 0.628, 0.66), (0.012, 0.01, 0.1), (16, 16, 20), 0.002, P=P)
    sphere((0.17, 0.628, 0.71), 0.012, (80, 255, 120), 0.3, 0, P=P, seg=12).data.materials[0] = mat((80, 255, 120), 0.3, emit=4)
    # 볼 레일 (둥근 쇠막대 2줄, 앞으로 기울어짐)
    for k in (-1, 1):
        cyl((k * 0.1, 0.0, 0.33), 0.016, 1.3, (200, 204, 214), rot=(R(90 - 4), 0, 0), P=P, rough=0.2)
    for k in (-1, 1):  # 레일 받침
        for yy in (-0.5, 0.0, 0.5):
            box((k * 0.1, yy, 0.27), (0.03, 0.03, 0.1), (120, 124, 136), 0.004, P=P)
    # 끝 막이
    cyl((0, -0.68, 0.34), 0.03, 0.26, (200, 204, 214), rot=(0, R(90), 0), P=P, rough=0.2)
    out = []
    for j, c in enumerate(balls):
        b = ball_hd(c, swirl=tuple(min(255, int(v * 1.3) + 30) for v in c), name=f"rb{j}")
        b.parent = P; b.location = (0, -0.5 + j * 0.25, 0.36 + 0.115)
        b.rotation_euler = (R(30 * j), R(50 * j), R(70 * j))
        out.append(b)
    return {"root": P, "balls": out}


# ---------------- 손가락 있는 손 ----------------
def hand(P, side=1, grip=0.6, skin=SKIN, thumb=0.4, spread=0.0):
    """손목 원점, 손가락은 -z 로 뻗음(손등 +y). side=1 오른손. grip 0~1 굽힘."""
    H = empty("hand", (0, 0, 0), P)
    palm = box((0, 0, -0.05), (0.085, 0.032, 0.1), skin, 0.012, P=H)
    smooth(palm, 1)
    fingers = []
    for i, (dx, ln) in enumerate(((-0.03, 0.85), (-0.01, 1.0), (0.01, 0.95), (0.03, 0.75))):
        base = empty("f", (dx * side, 0, -0.1), H, rot=(R(-grip * 55), 0, R(spread * (i - 1.5) * 6 * side)))
        seg1 = box((0, 0, -0.022 * ln), (0.019, 0.022, 0.044 * ln), skin, 0.007, P=base)
        mid = empty("f2", (0, 0, -0.044 * ln), base, rot=(R(-grip * 60), 0, 0))
        box((0, 0, -0.017 * ln), (0.018, 0.021, 0.034 * ln), skin, 0.007, P=mid)
        tip = empty("f3", (0, 0, -0.034 * ln), mid, rot=(R(-grip * 40), 0, 0))
        box((0, 0, -0.012 * ln), (0.017, 0.02, 0.024 * ln), skin, 0.007, P=tip)
        box((0, 0.009, -0.016 * ln), (0.012, 0.004, 0.012), (250, 226, 214), 0.003, P=tip)   # 손톱
        fingers.append((base, mid, tip))
    th = empty("thumb", (-0.045 * side, -0.006, -0.03), H, rot=(R(-20), R(35 * side), R(-thumb * 50 * side)))
    box((0, 0, -0.022), (0.022, 0.024, 0.046), skin, 0.008, P=th)
    th2 = empty("thumb2", (0, 0, -0.046), th, rot=(R(-thumb * 40), 0, 0))
    box((0, 0, -0.016), (0.02, 0.022, 0.032), skin, 0.007, P=th2)
    return {"root": H, "fingers": fingers, "thumb": (th, th2)}


def _basis(fdir, bdir):
    from mathutils import Matrix
    z = (-Vector(fdir)).normalized()
    y = Vector(bdir); y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed()


def fp_arm(cam, wrist, fdir, bdir, elbow, side=1, grip=0.6, thumb=0.4, shirt=ORANGE, guard=False, name="arm"):
    """카메라 좌표로 손목 위치·손가락 방향(fdir)·손등 방향(bdir)·팔꿈치 위치를 주면 팔과 손을 만든다."""
    from mathutils import Matrix
    E = empty(name, (0, 0, 0), cam)
    w, e = Vector(wrist), Vector(elbow)
    Hm = _basis(fdir, bdir).to_4x4(); Hm.translation = w
    H = empty(name + "_h", (0, 0, 0), E); H.matrix_parent_inverse = Matrix(); H.matrix_basis = Hm
    h = hand(H, side, grip=grip, thumb=thumb)
    # 팔뚝: 손목→팔꿈치
    d = e - w; L_ = d.length
    Fm = _basis(-d, bdir).to_4x4(); Fm.translation = w
    F = empty(name + "_f", (0, 0, 0), E); F.matrix_basis = Fm
    box((0, 0, 0.03), (0.07, 0.065, 0.08), SKIN, 0.02, P=F)                                   # 손목
    if guard:
        box((0, 0, 0.05), (0.082, 0.077, 0.07), (28, 28, 32), 0.012, P=F)
        box((0, 0.039, 0.05), (0.06, 0.004, 0.012), ORANGE, 0.002, P=F)
    box((0, 0, 0.11), (0.08, 0.074, 0.1), SKIN, 0.025, P=F)
    sl = box((0, 0, 0.16 + (L_ - 0.16) / 2), (0.115, 0.105, L_ - 0.16 + 0.1), shirt, 0.035, P=F)   # 긴소매
    box((0, 0, 0.165), (0.12, 0.11, 0.03), tuple(int(c * 0.8) for c in shirt), 0.01, P=F)         # 소매 끝단
    return h


# ---------------- 고디테일 사람 (블록 스타일) ----------------
def person_hd(loc=(0, 0, 0), rot_z=0.0, shirt=(40, 120, 220), pants=(50, 52, 62), hair=(30, 28, 30),
              kind="smile", shoes=((240, 240, 236), (220, 60, 50)), wrist=True, scale=1.0, cap=None):
    """키 약 1.62 (머리 큰 블록 비율 유지, 몸은 길게). 정면 -y. 관절: root > hips > chest > head/sh, root > leg > knee."""
    root = empty("person", loc, rot=(0, 0, rot_z)); root.scale = (scale,) * 3
    J = {"root": root}
    for k, nm in ((-1, "R"), (1, "L")):
        leg = empty("leg" + nm, (0.1 * k, 0, 0.72), root)
        th = box((0, 0, -0.18), (0.15, 0.17, 0.36), pants, 0.03, P=leg)
        box((0, -0.086, -0.18), (0.006, 0.004, 0.33), tuple(int(c * 0.8) for c in pants), 0, P=leg)  # 바지 주름선
        knee = empty("knee" + nm, (0, 0, -0.36), leg)
        box((0, 0, -0.15), (0.14, 0.16, 0.3), pants, 0.03, P=knee)
        box((0, -0.081, -0.15), (0.006, 0.004, 0.27), tuple(int(c * 0.8) for c in pants), 0, P=knee)
        # 볼링화: 밑창(색) + 갑피 + 끈
        sh = empty("shoe" + nm, (0, -0.03, -0.31), knee)
        box((0, -0.02, -0.035), (0.13, 0.3, 0.045), shoes[1], 0.015, P=sh)
        up = box((0, -0.01, 0.0), (0.125, 0.27, 0.07), shoes[0], 0.025, P=sh); smooth(up, 1)
        box((0, 0.08, 0.04), (0.12, 0.1, 0.05), shoes[0], 0.02, P=sh)
        for i in range(3):
            box((0, -0.06 + i * 0.035, 0.037), (0.07, 0.008, 0.008), (40, 40, 44), 0.002, P=sh)
        J["leg" + nm] = leg; J["knee" + nm] = knee
    hips = empty("hips", (0, 0, 0.72), root); J["hips"] = hips
    box((0, 0, 0.04), (0.38, 0.22, 0.12), pants, 0.03, P=hips)
    box((0, 0, 0.1), (0.385, 0.225, 0.035), (34, 30, 30), 0.008, P=hips)                         # 벨트
    box((0, -0.115, 0.1), (0.05, 0.01, 0.03), (200, 190, 150), 0.004, P=hips)                    # 버클
    chest = empty("chest", (0, 0, 0.12), hips); J["chest"] = chest
    torso = box((0, 0, 0.2), (0.42, 0.24, 0.42), shirt, 0.05, P=chest); smooth(torso, 1)
    dark = tuple(int(c * 0.75) for c in shirt)
    for k in (-1, 1):   # 카라
        box((0.06 * k, -0.115, 0.41), (0.11, 0.02, 0.06), WHITE, 0.008, rot=(R(15), 0, R(-25 * k)), P=chest)
    box((0, -0.122, 0.22), (0.012, 0.004, 0.36), dark, 0, P=chest)                               # 단추선
    for i in range(4):
        cyl((0, -0.126, 0.36 - i * 0.09), 0.009, 0.006, WHITE, rot=(R(90), 0, 0), P=chest, verts=12)
    for k in (-1, 1):   # 옆 배색 패널 (볼링 셔츠)
        box((0.19 * k, 0, 0.2), (0.045, 0.245, 0.4), dark, 0.01, P=chest)
    box((0, 0, 0.44), (0.12, 0.12, 0.06), SKIN, 0.02, P=chest)                                   # 목
    head = empty("head", (0, 0, 0.47), chest); J["head"] = head
    hz = 0.24
    hd = box((0, 0, hz), (0.46, 0.42, 0.46), SKIN, 0.05, P=head); smooth(hd, 1)
    box((0, 0.02, hz + 0.21), (0.48, 0.44, 0.1), hair, 0.03, P=head)
    box((0, 0.2, hz + 0.08), (0.48, 0.06, 0.3), hair, 0.03, P=head)
    for k in (-1, 1):
        box((0.235 * k, 0.06, hz + 0.1), (0.03, 0.3, 0.2), hair, 0.01, P=head)
        box((0.235 * k, -0.02, hz - 0.02), (0.03, 0.08, 0.1), SKIN_D, 0.015, P=head)            # 귀
    if cap:
        box((0, 0.02, hz + 0.25), (0.5, 0.46, 0.12), cap, 0.04, P=head)
        box((0, -0.28, hz + 0.2), (0.4, 0.18, 0.025), cap, 0.01, P=head)
    J["face"] = empty("face", (0, 0, 0), head); J["hz"] = hz
    face_hd(J, kind)
    for k, nm in ((-1, "R"), (1, "L")):
        sh = empty("sh" + nm, (0.25 * k, 0, 0.36), chest)
        box((0, 0, -0.08), (0.12, 0.13, 0.17), shirt, 0.03, P=sh)                                # 반팔
        box((0, 0, -0.165), (0.125, 0.135, 0.025), dark, 0.008, P=sh)
        box((0, 0, -0.28), (0.085, 0.09, 0.22), SKIN, 0.025, P=sh)
        el = empty("el" + nm, (0, 0, -0.38), sh)
        box((0, 0, -0.1), (0.08, 0.085, 0.2), SKIN, 0.025, P=el)
        if wrist and nm == "R":
            box((0, 0, -0.2), (0.092, 0.097, 0.06), (28, 28, 32), 0.012, P=el)
        h = hand(el, -k, grip=0.3)
        h["root"].location = (0, 0, -0.21); h["root"].scale = (1.05,) * 3
        J["sh" + nm] = sh; J["el" + nm] = el; J["hand" + nm] = h
    return J


def face_hd(J, kind="smile"):
    for o in list(J["face"].children):
        bpy.data.objects.remove(o, do_unlink=True)
    F, hz = J["face"], J["hz"]
    fy = -0.212
    eye_z = hz + 0.04
    for k in (-1, 1):
        if kind == "awk":   # 당황: 눈 동그랗게 + 눈썹 팔자
            sphere((0.09 * k, fy, eye_z), 0.03, WHITE, 0.4, 0, P=F, seg=16)
            sphere((0.09 * k, fy - 0.022, eye_z), 0.015, (20, 20, 24), 0.4, 0, P=F, seg=12)
            box((0.09 * k, fy - 0.004, eye_z + 0.075), (0.08, 0.012, 0.018), (40, 30, 30), 0.004, rot=(0, R(-18 * k), 0), P=F)
        else:
            box((0.09 * k, fy, eye_z), (0.034, 0.012, 0.055), (24, 22, 26), 0.008, P=F)
            box((0.09 * k, fy - 0.004, eye_z + 0.07), (0.075, 0.012, 0.016), (40, 30, 30), 0.004, rot=(0, R(8 * k), 0), P=F)
        box((0.15 * k, fy, hz - 0.04), (0.06, 0.006, 0.03), (255, 160, 140), 0.01, P=F)          # 볼터치
    box((0, fy - 0.01, hz - 0.01), (0.03, 0.03, 0.04), SKIN_D, 0.01, P=F)                       # 코
    if kind == "awk":
        box((0, fy, hz - 0.11), (0.08, 0.01, 0.02), (150, 60, 60), 0.006, rot=(0, R(8), 0), P=F)
        box((0.17, fy - 0.01, hz + 0.12), (0.025, 0.01, 0.05), (120, 200, 255), 0.01, P=F)        # 땀
    else:
        box((0, fy, hz - 0.1), (0.1, 0.01, 0.03), (150, 60, 60), 0.008, P=F)
        box((0, fy - 0.002, hz - 0.093), (0.08, 0.008, 0.012), WHITE, 0.004, P=F)                # 치아
