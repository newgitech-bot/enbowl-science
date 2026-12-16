"""EP.19 'POV : 볼링 희망편' 릴스 썸네일(인스타 표지).
재료: reel.mp4 의 300 점수 모니터 + 두 팔 번쩍 장면 한 장. 위쪽(제목·단계 표시)은 덮는다.
사용법: python scripts/character/block/thumb_ep19.py FRAME.png OUT.jpg
프로필 격자는 가운데 3:4(y 240~1680)만 보이므로 글자를 그 안에 둔다.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from brand import font, ORANGE, WHITE  # noqa: E402

W, H = 1080, 1920
NAVY = (32, 36, 72)
YEL = (255, 214, 60)
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA").resize((W, H))
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
for y in range(0, 640):   # 영상 프레임의 제목·단계 표시까지 덮는다
    od.line((0, y, W, y), fill=(18, 20, 44, int(255 * max(0.0, min(1.0, (640 - y) / 180)))))
for y in range(1300, H):
    od.line((0, y, W, y), fill=(18, 20, 44, int(190 * min(1.0, (y - 1300) / 260))))
im = Image.alpha_composite(im, ov)
d = ImageDraw.Draw(im)


def line(y, parts, size):
    f = font("Black", size)
    x = (W - sum(d.textlength(t, font=f) for t, _ in parts)) / 2
    for t, c in parts:
        d.text((x, y), t, font=f, fill=c, stroke_width=max(6, size // 12), stroke_fill=NAVY)
        x += d.textlength(t, font=f)


line(250, [("POV :", WHITE)], 90)
line(345, [("볼링 ", WHITE), ("희망편", YEL)], 130)
line(510, [("뭘 해도 다 되는 날", WHITE)], 56)
d.text((W / 2, 1520), "퍼펙트까지 가 본 날 있나요?", font=font("Bold", 50), fill=WHITE, anchor="ma",
       stroke_width=5, stroke_fill=NAVY)
im.convert("RGB").save(out, quality=92)
print("saved", out)
