"""8등신 모델 헤어스타일 시안. python concept_hair.py OUT_DIR"""
import math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa
import detail as D  # noqa
from world import box, R
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
HR = (34, 30, 30)


def strip_hair(J):
    # person_hd 가 만든 기본 머리(납작 뚜껑 + 뒷머리)를 지운다: head 자식 중 머리색 상자
    for o in list(J["head"].children):
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name == str((HR, 0.7, 0.0, 0.0)):
            bpy.data.objects.remove(o, do_unlink=True)


def h1(H, hz):   # 투블럭: 옆은 짧게, 위는 볼륨 + 앞머리 살짝 올림
    box((0, 0.01, hz + 0.155), (0.2, 0.21, 0.08), HR, 0.03, P=H)
    box((0, -0.085, hz + 0.18), (0.18, 0.06, 0.06), HR, 0.025, rot=(R(-20), 0, 0), P=H)
    for k in (-1, 1):
        box((0.102 * k, 0.03, hz + 0.08), (0.012, 0.16, 0.1), (70, 64, 62), 0.004, P=H)
    box((0, 0.112, hz + 0.06), (0.19, 0.012, 0.16), (70, 64, 62), 0.004, P=H)


def h2(H, hz):   # 덮머리: 앞머리 이마 덮음
    box((0, 0.01, hz + 0.14), (0.225, 0.235, 0.07), HR, 0.03, P=H)
    box((0, -0.1, hz + 0.09), (0.215, 0.05, 0.07), HR, 0.02, P=H)
    for k in (-1, 1):
        box((0.108 * k, 0.03, hz + 0.06), (0.02, 0.18, 0.14), HR, 0.008, P=H)
    box((0, 0.11, hz + 0.04), (0.215, 0.03, 0.2), HR, 0.01, P=H)


def h3(H, hz):   # 가르마 넘김: 한쪽으로 넘긴 앞머리
    box((0, 0.01, hz + 0.145), (0.215, 0.225, 0.07), HR, 0.03, P=H)
    box((0.03, -0.09, hz + 0.16), (0.15, 0.06, 0.06), HR, 0.025, rot=(0, R(-12), 0), P=H)
    box((-0.05, -0.002, hz + 0.183), (0.006, 0.2, 0.01), (90, 80, 76), 0.002, P=H)
    for k in (-1, 1):
        box((0.106 * k, 0.03, hz + 0.08), (0.016, 0.17, 0.11), HR, 0.006, P=H)
    box((0, 0.11, hz + 0.05), (0.21, 0.025, 0.18), HR, 0.008, P=H)


def h4(H, hz):   # 짧은 스포츠머리: 두피에 붙은 짧은 머리
    box((0, 0.01, hz + 0.125), (0.208, 0.228, 0.03), HR, 0.012, P=H)
    for k in (-1, 1):
        box((0.102 * k, 0.03, hz + 0.08), (0.008, 0.17, 0.08), HR, 0.003, P=H)
    box((0, 0.112, hz + 0.07), (0.2, 0.008, 0.12), HR, 0.003, P=H)


def h5(H, hz):   # 뽀글 파마: 작은 정육면체 송이
    import random
    random.seed(3)
    for i in range(5):
        for j in range(5):
            x, y = -0.09 + i * 0.045, -0.08 + j * 0.045
            box((x, y, hz + 0.15 + random.uniform(-0.01, 0.015)), (0.05, 0.05, 0.05), HR, 0.015, P=H)
    for k in (-1, 1):
        for j in range(4):
            box((0.11 * k, -0.04 + j * 0.05, hz + 0.09), (0.04, 0.05, 0.06), HR, 0.015, P=H)
    for i in range(4):
        box((-0.07 + i * 0.047, 0.115, hz + 0.08), (0.05, 0.04, 0.07), HR, 0.015, P=H)


def h6(H, hz):   # 포니테일 (여성 조연용)
    box((0, 0.01, hz + 0.14), (0.218, 0.23, 0.06), (90, 56, 36), 0.025, P=H)
    box((0, -0.098, hz + 0.1), (0.21, 0.04, 0.05), (90, 56, 36), 0.015, P=H)
    for k in (-1, 1):
        box((0.107 * k, 0.03, hz + 0.05), (0.02, 0.18, 0.16), (90, 56, 36), 0.008, P=H)
    box((0, 0.118, hz + 0.07), (0.2, 0.03, 0.18), (90, 56, 36), 0.01, P=H)
    box((0, 0.14, hz + 0.11), (0.05, 0.03, 0.04), (230, 70, 90), 0.01, P=H)
    box((0, 0.16, hz - 0.02), (0.06, 0.05, 0.2), (90, 56, 36), 0.02, rot=(R(-12), 0, 0), P=H)


STY = [("투블럭", h1), ("덮머리", h2), ("가르마", h3), ("짧은 스포츠", h4), ("뽀글 파마", h5), ("포니테일", h6)]
for i, (nm, fn) in enumerate(STY, 1):
    bpy.ops.wm.read_factory_settings(use_empty=True); W._m.clear()
    J = D.person_hd((0, 0, 0), 0, hair=HR, shirt=(46, 110, 200))
    strip_hair(J)
    fn(J["head"], J["hz"])
    box((0, 0.5, -0.05), (8, 8, 0.1), (206, 212, 222), 0); box((0, 2.2, 2), (8, 0.1, 5), (196, 204, 218), 0)
    W.lights_world(sun=0.9, sky=0.35)
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA"]:
        bpy.data.objects.remove(o)
    ld = bpy.data.lights.new("key", "AREA"); ld.size = 2; ld.energy = 180
    lo = bpy.data.objects.new("key", ld); lo.location = (-1.2, -2.2, 2.6); W.coll().objects.link(lo); lo.rotation_euler = (R(50), 0, R(-30))
    cam = W.camera(60)
    W.look(cam, (0.45, -1.35, 1.62), (0, 0, 1.52), 60)
    sc = W.setup_render(480, 480, 24); sc.render.filepath = os.path.join(out, f"h{i}.png")
    bpy.ops.render.render(write_still=True); print("saved", i, flush=True)
