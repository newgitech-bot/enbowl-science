"""2D 앤보리: 앱 그림(공 중심 62,70 반지름 54)의 값 그대로 cairo 로 그린다."""
import math
import cairocffi as cairo


def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


BALL, H1, H2, PUP = "#FF9440", "#E07420", "#A8500F", "#1B1B1F"


def ell(c, x, y, rx, ry, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(rx, 1e-4), max(ry, 1e-4)); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def fill(c, col, a=1.0):
    c.set_source_rgba(*rgb(col), a); c.fill()


A28 = math.radians(28)
HOLES = []
for hx, hy, rx, ry, ix, iy, dy in ((-11, -6.5, 7.2, 5.9, 5, 3.8, 1.3), (11, -6.5, 7.2, 5.9, 5, 3.8, 1.3), (0, 9, 8.1, 6.8, 5.9, 4.7, 1.3)):
    x = 26 + hx * math.cos(A28) - hy * math.sin(A28); y = -34 + hx * math.sin(A28) + hy * math.cos(A28)
    HOLES.append((x, y, rx, ry, ix, iy, dy))


def anbori(c, x, y, R, sx=1.0, sy=1.0, rot=0.0, look=(0, 0), wide=0.0, blink=0.0, roll=0.0, roll_dir=0.0, face=1.0):
    """(x, y) = 공 중심. sx, sy 는 바닥 쪽을 기준으로 찌그러짐. roll = 구멍이 도는 각도, roll_dir = 도는 방향(0 이면 위로 넘어감)."""
    c.save(); c.translate(x, y + R); c.scale(sx, sy); c.translate(0, -R); c.rotate(rot); k = R / 54; c.scale(k, k)
    ell(c, 0, 0, 54, 54); c.set_source_rgb(*rgb(BALL)); c.fill_preserve(); c.clip()
    if face > 0:
        c.push_group()
        ca, sa = math.cos(roll_dir), math.sin(roll_dir)
        for hx, hy, rx, ry, ix, iy, dy in HOLES:
            if abs(roll) < 1e-6:
                px, py, z0, zz = hx, hy, 1.0, 1.0
            else:
                u, v = hx / 54, hy / 54; z = math.sqrt(max(0, 1 - u * u - v * v)); z00 = z
                a, b = u * ca + v * sa, -u * sa + v * ca          # b 축 방향으로 구른다
                b, z = b * math.cos(roll) - z * math.sin(roll), b * math.sin(roll) + z * math.cos(roll)
                if z <= 0.02:
                    continue
                px, py = (a * ca - b * sa) * 54, (a * sa + b * ca) * 54
                zz = min(1.18, z / z00)
            px += look[0] * 0.5; py += look[1] * 0.5
            th = math.atan2(py, px) if abs(roll) > 1e-6 else 0
            c.save(); c.translate(px, py)
            if abs(roll) > 1e-6:
                c.rotate(th); c.scale(zz, 1); c.rotate(-th)
            c.rotate(A28)
            ell(c, 0, 0, rx, ry); fill(c, H1); ell(c, 0, dy, ix, iy); fill(c, H2)
            c.restore()
        rx, ry = 10 + 1.5 * wide, 13.5 + 2 * wide
        for ex in (-20, 14):
            c.save(); c.translate(ex + look[0], 12 + look[1]); c.scale(1, max(0.08, 1 - blink))
            ell(c, 0, 0, rx, ry); fill(c, PUP); ell(c, 4 + .5 * wide, -6.5 - wide, 3.8 + .6 * wide, 3.8 + .6 * wide); fill(c, "#ffffff")
            c.restore()
        c.pop_group_to_source(); c.paint_with_alpha(face)
    c.restore()
