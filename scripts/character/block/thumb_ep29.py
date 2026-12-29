"""EP.29 릴스 썸네일 합성. 재료: anim_ep29.py thumb 모드의 bg.png · face.png
사용법: python scripts/character/block/thumb_ep29.py MAT_DIR OUT.jpg  (프로필 격자는 가운데 3:4, y 240~1680 만 보인다)"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from brand import font, WHITE  # noqa: E402

W, H = 1080, 1920
NAVY, YEL = (24, 28, 66), (255, 214, 60)
mat, out = Path(sys.argv[1]), sys.argv[2]
im = Image.open(mat / "bg.png").convert("RGBA").resize((W, H))
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
for y in range(0, 980):
    od.line((0, y, W, y), fill=(18, 20, 48, int(235 * max(0.0, min(1.0, (980 - y) / 420)))))
im = Image.alpha_composite(im, ov)
d = ImageDraw.Draw(im)


def line(y, parts, size):
    f = font("Black", size)
    x = (W - sum(d.textlength(t, font=f) for t, _ in parts)) / 2
    for t, c in parts:
        d.text((x, y), t, font=f, fill=c, stroke_width=size // 12, stroke_fill=NAVY)
        x += d.textlength(t, font=f)


line(285, [("오일패턴 공략 · 2026 KBA 40", WHITE)], 58)
line(375, [("40피트", YEL), (" 패턴", WHITE)], 150)
line(565, [("첫 볼은 ", WHITE), ("어디로?", YEL)], 122)
f = font("Black", 48)
for x, y, t, c in ((50, 1440, "왼손", (40, 120, 255)), (50, 1545, "오른손", (255, 114, 0))):
    w = d.textlength(t, font=f) + 60
    d.rounded_rectangle((x, y, x + w, y + 88), radius=44, fill=c, outline=WHITE, width=5)
    d.text((x + 30, y + 16), t, font=f, fill=WHITE)
fc = Image.open(mat / "face.png").convert("RGBA")
fc = fc.crop(fc.getbbox())
k = 520 / fc.height
fc = fc.resize((int(fc.width * k), 520), Image.LANCZOS)
sh = Image.new("RGBA", fc.size, (0, 0, 0, 0))
sh.putalpha(fc.split()[3].point(lambda v: int(v * 0.45)))
sh = sh.filter(ImageFilter.GaussianBlur(14))
px, py = W - fc.width - 14, 1130
im.alpha_composite(sh, (px + 6, py + 14))
im.alpha_composite(fc, (px, py))
im.convert("RGB").save(out, quality=92)
