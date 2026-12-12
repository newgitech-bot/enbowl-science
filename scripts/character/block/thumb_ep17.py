"""EP.17 릴스 썸네일(인스타 표지) 합성.
재료: anim_ep17.py 의 thumb 모드가 만든 bg.png(정비표 위 학사모 앤볼) + face.png(놀란 앤볼, 배경 투명)
사용법: python scripts/character/block/thumb_ep17.py MAT_DIR OUT.jpg
프로필 격자는 가운데 3:4(y 240~1680)만 보이므로 글자·캐릭터를 그 안에 둔다.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from brand import font, ORANGE, WHITE  # noqa: E402

W, H = 1080, 1920
NAVY = (32, 36, 72)
YEL = (255, 214, 60)
mat, out = Path(sys.argv[1]), sys.argv[2]

bg = Image.open(mat / "bg.png").convert("RGB")
im = Image.new("RGB", (W, H), (24, 26, 48))
im.paste(bg, (0, 330))
# 위쪽 글자 자리 어둡게 (그라데이션)
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
for y in range(0, 900):
    a = int(225 * max(0.0, min(1.0, (900 - y) / 520)))
    od.line((0, y, W, y), fill=(18, 20, 44, a))
for y in range(1250, H):
    a = int(170 * min(1.0, (y - 1250) / 300))
    od.line((0, y, W, y), fill=(18, 20, 44, a))
im = Image.alpha_composite(im.convert("RGBA"), ov)
d = ImageDraw.Draw(im)


def stroke_text(xy, parts, size, anchor_center=True):
    """parts: [(글자, 색)] 한 줄"""
    f = font("Black", size)
    total = sum(d.textlength(t, font=f) for t, _ in parts)
    x = (W - total) / 2 if anchor_center else xy[0]
    for t, c in parts:
        d.text((x, xy[1]), t, font=f, fill=c, stroke_width=max(6, size // 12), stroke_fill=NAVY)
        x += d.textlength(t, font=f)


stroke_text((0, 290), [("대회 오일 정비표", WHITE)], 96)
stroke_text((0, 410), [("40", YEL), (" · ", WHITE), ("28.1", YEL), (" · ", WHITE), ("4.29", YEL)], 136)
stroke_text((0, 580), [("무슨 뜻일까요?", WHITE)], 104)

# 칩: 1레인 · 2레인 · 원페어
chips = [("길이", (96, 100, 120)), ("총량", (96, 100, 120)), ("비율", ORANGE)]
f = font("Black", 50)
x = 70
y = 1290
for t, c in chips:
    w = d.textlength(t, font=f) + 64
    d.rounded_rectangle((x, y, x + w, y + 92), radius=46, fill=c, outline=WHITE, width=5)
    d.text((x + 32, y + 18), t, font=f, fill=WHITE)
    x += w + 18
d.text((72, 1405), "KBA 40 케겔 정비표 분석", font=font("Bold", 46), fill=WHITE, stroke_width=5, stroke_fill=NAVY)

# 앤볼은 bg.png 안에 있다 (정비표 위 학사모 앤볼)
im.convert("RGB").save(out, quality=92)
print("saved", out)
