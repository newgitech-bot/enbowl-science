"""EP.30 표지 (1080x1920, 격자에는 y 240~1680 만 보임)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *  # noqa: F401,F403,E402
sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf); v = Cam(P + 9.0, 38.6, 34.0, 118.0, 1290)
lane(c, v, 1, 38, 1, 0, .55); ye, x7 = v.Y(38), v.X(1, 7)
c.rectangle(x7 - 17, 0, 34, ye); c.set_source(lin(0, ye - 620, 0, ye, [(0, ORG, 0), (1, ORG, .6)])); c.fill()
for b in range(1, 24):
    x = v.X(1, b); big = b % 5 == 0; c.rectangle(x - 1.5, ye - (34 if big else 18) - 14, 3, 34 if big else 18); fill(c, INK, .7)
    if big: T(c, str(b), x, ye - 82, 40, INK, "SemiBold", .85) if abs(b - 7) > 2.5 else None
mask_top(c, 1260, 1); ball(c, x7, ye + 168, 158, look=(-3, -7), wide=.9); chip(c, "7번", x7, ye - 170, 52, ORG)
ws = [(txt(s, col, "Black")[1] - 20) for s, col in (("왜 ", INK), ("31", ORG), ("을", INK))]; k = 210 / 170; x = 540 - sum(ws) * k / 2
for (s, col), w in zip((("왜 ", INK), ("31", ORG), ("을", INK)), ws): T(c, s, x, 400, 210, col, "Black", 1, "l"); x += w * k
T(c, "뺄까?", 540, 630, 210, INK, "Black"); T(c, "오일 길이 38 − 31 = 7번 보드", 540, 822, 56, INK, "Bold"); T(c, "브레이크포인트를 찾는 법칙의 이유", 540, 900, 42, GRAY, "SemiBold")
im = compose(sf, 34); cv2.imwrite("posts/2027-01-04-EP30/thumb.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 92]); cv2.imwrite("/tmp/th.jpg", cv2.resize(im, (540, 960)))
