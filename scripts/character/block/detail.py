"""고디테일 모델 (2026-12-06 준서님: 사람·구조물을 더 신경 써서).
블록 스타일은 유지하되 손가락·옷 디테일·신발, 실제 생김새를 따른 볼 리턴기·핀·핀세터.
"""
import math
import os

import bpy
from mathutils import Vector

import world as W
from world import R, box, sphere, empty, mat, ORANGE, WHITE, FACE, CHAR, NAVY

SKIN = (246, 214, 186)
SKIN_D = (226, 188, 160)


def cyl(loc, r, depth, rgb, rot=(0, 0, 0), P=None, verts=32, rough=0.5, bevel=0.0, m=None):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    o = W._obj("Cylinder", bm, smooth=True)
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 2
    o.data.materials.append(m or mat(rgb, rough))
    if P:
        o.parent = P
    return o


def torus(loc, R_, r, rgb, rot=(0, 0, 0), P=None, rough=0.35):
    MAJ, MIN = 48, 12
    v, f = [], []
    for i in range(MAJ):
        a = 2 * math.pi * i / MAJ
        for j in range(MIN):
            t = 2 * math.pi * j / MIN
            v.append(((R_ + r * math.cos(t)) * math.cos(a), (R_ + r * math.cos(t)) * math.sin(a), r * math.sin(t)))
    for i in range(MAJ):
        for j in range(MIN):
            f.append((i * MIN + j, ((i + 1) % MAJ) * MIN + j, ((i + 1) % MAJ) * MIN + (j + 1) % MIN, i * MIN + (j + 1) % MIN))
    me = bpy.data.meshes.new("Torus"); me.from_pydata(v, [], f)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("Torus", me); W.coll().objects.link(o)
    o.location = loc; o.rotation_euler = rot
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
              kind="smile", shoes=((240, 240, 236), (220, 60, 50)), wrist=True, scale=1.0, cap=None,
              pony=False, band=None, apron=None, beard=None, glasses=False):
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
    if pony:     # 포니테일 (2026-12-12 EP.19 여자 볼러): 뒤통수 위 묶음 + 아래로 내려온 꼬리
        box((0, 0.125, hz + 0.1), (0.07, 0.05, 0.06), (250, 120, 150) if pony is True else pony, 0.01, P=head)
        tail = empty("pony", (0, 0.13, hz + 0.08), head); J["pony"] = tail
        box((0, 0.03, -0.1), (0.085, 0.07, 0.2), hair, 0.02, P=tail)
        box((0, 0.045, -0.24), (0.06, 0.05, 0.1), hair, 0.015, P=tail)
    if band:     # 앤볼 헤어밴드 (주황 + 흰 '/')
        box((0, 0.0, hz + 0.085), (0.215, 0.235, 0.035), band, 0.008, P=head)
        box((0.0, -0.119, hz + 0.085), (0.012, 0.004, 0.04), WHITE, 0.001, rot=(0, R(-30), 0), P=head)
    if apron:    # 지공사 앞치마
        box((0, -0.105, 0.26), (0.3, 0.02, 0.5), apron, 0.01, P=chest)
        box((0, -0.118, 0.14), (0.16, 0.01, 0.1), tuple(min(255, int(c * 1.25)) for c in apron), 0.004, P=chest)
    J["face"] = empty("face", (0, 0, 0), head); J["hz"] = hz
    face_hd(J, kind)
    if beard:
        box((0, -0.1, hz - 0.075), (0.19, 0.035, 0.08), beard, 0.01, P=head)
    if glasses:
        for k in (-1, 1):
            box((0.05 * k, -0.118, hz + 0.022), (0.06, 0.006, 0.045), (30, 30, 36), 0.003, P=head)
            box((0.05 * k, -0.121, hz + 0.022), (0.045, 0.004, 0.032), (200, 230, 255), 0.0, rough=0.1, P=head)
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
    if kind in ("shy", "happy"):   # 수줍음: 볼 터치 / 기쁨: 웃는 입
        for k in (-1, 1):
            box((0.068 * k, fy, hz - 0.018), (0.035, 0.008, 0.018), (255, 150, 160), 0.004, P=F)
    if kind == "happy":
        box((0, fy, hz - 0.055), (0.06, 0.01, 0.02), (150, 60, 60), 0.004, P=F)
        return
    if kind == "awk":
        box((0, fy, hz - 0.06), (0.045, 0.01, 0.01), (150, 60, 60), 0.003, rot=(0, R(10), 0), P=F)
        box((0.11, fy + 0.02, hz + 0.07), (0.012, 0.01, 0.03), (120, 200, 255), 0.004, P=F)
    else:
        box((0, fy, hz - 0.05), (0.05, 0.01, 0.012), (150, 60, 60), 0.003, P=F)


EYE_C = (24, 22, 26)
EYE_W = (250, 250, 250)


