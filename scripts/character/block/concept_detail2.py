"""시안 2: 볼 리턴기 앞에서 핸드드라이어에 손 대는 1인칭 (절망편 1번 장면). python concept_detail2.py OUT.png"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa
import detail as D  # noqa
R = math.radians
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
HH = 7.5
xs = W.alley(n=30, npc=False, H=HH, theme="white")
for x in xs:
    D.pin_set_hd(x, tag=str(x)); D.pinsetter(x)
BR = D.ball_return((1.0, -3.9, 0))
P = D.person_hd((2.15, -1.9, 0), R(200), shirt=(46, 110, 200), kind="smile")    # 옆 레인 볼러 (핀 쪽을 봄)
P["shR"].rotation_euler = (R(-30), 0, 0); P["elR"].rotation_euler = (R(-60), 0, 0)
P2 = D.person_hd((-2.1, -1.2, 0), R(180), shirt=(230, 80, 90), pants=(60, 60, 70), hair=(90, 60, 40), cap=(40, 40, 50))
cam = W.camera(26)
W.look(cam, (0.92, -5.95, 1.42), (1.05, -3.2, 0.25), 26)
bpy.context.view_layer.update()
inv = cam.matrix_world.inverted()
dry = BR["dryer"].matrix_world.translation
for side, dx in ((1, 0.07), (-1, -0.07)):
    w = inv @ (dry + Vector((dx, -0.16, 0.24)))          # 손목: 송풍구 앞쪽 위
    el = inv @ (dry + Vector((dx * 2.6, -0.62, 0.36)))   # 팔꿈치: 몸 쪽 (화면 밖)
    fd = (inv.to_3x3() @ Vector((-dx * 0.4, 0.85, -0.45))).normalized()     # 손가락: 앞·아래
    bd = (inv.to_3x3() @ Vector((0, 0.2, 1.0))).normalized()               # 손등: 위
    D.fp_arm(cam, w, fd, bd, el, side=side, grip=0.15, thumb=0.15, guard=(side == 1), name=f"arm{side}")
W.lights_world(H=HH, width=len(xs) * W.PITCH + 8, white=True)
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("saved", out, flush=True)
if os.environ.get("CLOSE"):
    for o in bpy.data.objects:
        q = o
        while q.parent:
            q = q.parent
        if q == cam and o != cam:
            o.hide_render = True
    sc.render.resolution_x, sc.render.resolution_y = 864, 1080
    W.look(cam, (2.1, -6.0, 1.5), (1.0, -3.7, 0.25), 32)
    sc.render.filepath = out.replace(".png", "_br.png"); bpy.ops.render.render(write_still=True)
    P["root"].rotation_euler.z = R(15); P["shR"].rotation_euler = (R(-20), 0, R(10)); P["elR"].rotation_euler = (R(-70), 0, 0)
    W.look(cam, (2.75, -3.75, 1.25), (2.15, -1.9, 0.8), 40)
    sc.render.filepath = out.replace(".png", "_p.png"); bpy.ops.render.render(write_still=True)
