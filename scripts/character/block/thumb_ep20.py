"""EP.20 릴스 썸네일(인스타 표지) 합성.
재료: anim_ep20.py 의 thumb 모드가 만든 bg.png(구역 띠가 깔린 레인 + 놀란 앤볼)
사용법: python scripts/character/block/thumb_ep20.py MAT_DIR OUT.jpg
프로필 격자는 가운데 3:4(y 240~1680)만 보이므로 글자·캐릭터를 그 안에 둔다.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from brand import font, ORANGE, WHITE  # noqa: E402

W, H = 1080, 1920
NAVY = (32, 36, 72)
YEL = (255, 214, 60)
mat, out = Path(sys.argv[1]), sys.argv[2]

bg = Image.open(mat / "bg.png").convert("RGB")
im = bg.copy()
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
for y in range(0, 900):
    a = int(220 * max(0.0, min(1.0, (900 - y) / 560)))
    od.line((0, y, W, y), fill=(18, 20, 44, a))
for y in range(1250, H):
    a = int(170 * min(1.0, (y - 1250) / 300))
    od.line((0, y, W, y), fill=(18, 20, 44, a))
im = Image.alpha_composite(im.convert("RGBA"), ov)
d = ImageDraw.Draw(im)


def stroke_text(y, parts, size):
    f = font("Black", size)
    total = sum(d.textlength(t, font=f) for t, _ in parts)
    x = (W - total) / 2
    for t, c in parts:
        d.text((x, y), t, font=f, fill=c, stroke_width=max(6, size // 12), stroke_fill=NAVY)
        x += d.textlength(t, font=f)


stroke_text(290, [("브런스윅 정비표", WHITE)], 100)
stroke_text(420, [("43", YEL), (" · ", WHITE), ("24.17", YEL), (" · ", WHITE), ("5.2", YEL)], 136)
stroke_text(590, [("어디부터 볼까요?", WHITE)], 100)

chips = [("종류·오일량", (96, 100, 120)), ("길이", (96, 100, 120)), ("보드별", (96, 100, 120)), ("비율", ORANGE)]
f = font("Black", 46)
x, y = 64, 1440
for t, c in chips:
    w = d.textlength(t, font=f) + 56
    d.rounded_rectangle((x, y, x + w, y + 88), radius=44, fill=c, outline=WHITE, width=5)
    d.text((x + 28, y + 18), t, font=f, fill=WHITE)
    x += w + 14
d.text((70, 1550), "5단계로 읽는 법", font=font("Bold", 46), fill=WHITE, stroke_width=5, stroke_fill=NAVY)
im.convert("RGB").save(out, quality=92)
print("saved", out)
