"""볼링공 행성과 그 위에 사는 핀들 ('볼링 인커전' 릴스).
planet()  반지름 RP 짜리 볼링공 행성(구멍 3개는 실제로 파임), 도시와 숲은 ball_city.py
Pin       모자·수염·머리띠를 단 핀 주민. pin_folk 의 몸·팔·표정 부품을 쓴다.
sky()     평화로운 파란 하늘 ↔ 빨간 하늘 (0~1)
"""
import math
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

import world as W
import pin_folk as F

R = math.radians
RP = 4.0                       # 행성 반지름 (핀 키 0.4)
K = RP / .115                  # 실제 볼(반지름 11.5cm) 대비 배율


def reset_caches():
    """read_factory_settings 뒤에는 지워진 재질을 다시 만들어야 한다."""
    W._m.clear(); F._F.clear(); Runner._S.clear()
    import ball_city; ball_city.M.clear()


def swirl_mat(name, a, b, rough=.42, coat=.18, scale=1.7, glow=.10):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Distortion"].default_value = 2.2; n.inputs["Detail"].default_value = 4
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].color = W.srgb(a); e[0].position = .44; e[1].color = W.srgb(b); e[1].position = .64
    nt.links.new(tc.outputs["Generated"], n.inputs["Vector"]); nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Coat Weight"].default_value = coat
    nt.links.new(r.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = glow
    return m


HOLES = [(-.0170, .038, .0128), (.0170, .038, .0128), (0, -.046, .0145)]     # 실제 볼처럼 중지·약지는 붙어 있고 엄지는 떨어져 있다


def hole_dirs():
    out = []
    for hx, hz, hr in HOLES:
        out.append((Vector((hx, -math.sqrt(.115 ** 2 - hx * hx - hz * hz), hz)).normalized(), hr * K))
    return out


def big_ball(name, a, b, r=RP):
    """구멍이 실제로 파인 볼. 구멍 방향 -y. 부모 빈 물체를 돌려서 쓴다."""
    E = W.empty(name)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=r, location=(0, 0, 0)); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(swirl_mat(name + "m", a, b)); o.data.materials.append(W.mat(tuple(int(v * .62) for v in a), .55)); o.parent = E
    for d, hr in hole_dirs():
        hr = hr * r / RP
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=hr, depth=1.1 * r, location=d * r * .82); c = bpy.context.object
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); c.data.materials.append(W.mat(tuple(int(v * .62) for v in a), .55))
        m = o.modifiers.new("h", "BOOLEAN"); m.object = c; m.operation = "DIFFERENCE"; m.solver = "EXACT"
        try:
            m.material_mode = "TRANSFER"
        except Exception:
            pass
        c.hide_render = True; c.hide_viewport = True; c.parent = E
    # 불리언을 한 번만 계산해 굳힌다
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    for d, hr in hole_dirs():                     # 구멍 테두리 (살짝 깎인 면)
        hr = hr * r / RP; bpy.ops.mesh.primitive_torus_add(major_radius=hr * 1.035, minor_radius=hr * .075, major_segments=72, minor_segments=14); t = bpy.context.object
        t.location = d * (math.sqrt(r * r - hr * hr) - hr * .045); t.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); t.data.materials.append(o.data.materials[0]); t.parent = E
        bpy.ops.object.shade_smooth()
    return E


def on(e, d, h=0.0, face=None, r=RP):
    """행성 중심 기준 방향 d 위에 세운다. face(접선 방향)를 바라본다(-y 가 정면)."""
    d = Vector(d).normalized(); f = Vector(face) if face is not None else Vector((0, -1, 0)); f = f - d * f.dot(d)
    if f.length < 1e-4:
        f = Vector((1, 0, 0)) - d * d.x
    y = -f.normalized(); x = y.cross(d)
    e.rotation_mode = "QUATERNION"; e.rotation_quaternion = Matrix((x, y, d)).transposed().to_quaternion(); e.location = d * (r + h)


def direc(x, y):
    """꼭대기(0,0,1)에서 옆으로 x, 앞뒤로 y (표면 거리)만큼 간 곳의 방향"""
    a = math.hypot(x, y) / RP
    if a < 1e-6:
        return Vector((0, 0, 1))
    s = math.sin(a) / math.hypot(x, y); return Vector((x * s, y * s, math.cos(a)))


# ------------------------------------------------------------------ 핀 주민
def body_white(stripe):
    """흰 핀 몸통 + 목 줄무늬 2개 (한복 없음)"""
    me = F.body_mesh((252, 252, 248), (252, 252, 248)); me.materials[3] = W.mat((252, 252, 248), .28, .5); me.materials[4] = W.mat(stripe, .35, .4)
    for i in (1, 2):
        me.materials[i] = W.mat((252, 252, 248), .28, .5)
    return me


