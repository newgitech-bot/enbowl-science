"""EP.27 새해 인사 썸네일: 볼링공 해가 봉우리 사이에 뜬 장면(원본 프레임) + 2027 새해 인사.
사용법: python scripts/character/block/thumb_ep27.py FRAME.png OUT.jpg   (글자는 가운데 3:4, y 240~1680 안)"""
import sys
from pathlib import Path

from PIL import Image

src, out = sys.argv[1], sys.argv[2]
sys.argv = ["x"]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compose as C  # noqa: E402

im = Image.open(src).convert("RGBA").resize((1080, 1920))
for text, size, y in (("*2027*", 190, 235), ("새해 복 많이 받으세요", 84, 455)):
    t = C.greet_line(text, size, 980)
    im.alpha_composite(t, ((1080 - t.width) // 2, y - 40))
im.convert("RGB").save(out, quality=92)