# ---------------- 캡슐 이벤트 상자 (2026-12-12 준서님 사진 기준, EP.19) ----------------
# 둥근 받침대 위 투명 아크릴 정육면체, 안에 파란 플라스틱 캡슐 수백 개, 앞면에 손이 들어가는 둥근 구멍
# (테두리에 '캡슐 이벤트' 흰 판). 상자 위 안내판은 없다(준서님 요청으로 뺌).
def glass_mat(name="acrylic", tint=(250, 252, 255), rough=0.03):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = W.srgb(tint)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.2
    return m


def alpha_img_mat(path, emit=0.0):
    """알파가 있는 PNG (투명한 곳은 보이지 않음)"""
    m = bpy.data.materials.new(os.path.basename(path)); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.5
    if emit:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def capsule_hole_tex(path):
    from PIL import Image, ImageDraw, ImageFont
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, ro, ri = (S / 2, S / 2), 250, 150                 # 둥근 흰 판 (가운데 구멍)
    d.ellipse((c[0] - ro, c[1] - ro, c[0] + ro, c[1] + ro), fill=(252, 252, 250, 255), outline=(215, 220, 228, 255), width=6)
    f = ImageFont.truetype(os.path.join(W.ROOT, "fonts/Pretendard-Black.otf"), 54)
    d.text((S / 2, 58), "캡슐 이벤트", font=f, fill=(255, 114, 0, 255), anchor="mm")
    d.ellipse((c[0] - ri - 10, c[1] - ri - 10, c[0] + ri + 10, c[1] + ri + 10), fill=(60, 66, 88, 255))
    d.ellipse((c[0] - ri, c[1] - ri, c[0] + ri, c[1] + ri), fill=(0, 0, 0, 0))
    im.save(path)
    return path


_CAP = {}


def capsule_mesh():
    if "mesh" not in _CAP:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.034, location=(0, 0, -50))
        o = bpy.context.object; bpy.ops.object.shade_smooth()
        m = bpy.data.materials.new("capsule_blue"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = W.srgb((40, 110, 230)); b.inputs["Roughness"].default_value = 0.22
        b.inputs["Coat Weight"].default_value = 0.6
        o.data.materials.append(m)
        _CAP["mesh"] = o.data; _CAP["mat"] = m
        bpy.data.objects.remove(o, do_unlink=True)
    return _CAP["mesh"]


def capsule_box(loc, side=0.62, n=360, seed=19):
    """loc: 받침대 바닥 가운데. 돌려주는 값: root, cube 가운데(월드), 구멍 가운데(월드, 앞면 +y)"""
    import random as _r
    P = empty("capbox", loc)
    ph = 0.86
    cyl((0, 0, ph / 2), 0.2, ph, (236, 238, 244), P=P, rough=0.35)                       # 받침 기둥
    cyl((0, 0, 0.02), 0.42, 0.04, (220, 224, 232), P=P, rough=0.35)                      # 바닥 원판
    cyl((0, 0, ph - 0.02), 0.44, 0.05, (250, 250, 252), P=P, rough=0.3, bevel=0.01)      # 윗 원판
    torus((0, 0, ph), 0.44, 0.012, ORANGE, P=P)
    s = side; cz = ph + s / 2 + 0.01
    gm = glass_mat()
    t = 0.008                                                                            # 아크릴 판 6장 (앞면은 구멍 판으로)
    for (x, y, z, sx, sy, sz) in ((0, 0, -s / 2, s, s, t), (0, 0, s / 2, s, s, t), (-s / 2, 0, 0, t, s, s),
                                  (s / 2, 0, 0, t, s, s), (0, -s / 2, 0, s, t, s)):
        box((x, y, cz + z), (sx, sy, sz), m=gm, bevel=0.004, P=P)
    # 앞면(+y): 테두리만 아크릴, 가운데는 구멍 판
    hp = os.path.join(W.TEX, "ep19_capsule_hole.png")
    capsule_hole_tex(hp)
    for (x, z, sx, sz) in ((0, s / 2 - 0.04, s, 0.08), (0, -s / 2 + 0.04, s, 0.08), (-s / 2 + 0.04, 0, 0.08, s - 0.16),
                           (s / 2 - 0.04, 0, 0.08, s - 0.16)):
        box((x, s / 2, cz + z), (sx, t, sz), m=gm, bevel=0.003, P=P)
    W.plane((0, s / 2 + 0.006, cz), (0.34, 0.34), alpha_img_mat(hp, 0.15), rot=(R(90), 0, R(180)), P=P)
    for k in (-1, 1):                                                                    # 모서리 프레임 (투명감 살리기)
        for j in (-1, 1):
            box((k * s / 2, j * s / 2, cz), (0.014, 0.014, s), (225, 230, 238), 0.004, P=P, rough=0.3)
            box((k * s / 2, 0, cz + j * s / 2), (0.014, s, 0.014), (225, 230, 238), 0.004, P=P, rough=0.3)
            box((0, k * s / 2, cz + j * s / 2), (s, 0.014, 0.014), (225, 230, 238), 0.004, P=P, rough=0.3)
    # 캡슐 수백 개 (같은 메시를 나눠 씀)
    me = capsule_mesh(); rr = _r.Random(seed)
    r = 0.034; inner = s / 2 - 0.012 - r
    cols = []
    k = 0
    for layer in range(12):
        z = -s / 2 + 0.012 + r + layer * r * 1.7
        if z > -s / 2 + s * 0.68:
            break
        for i in range(9):
            for j in range(9):
                x = -inner + (2 * inner) * (i + 0.5 * (layer % 2)) / 8.6
                y = -inner + (2 * inner) * (j + 0.5 * (layer % 2)) / 8.6
                if abs(x) > inner or abs(y) > inner or k >= n:
                    continue
                o = bpy.data.objects.new(f"cap{k}", me); W.coll().objects.link(o); o.parent = P
                o.location = (x + rr.uniform(-0.006, 0.006), y + rr.uniform(-0.006, 0.006), cz + z + rr.uniform(-0.005, 0.005))
                o.rotation_euler = (rr.uniform(0, 6.3), rr.uniform(0, 6.3), 0)
                k += 1
    bpy.context.view_layer.update()
    c = P.matrix_world @ Vector((0, 0, cz))
    hole = P.matrix_world @ Vector((0, s / 2, cz))
    return {"root": P, "center": c, "hole": hole, "top_z": cz - s / 2 + s * 0.68}


def capsule_hd(name="capsule"):
    """손에 쥐는 캡슐: 위·아래 반구가 따로 (돌려서 연다). 원점이 가운데, 이음매는 xy 면."""
    E = empty(name)
    out = {"root": E}
    for nm, sgn in (("top", 1), ("bot", -1)):
        H_ = empty(name + nm, (0, 0, 0), E)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.034, location=(0, 0, 0))
        o = bpy.context.object; bpy.ops.object.shade_smooth()
        for v in o.data.vertices:          # 반구만 남기기 (반대쪽 정점을 이음매로 눌러 붙임)
            if v.co.z * sgn < 0:
                v.co.z = 0.0
        capsule_mesh()
        o.data.materials.append(_CAP["mat"] if sgn > 0 else mat((120, 175, 245), 0.25))
        o.parent = H_
        box((0, 0, 0.002 * sgn), (0.07, 0.07, 0.004), None, 0.0, m=mat((24, 60, 150), 0.4), P=H_).hide_render = True
        out[nm] = H_
    return out