def gear(kind):
    """머리 장식. (메시, 붙이는 높이)"""
    b = F.B(); hz = F.HEAD_Z
    if kind == "helmet":         # 노란 안전모
        y = W.mat((255, 200, 40), .35, .4); b.ball((0, 0, .364), (.054, .054, .040), y); b.cone((0, -.012, .356), .064, .062, .007, y); b.cube((0, 0, .392), (.014, .088, .018), y)
    elif kind == "band":         # 주황 머리띠
        o = W.mat(W.ORANGE, .6); b.cone((0, 0, .352), .0505, .0485, .016, o); b.cube((.020, .050, .350), (.020, .030, .010), o, (R(-20), 0, R(20))); b.cube((-.016, .052, .342), (.018, .030, .010), o, (R(-35), 0, R(-15)))
    elif kind == "ribbon":       # 분홍 리본
        p = W.mat((255, 110, 150), .5)
        for k in (-1, 1):
            b.ball((.024 * k, -.008, .402), (.022, .010, .016), p, (0, R(22 * k), 0))
        b.ball((0, -.012, .401), (.009, .009, .009), p)
    elif kind == "beanie":       # 초록 털모자
        g = W.mat((60, 170, 130), .9); b.ball((0, 0, .366), (.052, .052, .042), g); b.cone((0, 0, .352), .0545, .0535, .020, W.mat((245, 245, 245), .9)); b.ball((0, 0, .412), (.014, .014, .014), W.mat((245, 245, 245), .9))
    elif kind == "cap":          # 파란 야구모자
        c = W.mat((50, 110, 230), .6); b.ball((0, 0, .364), (.0525, .0525, .036), c); b.cube((0, -.066, .358), (.070, .050, .008), c, (R(6), 0, 0))
    elif kind == "grandpa":      # 흰 수염·눈썹 + 동그란 안경 + 베레모
        w = W.mat((236, 238, 244), .9); r = W.mat((120, 84, 60), .8)
        b.ball((0, .004, .384), (.056, .054, .020), r); b.ball((0, .004, .404), (.008, .008, .008), r)
        for x, z, s in ((0, hz - .046, .022), (-.018, hz - .036, .017), (.018, hz - .036, .017), (0, hz - .068, .014)):
            b.ball((x, -F._rad(max(.24, z)) - .004, z), (s, s * .55, s), w)
        for k in (-1, 1):
            b.ball((.013 * k, -F._rad(hz - .012) - .004, hz - .0135), (.014, .006, .0055), w, (0, R(14 * k), 0))
            b.ball((.020 * k, -.0455, hz + .027), (.013, .006, .0055), w, (0, R(-12 * k), 0))
    return b.done("gear_" + kind)


class Pin(F.PinFolk):
    def __init__(self, i, kind, stripe=(206, 46, 52)):
        self.i = i; self.root = W.empty(f"bw{i}", (0, 0, -99)); self.tilt = W.empty(f"bwt{i}", (0, 0, 0), self.root); self.kind = kind
        F.obj(f"bwb{i}", body_white(stripe), self.tilt); am = F.arm_mesh((252, 252, 248)); self.arm = {k: F.obj(f"bwa{i}{k}", am, self.tilt, (.047 * k, -.004, .196)) for k in (-1, 1)}
        for a in self.arm.values():
            a.scale = (1.25,) * 3
        self.hat = F.obj(f"bwh{i}", gear(kind), self.tilt); self.hz = 0; self.hat_kind = kind; self.faces = {}
        for k in F.KINDS:
            if k not in F._F:
                F._F[k] = F.face_mesh(k)
            self.faces[k] = F.obj(f"bwf{i}{k}", F._F[k], self.tilt)
        self.cane = None
        if kind == "grandpa":
            b = F.B(); m = W.mat((120, 78, 50), .5); b.tube([(0, 0, -.20), (0, 0, .0), (0, -.012, .014), (0, -.030, .014), (0, -.038, .002)], .0055, m); self.cane = F.obj(f"cane{i}", b.done("cane"), self.tilt, (-.098, -.055, .205))
        self.set_face("firm"); self.arms(8, 8)

    def hide(self):
        self.root.location = (0, 0, -99)


