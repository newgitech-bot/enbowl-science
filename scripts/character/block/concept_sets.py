"""새 장소·등장인물 시안. blender -b -P concept_sets.py -- OUT_DIR  (또는 python concept_sets.py OUT_DIR)"""
import math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa
import sets as S   # noqa
R = math.radians
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
W.make_textures()
ps = S.proshop(); lb = S.lab(); gm = S.gym(); cz = S.cosmic()

def pose_wave(J):
    J["shR"].rotation_euler = (0, R(150), 0)
def pose_point(J, ang=-80):
    J["shL"].rotation_euler = (R(ang), 0, 0)
def pose_hold(J):
    for s in ("shL", "shR"): J[s].rotation_euler = (R(-40), 0, 0)

# 프로샵: 지공사 + 앤볼
A = S.person("proshop", (39.45, 1.3, 0), R(-25), "focus"); pose_point(A, -60)
B = S.person("enbowl", (40.5, 0.7, 0), R(20), "wow")
b = W.ball((255, 140, 40)); S.hold(B, b, "R", (0, -0.12, -0.1)); B["shR"].rotation_euler = (R(-60), 0, 0)
# 연구실: 연구원 + 프로 선수(힘판 위)
x, y, z = lb["spots"]["plate"]; P = S.person("pro", (x, y, 0), 0, "focus")
P["legL"].rotation_euler = (R(25), 0, 0); P["legR"].rotation_euler = (R(-30), 0, 0); P["hips"].rotation_euler = (R(-12), 0, 0)
Q = S.person("researcher", (70.75, 1.2, 0), R(25), "smile"); pose_point(Q, -70)
Q2 = S.person("veteran", (69.25, 1.3, 0), R(-25), "happy")
# 트레이닝실: 치료사 + 앤볼(매트 스트레칭) + 코치
T = S.person("physio", (100.65, 1.3, 0), R(25), "smile"); pose_hold(T)
E = S.person("enbowl", (99.9, 2.5, 0), 0, "nervous")
E["legL"].rotation_euler = (R(50), 0, 0); E["legR"].rotation_euler = (R(-50), 0, 0); E["root"].location.z = -0.05
E["shL"].rotation_euler = (0, R(-160), 0); E["shR"].rotation_euler = (0, R(160), 0)
C = S.person("coach", (99.2, 1.1, 0), R(-25), "focus"); pose_point(C, -90)
# 코스믹: 루키 + 아이 + 앤볼
xs = cz["lanes"]; mid = xs[1]
K = S.person("rookie", (mid + 0.18, -3.6, 0), 0, "happy"); pose_wave(K)
K2 = S.person("kid", (mid - 0.7, -4.2, 0), 0, "wow"); pose_wave(K2)
E2 = S.person("enbowl", (mid + 1.0, -4.1, 0), 0, "happy"); E2["shL"].rotation_euler = (0, R(-150), 0)
for xx in xs: W.pin_set(xx, f"c{xx}")
W.lights_world()
S._fill_light((cz['lanes'][1], -7.5, 2.2), 260, color=(0.85, 0.7, 1.0))
cam = W.camera(); sc = W.setup_render(720, 1280, int(os.environ.get("SPP", 24)))
shots = [("proshop", ((40.3, -2.2, 1.4), (40.0, 3.0, 1.0), 26)), ("lab", ((70.0, -1.6, 1.5), (70.0, 3.0, 1.1), 26)),
         ("gym", ((100.0, -1.8, 1.5), (100.0, 3.0, 0.9), 26)), ("cosmic", ((cz["lanes"][1] + 0.5, -8.6, 1.6), (cz["lanes"][1], -2.0, 1.0), 26))]
only = os.environ.get("ONLY")
for name, (loc, tgt, lens) in shots:
    if only and name not in only.split(","): continue
    W.look(cam, loc, tgt, lens)
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True); print("saved", name, flush=True)
