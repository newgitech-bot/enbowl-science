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


# ---------------- 볼 리턴기 (2026-12-06 준서님 사진 기준) ----------------
# 핀 쪽(+y) 끝에 둥근 금속 후드, 가운데 기울어진 금속 트랙, 양옆 빨강(바깥)·노랑(안쪽) 레일 위에 볼이 줄지어 있고,
# 볼러 쪽(-y) 맨 끝 둥근 범퍼 윗면에 핸드드라이어(회색 송풍구 + 빨간 로고).
def ball_return(loc, rot_z=0.0, balls=((40, 60, 160), (170, 40, 50), (30, 120, 70), (40, 40, 40), (180, 40, 40), (20, 100, 90))):
    P = empty("ballreturn", loc, rot=(0, 0, rot_z))
    Lr = 2.3
    box((0, 0, 0.03), (0.98, Lr, 0.06), (70, 74, 86), 0.02, P=P)                                 # 바닥판
    # 가운데 트랙 (금속, 후드 쪽이 높음)
    box((0, 0.1, 0.17), (0.3, Lr - 0.3, 0.03), (176, 180, 188), 0.01, rot=(R(4), 0, 0), P=P, rough=0.25)
    for k in (-1, 1):
        box((0.16 * k, 0.1, 0.13), (0.03, Lr - 0.3, 0.16), (120, 124, 134), 0.01, P=P)
    # 양옆 레일: 바깥 빨강, 안쪽 노랑
    for k in (-1, 1):
        box((0.44 * k, -0.05, 0.25), (0.06, Lr - 0.45, 0.14), (130, 30, 40), 0.02, P=P)
        box((0.22 * k, -0.05, 0.27), (0.035, Lr - 0.45, 0.05), (245, 200, 30), 0.012, P=P)
        box((0.33 * k, -0.05, 0.12), (0.2, Lr - 0.45, 0.04), (60, 62, 72), 0.01, P=P)
    # 핀 쪽 후드 (둥근 금속, 볼 나오는 구멍)
    H = empty("hood", (0, Lr / 2 - 0.15, 0), P)
    box((0, 0, 0.32), (0.56, 0.42, 0.6), (120, 136, 160), 0.05, P=H, rough=0.3)
    cyl((0, 0, 0.62), 0.28, 0.42, (120, 136, 160), rot=(R(90), 0, 0), P=H, rough=0.3)
    box((0, -0.215, 0.4), (0.3, 0.02, 0.36), (18, 18, 22), 0.03, P=H)                         # 볼 나오는 입구
    cyl((0, -0.215, 0.58), 0.15, 0.02, (18, 18, 22), rot=(R(90), 0, 0), P=H)
    for k in (-1, 1):                                                                          # 후드 옆 날개
        box((0.33 * k, -0.3, 0.3), (0.16, 0.22, 0.12), (225, 228, 234), 0.04, P=H)
    # 볼러 쪽 끝 범퍼 + 핸드드라이어
    F = empty("front", (0, -Lr / 2, 0), P)
    bp = box((0, 0.05, 0.2), (1.0, 0.24, 0.3), (225, 228, 234), 0.1, P=F); smooth(bp, 1)
    dry = empty("dryer", (0, 0.04, 0.36), F)
    box((0, 0, 0), (0.24, 0.17, 0.03), (90, 94, 104), 0.03, P=dry)
    for i in range(5):
        box((0, 0.045 - i * 0.02, 0.012), (0.14, 0.008, 0.012), (30, 30, 34), 0.002, P=dry)
    o = cyl((0, -0.065, 0.016), 0.016, 0.006, (220, 40, 50), P=dry, verts=16)
    out = []
    for j, c in enumerate(balls):
        side = -1 if j % 2 == 0 else 1
        n = j // 2
        b = ball_hd(c, swirl=tuple(min(255, int(v * 1.6) + 40) for v in c), name=f"rb{j}")
        b.parent = P; b.location = (0.33 * side, -Lr / 2 + 0.32 + n * 0.235, 0.255 + 0.115)
        b.rotation_euler = (R(37 * j), R(53 * j), R(71 * j))
        out.append(b)
    return {"root": P, "balls": out, "dryer": dry}


# ---------------- 손가락 있는 손 ----------------
def hand(P, side=1, grip=0.6, skin=SKIN, thumb=0.4, spread=0.0):
    """간단한 블록 손 (2026-12-06: 너무 세밀하면 어색해서 대충). 손바닥 + 네 손가락 한 덩어리(2마디) + 엄지.
    손목 원점, 손가락 -z, 손등 +y."""
    H = empty("hand", (0, 0, 0), P)
    box((0, 0, -0.05), (0.09, 0.04, 0.1), skin, 0.015, P=H)
    f1 = empty("f1", (0, 0, -0.1), H, rot=(R(-grip * 60), 0, 0))
    box((0, 0, -0.03), (0.088, 0.036, 0.06), skin, 0.014, P=f1)
    f2 = empty("f2", (0, 0, -0.06), f1, rot=(R(-grip * 70), 0, 0))
    box((0, 0, -0.022), (0.086, 0.034, 0.044), skin, 0.013, P=f2)
    th = empty("thumb", (-0.048 * side, -0.004, -0.035), H, rot=(R(-15), R(30 * side), R(-thumb * 45 * side)))
    box((0, 0, -0.03), (0.028, 0.03, 0.065), skin, 0.012, P=th)
    return {"root": H, "fingers": [(f1, f2, f2)], "thumb": (th, th)}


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
    box((0, 0, L_ / 2), (0.075, 0.07, L_), SKIN, 0.015, P=F)                                   # 팔뚝 (맨살)
    box((0, 0, L_ + 0.12), (0.1, 0.1, 0.26), shirt, 0.02, P=F)                                   # 반팔 소매 (팔꿈치 위)
    return h