def note_tex(path):
    from PIL import Image, ImageDraw, ImageFont
    Wd, Hd = 800, 500
    im = Image.new("RGB", (Wd, Hd), (253, 252, 246)); d = ImageDraw.Draw(im)
    d.rectangle((18, 18, Wd - 18, Hd - 18), outline=(255, 114, 0), width=8)
    d.line((Wd / 2, 30, Wd / 2, Hd - 30), fill=(236, 232, 220), width=3)     # 접힌 자국
    F = lambda s: ImageFont.truetype(os.path.join(W.ROOT, "fonts/Pretendard-Black.otf"), s)  # noqa: E731
    d.text((Wd / 2, 150), "최신형 볼", font=F(118), fill=(30, 32, 40), anchor="mm")
    d.text((Wd / 2, 300), "1개 당첨", font=F(118), fill=(255, 114, 0), anchor="mm")
    for (x, y, s_) in ((86, 92, 26), (714, 410, 22), (700, 96, 16), (100, 400, 16)):
        d.polygon([(x, y - s_), (x + s_ * 0.3, y - s_ * 0.3), (x + s_, y), (x + s_ * 0.3, y + s_ * 0.3), (x, y + s_),
                   (x - s_ * 0.3, y + s_ * 0.3), (x - s_, y), (x - s_ * 0.3, y - s_ * 0.3)], fill=(255, 196, 40))
    im.save(path)
    return path


def note_hd(name="note", w=0.15, h=0.094):
    """반으로 접힌 종이 쪽지. root 원점 = 접힌 선 가운데. 왼쪽 반(L)은 고정, 오른쪽 반(R)이 접힘선(z축) 기준으로 펼쳐진다.
    펼친 면은 root 의 -y 를 본다. unfold(n, k): k 0(접힘)~1(펼침)."""
    from PIL import Image
    p = os.path.join(W.TEX, "ep19_note.png")
    if not os.path.exists(p) or "note_png" not in _CAP:
        note_tex(p); _CAP["note_png"] = p
        im = Image.open(p)
        im.crop((0, 0, 400, 500)).save(os.path.join(W.TEX, "ep19_note_L.png"))
        im.crop((400, 0, 800, 500)).save(os.path.join(W.TEX, "ep19_note_R.png"))
    E = empty(name)
    back = mat((240, 238, 228), 0.8)
    out = {"root": E}
    for side, sgn in (("L", -1), ("R", 1)):
        Hn = empty(name + side, (0, 0, 0), E)
        W.plane((sgn * w / 4, -0.0008, 0), (w / 2, h), W.img_mat(os.path.join(W.TEX, f"ep19_note_{side}.png"), 0.25, 0.8),
                rot=(R(90), 0, 0), P=Hn)
        W.plane((sgn * w / 4, 0.0008, 0), (w / 2, h), back, rot=(R(-90), 0, 0), P=Hn)
        out[side] = Hn
    return out


def unfold(n, k):
    n["R"].rotation_euler = (0, 0, R(-178) * (1 - k))
