"""'볼링 인커전' 썸네일. 재료: anim_incursion.py 의 24번 프레임(1080x1920).
사용법: python scripts/character/block/thumb_incursion.py FRAME.png OUT.jpg   (글자는 프로필 격자에 보이는 가운데 3:4, y 240~1680 안)"""
import sys
from pathlib import Path

from PIL import Image

src, out = sys.argv[1], sys.argv[2]
sys.argv = ["x"]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compose as C  # noqa: E402

im = Image.open(src).convert("RGBA").resize((1080, 1920))
im.alpha_composite(C.title_card({"kicker": "어벤져스 인커전, 볼링공 버전", "title": "볼링 인커전", "sub": "BOWLING INCURSION"}), (0, 200))
im.convert("RGB").save(out, quality=92)
