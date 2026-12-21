"""볼링장 디테일 확인용 정지 화면. python concept_plus.py OUT_DIR [레인 수]
world.alley() 기본값(검정 바닥, 이어진 어프로치, 리턴기, 뒷공간, 새 핀, 파인 볼)을 그대로 렌더한다."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W   # noqa: E402
import sets as S    # noqa: E402

R = math.radians
out = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 30
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
xs = W.alley(n)
for x in xs:
    if abs(x) <= 2 * W.PITCH + 0.01:
        W.pin_set(x, f"p{x}")
A = S.person("enbowl", (0.1, -3.2, 0), R(14), "happy")
B = S.person("coach", (1.3, -2.9, 0), R(-28), "smile")
A["shR"].rotation_euler = (R(-62), 0, R(6))
A["shL"].rotation_euler = (R(-50), 0, R(-30))
b = W.ball()
b.parent = A["root"]
b.location = (0.06, -0.47, 0.6)
b.rotation_euler = (R(-20), 0, R(15))
W.lights_world()
cam = W.camera()
sc = W.setup_render(int(os.environ.get("RW", 540)), int(os.environ.get("RH", 960)), int(os.environ.get("SAMPLES", 28)))
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.color_mode = "RGB"
for name, loc, tgt, lens in (("front", (-0.75, -5.3, 1.1), (0.25, -3.2, 0.8), 40),
                             ("back", (2.6, -1.0, 2.3), (-0.4, -10.5, 0.6), 22),
                             ("pins", (-0.95, W.L - 3.6, 0.6), (0.15, W.L - 0.6, 0.28), 38)):
    W.look(cam, loc, tgt, lens)
    sc.render.filepath = os.path.join(out, f"alley_{name}.jpg")
    bpy.ops.render.render(write_still=True)
    print("saved", name, flush=True)