# ---------------- 고디테일 사람 (블록 스타일) ----------------
def person_hd(loc=(0, 0, 0), rot_z=0.0, shirt=(46, 110, 200), pants=(52, 54, 64), hair=(34, 30, 30),
              kind="smile", shoes=((240, 240, 236), (220, 60, 50)), wrist=True, scale=1.0, cap=None):
    """8등신 블록 사람 (2026-12-06 준서님 선택: 시안 2번). 키 약 1.75, 각진 블록, 작은 머리.
    정면 -y. 관절: root > leg(L/R) > knee > shoe, root > hips > chest > head / sh(L/R) > el > hand."""
    root = empty("person", loc, rot=(0, 0, rot_z)); root.scale = (scale,) * 3
    J = {"root": root}
    for k, nm in ((-1, "R"), (1, "L")):
        leg = empty("leg" + nm, (0.09 * k, 0, 0.84), root)
        box((0, 0, -0.2), (0.13, 0.14, 0.42), pants, 0.02, P=leg)
        knee = empty("knee" + nm, (0, 0, -0.41), leg)
        box((0, 0, -0.18), (0.125, 0.135, 0.38), pants, 0.02, P=knee)
        sh = empty("shoe" + nm, (0, -0.03, -0.39), knee)
        box((0, -0.02, -0.025), (0.125, 0.27, 0.035), shoes[1], 0.008, P=sh)
        box((0, -0.01, 0.015), (0.12, 0.25, 0.055), shoes[0], 0.015, P=sh)
        J["leg" + nm] = leg; J["knee" + nm] = knee; J["shoe" + nm] = sh
    hips = empty("hips", (0, 0, 0.84), root); J["hips"] = hips
    chest = empty("chest", (0, 0, 0.0), hips); J["chest"] = chest
    box((0, 0, 0.27), (0.38, 0.2, 0.54), shirt, 0.02, P=chest)
    box((0, 0, 0.02), (0.385, 0.205, 0.05), (36, 34, 36), 0.01, P=chest)                          # 벨트
    for k in (-1, 1):                                                                              # 카라
        box((0.06 * k, -0.102, 0.52), (0.1, 0.02, 0.05), WHITE, 0.01, rot=(0, R(-22 * k), 0), P=chest)
    box((0, 0, 0.58), (0.09, 0.09, 0.08), SKIN, 0.01, P=chest)                                    # 목
    head = empty("head", (0, 0, 0.6), chest); J["head"] = head
    hz = 0.13
    box((0, 0, hz), (0.2, 0.22, 0.24), SKIN, 0.03, P=head)
    box((0, 0.02, hz + 0.13), (0.21, 0.23, 0.05), hair, 0.015, P=head)
    box((0, 0.1, hz + 0.03), (0.21, 0.05, 0.2), hair, 0.01, P=head)
    if cap:
        box((0, 0.01, hz + 0.15), (0.22, 0.24, 0.06), cap, 0.015, P=head)
        box((0, -0.15, hz + 0.13), (0.17, 0.1, 0.015), cap, 0.005, P=head)
    J["face"] = empty("face", (0, 0, 0), head); J["hz"] = hz
    face_hd(J, kind)
    for k, nm in ((-1, "R"), (1, "L")):
        sh = empty("sh" + nm, (0.24 * k, 0, 0.5), chest)
        box((0, 0, -0.09), (0.1, 0.11, 0.2), shirt, 0.02, P=sh)                                  # 반팔
        box((0, 0, -0.23), (0.08, 0.09, 0.1), SKIN, 0.015, P=sh)
        el = empty("el" + nm, (0, 0, -0.28), sh)
        box((0, 0, -0.12), (0.075, 0.085, 0.24), SKIN, 0.015, P=el)
        if wrist and nm == "R":
            box((0, 0, -0.21), (0.085, 0.095, 0.05), (28, 28, 32), 0.01, P=el)
        h = hand(el, -k, grip=0.3)
        h["root"].location = (0, 0, -0.24); h["root"].scale = (0.85,) * 3
        J["sh" + nm] = sh; J["el" + nm] = el; J["hand" + nm] = h
    return J


def face_hd(J, kind="smile"):
    for o in list(J["face"].children):
        bpy.data.objects.remove(o, do_unlink=True)
    F, hz = J["face"], J["hz"]
    fy = -0.112
    for k in (-1, 1):
        if kind == "awk":   # 당황: 눈 크게 + 팔자 눈썹 + 땀
            box((0.05 * k, fy, hz + 0.02), (0.035, 0.01, 0.045), EYE_W, 0.006, P=F)
            box((0.05 * k, fy - 0.004, hz + 0.02), (0.018, 0.008, 0.022), EYE_C, 0.004, P=F)
            box((0.05 * k, fy, hz + 0.07), (0.045, 0.01, 0.01), EYE_C, 0.003, rot=(0, R(-15 * k), 0), P=F)
        else:
            box((0.05 * k, fy, hz + 0.02), (0.025, 0.01, 0.035), EYE_C, 0.005, P=F)
    if kind == "awk":
        box((0, fy, hz - 0.06), (0.045, 0.01, 0.01), (150, 60, 60), 0.003, rot=(0, R(10), 0), P=F)
        box((0.11, fy + 0.02, hz + 0.07), (0.012, 0.01, 0.03), (120, 200, 255), 0.004, P=F)
    else:
        box((0, fy, hz - 0.05), (0.05, 0.01, 0.012), (150, 60, 60), 0.003, P=F)


EYE_C = (24, 22, 26)
EYE_W = (250, 250, 250)
