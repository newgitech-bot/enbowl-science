"""EP.22 릴스 썸네일(인스타 표지) 합성.
재료: anim_ep22.py 의 thumb 모드가 만든 bg.png(확대 모형: 마디가 꺾인 순간) + face.png(놀란 앤볼, 배경 투명)
사용법: python scripts/character/block/thumb_ep22.py MAT_DIR OUT.jpg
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

bg = Image.open(mat / "bg.png").convert("RGB").transpose(Image.FLIP_LEFT_RIGHT)   # 손가락 모형이 왼쪽에 오게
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


stroke_text((0, 290), [("던지는 순간", WHITE)], 84)
stroke_text((0, 400), [("손가락이 ", WHITE), ("안 빠지면", YEL)], 120)
stroke_text((0, 550), [("가운데 마디", YEL), ("가 위험해요", WHITE)], 96)

# 칩
chips = [("사례 보고", (96, 100, 120)), ("골절 탈구", ORANGE)]
f = font("Black", 50)
x = 70
y = 1470
for t, c in chips:
    w = d.textlength(t, font=f) + 64
    d.rounded_rectangle((x, y, x + w, y + 92), radius=46, fill=c, outline=WHITE, width=5)
    d.text((x + 32, y + 18), t, font=f, fill=WHITE)
    x += w + 18
d.text((72, 1585), "하우스볼은 넣었다 빼 보고 고르기", font=font("Bold", 46), fill=WHITE, stroke_width=5, stroke_fill=NAVY)

# 놀란 앤볼 (오른쪽 아래)
fc = Image.open(mat / "face.png").convert("RGBA")
fc = fc.crop(fc.getbbox())
k = 560 / fc.height
fc = fc.resize((int(fc.width * k), 560), Image.LANCZOS)
sh = Image.new("RGBA", fc.size, (0, 0, 0, 0))
sh.putalpha(fc.split()[3].point(lambda v: int(v * 0.45)))
sh = sh.filter(ImageFilter.GaussianBlur(14))
px, py = W - fc.width - 10, 1110
im.alpha_composite(sh, (px + 10, py + 16))
im.alpha_composite(fc, (px, py))
im.convert("RGB").save(out, quality=92)
print("saved", out)
