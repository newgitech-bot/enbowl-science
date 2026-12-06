"""고디테일 시안 정지 화면: 1인칭 손 + 볼 리턴기 + 옆 레인 볼러. python concept_detail.py OUT.png"""
import math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa
import detail as D  # noqa
R = math.radians
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
HH = 7.5
xs = W.alley(n=30, npc=False, H=HH, theme="white")
for x in xs:
    D.pin_set_hd(x, tag=str(x))
    D.pinsetter(x)
D.ball_return((1.0, -4.1, 0))

# 옆 레인 볼러: 볼을 가슴에 들고 '먼저 치세요' 손짓
P = D.person_hd((2.1, -1.6, 0), R(32), shirt=(46, 110, 200), pants=(52, 54, 64), hair=(36, 30, 28), kind="smile")
P["shL"].rotation_euler = (R(-20), 0, R(-8)); P["elL"].rotation_euler = (R(-75), 0, 0)
P["shR"].rotation_euler = (R(-40), R(0), R(30)); P["elR"].rotation_euler = (R(-50), R(0), R(-40))
hb = D.ball_hd((150, 30, 160), swirl=(240, 120, 220), name="pb")
bpy.context.view_layer.update()
hb.location = P["handL"]["root"].matrix_world.translation + __import__("mathutils").Vector((0.0, -0.13, -0.02))

cam = W.camera(24)
W.look(cam, (0.0, -5.6, 1.5), (1.05, -1.2, 0.62), 24)
from mathutils import Vector
C = Vector((0.05, -0.3, -0.66))          # 볼 중심 (카메라 좌표)
r = 0.115
myb = D.ball_hd((24, 26, 34), swirl=(255, 114, 0), name="myball")
myb.parent = cam; myb.location = C
up = Vector((0, 0.55, 0.83)).normalized()  # 구멍이 향할 방향 (위·나 쪽)
myb.rotation_euler = (-up).to_track_quat("Y", "Z").to_euler()   # 볼의 -y(구멍) 를 up 쪽으로
myb.rotation_euler = up.to_track_quat("-Y", "Z").to_euler()
fing = C + up * r                        # 손가락 구멍 근처
D.fp_arm(cam, fing + Vector((0.015, 0.05, 0.085)), (-0.05, -0.55, -0.83), (0.1, 0.83, -0.55),
         (0.34, -0.6, 0.0), side=1, grip=0.55, thumb=0.5, guard=True, name="armR")
D.fp_arm(cam, C + Vector((-0.12, -0.11, 0.04)), (0.6, -0.2, -0.78), (-0.2, -0.95, 0.1),
         (-0.4, -0.58, 0.1), side=-1, grip=0.35, thumb=0.2, name="armL")

W.lights_world(H=HH, width=len(xs) * W.PITCH + 8, white=True)
sc = W.setup_render(int(os.environ.get("RW", 1080)), int(os.environ.get("RH", 1920)), int(os.environ.get("SPP", 32)))
sc.render.filepath = out
if not os.environ.get("ONLYCLOSE"):
    bpy.ops.render.render(write_still=True)
if os.environ.get("CLOSE") or os.environ.get("ONLYCLOSE"):
    arms_hide = [o for o in bpy.data.objects if o.parent == cam or (o.parent and o.parent.parent == cam)]
    for o in bpy.data.objects:
        p_ = o
        while p_.parent:
            p_ = p_.parent
        if p_ == cam and o != cam:
            o.hide_render = True
    sc.render.resolution_x, sc.render.resolution_y = 864, 1080
    W.look(cam, (3.05, -3.55, 1.35), (2.05, -1.6, 0.92), 38)
    sc.render.filepath = out.replace(".png", "_close.png")
    bpy.ops.render.render(write_still=True)
    if os.environ.get("ONLYCLOSE"):
        sys.exit(0)
    W.look(cam, (2.35, 15.6, 1.1), (0.0, 17.6, 0.25), 34)
    sc.render.filepath = out.replace(".png", "_pins.png")
    bpy.ops.render.render(write_still=True)
print("saved", out, flush=True)
