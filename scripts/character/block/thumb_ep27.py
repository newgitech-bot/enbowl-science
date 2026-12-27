"""EP.27 '핀들의 세배' 썸네일: 떠오르는 새해 아래 다 같이 세배하는 장면 + 제목.
재료 프레임: TZ_=1.21 SET=yard python anim_ep27.py TIMELINE OUT 684  (글자 자리를 넓히려고 카메라를 살짝 위로)
사용법: python scripts/character/block/thumb_ep27.py FRAME.png OUT.jpg   (글자는 가운데 3:4, y 240~1680 안)"""
import sys
from pathlib import Path

from PIL import Image

src, out = sys.argv[1], sys.argv[2]
sys.argv = ["x"]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compose as C  # noqa: E402

im = Image.open(src).convert("RGBA").resize((1080, 1920))
for text, size, y in (("새해 첫날부터 넘어졌어요", 62, 246), ("핀들의 *세배*", 150, 322)):
    t = C.greet_line(text, size, 980)
    im.alpha_composite(t, ((1080 - t.width) // 2, y - 40))
im.convert("RGB").save(out, quality=92)