def _dark(nt, L, tc, vm, no, ramp, mix, kind):
    """검은 바탕 하늘들"""
    N = nt.nodes.new

    def ma(op, a, b=None, clamp=False):
        m = N("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                L.new(v, m.inputs[i])
        return m.outputs[0]

    def add(a, fac, col, g=1.0):                 # a + col * fac * g
        m = N("ShaderNodeMixRGB"); m.blend_type = "ADD"; m.inputs[2].default_value = W.srgb(col); L.new(a, m.inputs[1]); L.new(ma("MULTIPLY", fac, g), m.inputs[0]); m.inputs[0].default_value = 1; return m.outputs[0]

    def noise(scale, detail=6, dist=.6, seed=0.0):
        n = N("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["W"].default_value = seed; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Distortion"].default_value = dist; L.new(vm.outputs["Vector"], n.inputs["Vector"]); return n.outputs["Fac"]

    def rng(v, a, b):                            # a..b → 0..1
        m = N("ShaderNodeMapRange"); m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b; m.interpolation_type = "SMOOTHSTEP"; L.new(v, m.inputs["Value"]); return m.outputs["Result"]
    c = N("ShaderNodeCombineXYZ"); c.name = "halodir"; c.inputs[1].default_value = .8; c.inputs[2].default_value = .6
    dt = N("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; L.new(tc.outputs["Generated"], dt.inputs[0]); L.new(c.outputs[0], dt.inputs[1]); dot = dt.outputs["Value"]
    puff = rng(noise(1.7, 7, .7, 2.0), .40, .72)
    if kind == "horizon":
        a = ramp([(0, (255, 70, 24)), (.20, (190, 22, 18)), (.36, (64, 8, 14)), (.60, (14, 5, 10)), (1, (4, 3, 7))]).outputs[0]; return _node(nt, L, add(a, puff, (70, 16, 18), .55))
    if kind == "crack":
        a = ramp([(0, (96, 14, 12)), (.30, (30, 7, 11)), (1, (7, 4, 8))]).outputs[0]; a = add(a, puff, (40, 22, 26), .8)
        v = noise(1.0, 4, 1.0, 7.0); r = ma("ABSOLUTE", ma("SUBTRACT", v, .5)); msk = rng(noise(.7, 2, 0, 3.0), .34, .56); thin, wide = ma("MULTIPLY", rng(r, .010, .0), msk), ma("MULTIPLY", rng(r, .085, .0), msk)
        return _node(nt, L, add(add(a, wide, (190, 14, 10), .42), thin, (255, 96, 40), 1.3))
    if kind == "halo":
        a = ramp([(0, (120, 14, 12)), (.24, (34, 6, 10)), (1, (5, 3, 7))]).outputs[0]; a = add(a, puff, (34, 12, 16), .8); h = rng(dot, .79, .945)
        ray = rng(noise(2.6, 3, .2, 4.0), .42, .62); return _node(nt, L, add(add(a, ma("POWER", h, 2.2), (196, 14, 10), .70), ma("MULTIPLY", ma("POWER", h, 2.0), ray), (255, 84, 30), .30))
    a = ramp([(0, (110, 12, 12)), (.26, (32, 6, 10)), (1, (6, 4, 8))]).outputs[0]; big = rng(noise(1.1, 8, 1.4, 11.0), .38, .70); a = add(a, big, (74, 30, 34), .9)       # storm
    b = N("ShaderNodeValue"); b.name = "bolt"; b.outputs[0].default_value = 1.0
    r = ma("ABSOLUTE", ma("SUBTRACT", noise(.8, 6, .5, 21.0), .5)); msk = rng(noise(.8, 2, 0, 33.0), .44, .54); bolt = ma("MULTIPLY", rng(r, .0032, .0), msk); gl = ma("MULTIPLY", rng(r, .075, .0), msk)
    return _node(nt, L, add(add(a, ma("MULTIPLY", gl, b.outputs[0]), (200, 14, 16), .34), ma("MULTIPLY", bolt, b.outputs[0]), (255, 120, 100), 1.6))


BOLT = [None]                  # 시안용: 번개 밝기를 고정


class _node:
    """mix() 가 쓰는 .outputs[0] 모양으로 감싼다"""
    def __init__(self, nt, L, out):
        self.outputs = [out]


def world_sky(kind="red"):
    """세계(하늘) 노드. 돌려주는 함수 set(k, t): k 0 파란 하늘 → 1 종말 하늘
    kind  red 전체가 빨강 / horizon 검은 하늘 + 붉은 지평선 / crack 검은 먹구름 + 붉은 균열 / halo 검은 하늘 + 볼 뒤 붉은 빛 / storm 검은 폭풍 구름 + 붉은 번개
    set.halo(방향) 으로 떨어지는 볼의 방향을 알려 준다(halo, storm)."""
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; L = nt.links
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
    mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs["From Min"].default_value = -.35; mp.inputs["From Max"].default_value = .9; L.new(sp.outputs["Z"], mp.inputs["Value"])

    def ramp(cols):
        r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        while len(e) < len(cols):
            e.new(.5)
        for q, (p, c) in zip(e, cols):
            q.position = p; q.color = W.srgb(c)
        L.new(mp.outputs["Result"], r.inputs["Fac"]); return r
    day = ramp([(0, (214, 240, 255)), (.35, (150, 210, 250)), (1, (70, 140, 235))]); red = ramp([(0, (255, 132, 62)), (.26, (222, 46, 40)), (.56, (138, 16, 42)), (1, (46, 6, 32))])
    # 구름: 옆으로 긴 결
    vm = nt.nodes.new("ShaderNodeMapping"); vm.inputs["Scale"].default_value = (1.6, 1.6, 5.5); L.new(tc.outputs["Generated"], vm.inputs["Vector"])
    no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.5; no.inputs["Detail"].default_value = 5; no.inputs["Distortion"].default_value = .5; L.new(vm.outputs["Vector"], no.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .50; cr.color_ramp.elements[1].position = .68; L.new(no.outputs["Fac"], cr.inputs["Fac"])

    def mix(a, b, fac=None):
        m = nt.nodes.new("ShaderNodeMixRGB")
        L.new(a, m.inputs[1])
        if isinstance(b, tuple):
            m.inputs[2].default_value = W.srgb(b)
        else:
            L.new(b, m.inputs[2])
        if fac is not None:
            L.new(fac, m.inputs[0])
        return m
    half = nt.nodes.new("ShaderNodeMath"); half.operation = "MULTIPLY"; half.inputs[1].default_value = .62; L.new(cr.outputs["Color"], half.inputs[0])
    d2 = mix(day.outputs[0], (255, 255, 255), half.outputs[0]); r2 = mix(red.outputs[0], (255, 120, 60), half.outputs[0]) if kind == "red" else _dark(nt, L, tc, vm, no, ramp, mix, kind); fin = mix(d2.outputs[0], r2.outputs[0]); 
    # 카메라에는 진한 하늘, 물체를 비추는 빛은 채도를 낮춘 하늘 (흰 핀이 분홍으로 물들지 않게)
    lp = nt.nodes.new("ShaderNodeLightPath"); soft = mix(fin.outputs[0], (226, 200, 196)); soft.inputs[0].default_value = .55 if kind == "red" else .10; sel = mix(soft.outputs[0], fin.outputs[0], lp.outputs["Is Camera Ray"]); L.new(sel.outputs[0], bg.inputs["Color"])

    def set_(k, t=0.0, strength=1.0):
        fin.inputs[0].default_value = k; vm.inputs["Location"].default_value = (t * .05, 0, t * .02); bg.inputs["Strength"].default_value = strength
        if kind == "storm":
            nt.nodes["bolt"].outputs[0].default_value = BOLT[0] if BOLT[0] is not None else max(0, math.sin(t * 9.1) * math.sin(t * 5.3 + 1)) ** 3 * 2.2

    def halo(d):
        if "halodir" in nt.nodes:
            d = Vector(d).normalized(); c = nt.nodes["halodir"]
            for i in range(3):
                c.inputs[i].default_value = d[i]
    set_.halo = halo; return set_


class Runner(Pin):
    """떼로 달리는 핀 (표정 하나, 메시 공유)"""
    _S = {}

    def __init__(self, i, kind):
        S = Runner._S; self.i = i; self.kind = kind; self.root = W.empty(f"rn{i}", (0, 0, -99)); self.tilt = W.empty(f"rnt{i}", (0, 0, 0), self.root)
        if "body" not in S:
            S["body"] = body_white((206, 46, 52)); S["arm"] = F.arm_mesh((252, 252, 248))
        if kind not in S:
            S[kind] = gear(kind)
        if "wow" not in F._F:
            F._F["wow"] = F.face_mesh("wow")
        F.obj(f"rnb{i}", S["body"], self.tilt); self.arm = {k: F.obj(f"rna{i}{k}", S["arm"], self.tilt, (.047 * k, -.004, .196)) for k in (-1, 1)}; F.obj(f"rnh{i}", S[kind], self.tilt); F.obj(f"rnf{i}", F._F["wow"], self.tilt)
        for a in self.arm.values():
            a.scale = (1.25,) * 3

    def set_face(self, k):
        pass
