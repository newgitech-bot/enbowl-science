"""BOWLING SUNDAY 단편 이미지 (1080x1350).
사용법: python scripts/cards/sun.py posts/<폴더>

2026-11-26부터 두 유형을 번갈아 쓴다 (GUIDE 5-1). sun.kind 로 고른다.
속설 검증 (kind "myth"):
  {"kind": "myth", "type": "속설 검증", "myth": "줄 달린 핀 볼링장도\n스트라이크는 똑같이 난다?",
   "verdict": "아니에요" | "반만 맞아요" | "맞아요", "number": "7.1%", "fact": "스트라이크가 덜 났어요",
   "note": "USBC 기계 투구 시험 (2023)", "art": "assets/gpt/sunNN/x.png", "palette": {...}}
이번 주 숙제 (kind "homework"):
  {"kind": "homework", "type": "이번 주 숙제", "title": "*10번 핀*만 10번 노려 보기",
   "for": "10번 핀을 자주 놓치는 볼러", "steps": ["방법 한 줄", "횟수 한 줄", "확인할 것 한 줄"],
   "art": "...", "palette": {...}}
지도서 한 장 (kind "phases"): 동작 단계별 실루엣 + 한 단계 강조 (앤볼 색: 숯색·주황·흰색)
  {"kind": "phases", "type": "지도서 한 장", "no": 2, "title": "...", "phases": [
     {"pose": "push"|"down"|"back"|"release"|"follow", "name": "푸시어웨이", "muscles": "대둔근 · 대퇴사두근", "hi": ["glute"]}, ...],
   "focus": 3, "focus_title": "4 릴리스", "focus_text": "...", "source": "출처 한 줄"}
연속 동작 (kind "motion", 2026-11-26 준서님 선택: 잔상 스타일, 상단 BOWLING SUNDAY 라벨 없음):
  GPT 실루엣 연속 동작 그림 1장(art, 배경은 그림 모서리 색으로 맞춤) + 타임라인 + 강조 설명.
  {"kind": "motion", "tag": "지도서 한 장 · No.02", "title": "...", "art": "assets/gpt/sunNN/motion.png",
   "crop": [y0, y1], "phases": [{"name": "푸시어웨이", "muscles": "대둔근 · 대퇴사두근", "x": 0.09}, ...],
   "focus": 3, "focus_title": "...", "focus_text": "...", "todo": "...", "source": "..."}
  phases[].x 는 그림 너비 대비 그 단계 인물의 가운데 위치(0~1).
핀 배치 도식 (kind "pins", SUN03): 위에서 본 핀 10개 + 볼이 지나는 길 + 핀끼리 쓰러뜨리는 순서. 그림 없이 코드로 그림.
  형식은 make_pins 설명 참고.
레인 각도 도식 (kind "angle", SUN04): 위에서 본 레인 + 포켓에서 서는 자리까지 직선(전·후) + 거리별로 옮기는 판자 수.
  형식은 make_angle 설명 참고.
큰 숫자 + 비교 막대 (kind "calorie", SUN04): GPT 실루엣 띠 그림 + 큰 숫자 + 계산식 + 가로 막대. 형식은 make_calorie 설명 참고.
흰 바탕 칼로리 카드 (kind "snack", SUN04): 형식은 make_snack 설명 참고.
흰 바탕 시간표 카드 (kind "meal", SUN05): 캐릭터 + 큰 숫자 + '몇 시간 전' 가로 막대 + 피할 것 카드. 형식은 make_meal 설명 참고.
실제 크기 도식 카드 (kind "gap", SUN06): 캐릭터 + 큰 숫자 + 정면에서 본 핀 두 개와 볼(실제 비율) + 비교 카드. 형식은 make_gap 설명 참고.
단계 카드 (kind "warmup", SUN07): 캐릭터 + 큰 숫자 + 단계 카드 3장(단계마다 작은 캐릭터) + 시각 막대. 형식은 make_warmup 설명 참고.
kind 가 없으면 예전 형식(SUN01):
  {"type": "공감 한 컷", "headline": "*10번 핀* 하나\\n남았을 때", "sub": "...", "art": "assets/gpt/sun01/main.png",
   "palette": {"main": [R,G,B], "mark": [R,G,B]}}
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from card2 import W, H, font, rich_center  # noqa: E402

INK = (25, 25, 28)
GRAY = (120, 120, 126)


def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    im = im.convert("RGBA")
    im.putalpha(m)
    return im


VERDICT = {"아니에요": (226, 72, 72), "반만 맞아요": (236, 146, 28), "맞아요": (28, 150, 90)}


def tint(c, a):
    return tuple(int(255 - (255 - v) * a) for v in c)


def label_pill(d, text, main):
    f = font("Bold", 30)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 26, 56, W / 2 + tw / 2 + 26, 108), radius=26, fill=main)
    d.text((W / 2 - tw / 2, 62), text, font=f, fill=(255, 255, 255))


def paste_art(img, root, path, top, size, r=40):
    art = Image.open(root / path).convert("RGB").resize((size, size), Image.LANCZOS)
    art = rounded(art, r)
    img.paste(art, (int((W - size) / 2), int(top)), art)


def brand(d):
    f = font("SemiBold", 26)
    t = "@enbowl_korea"
    d.text(((W - d.textlength(t, font=f)) / 2, H - 46), t, font=f, fill=(170, 170, 176))


def make_myth(spec, root, main, mark):
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    label_pill(d, f"BOWLING SUNDAY · {spec['type']}", main)
    # 속설 (따옴표 박스)
    f = font("Bold", 26)
    d.text(((W - d.textlength("이런 말, 들어 봤죠?", font=f)) / 2, 138), "이런 말, 들어 봤죠?", font=f, fill=GRAY)
    y = rich_center(d, 180, spec["myth"], font("ExtraBold", 64), 82, INK, mark=mark)
    # 판정 도장
    vc = VERDICT.get(spec["verdict"], main)
    fv = font("ExtraBold", 54)
    vw = d.textlength(spec["verdict"], font=fv)
    top = y + 18
    d.rounded_rectangle((W / 2 - vw / 2 - 40, top, W / 2 + vw / 2 + 40, top + 86), radius=18, outline=vc, width=6)
    d.text((W / 2 - vw / 2, top + 6), spec["verdict"], font=fv, fill=vc)
    # 사실 박스 (아래에서부터 배치)
    box_h = 190
    by = H - 80 - box_h
    d.rounded_rectangle((70, by, W - 70, by + box_h), radius=32, fill=tint(main, 0.12))
    fn = font("ExtraBold", 104)
    nw = d.textlength(spec["number"], font=fn)
    d.text((110, by + 26), spec["number"], font=fn, fill=main)
    tx = 110 + nw + 40
    d.text((tx, by + 46), spec["fact"], font=font("Bold", 38), fill=INK)
    d.text((tx, by + 108), spec["note"], font=font("Medium", 28), fill=GRAY)
    # 그림
    a_top = top + 86 + 30
    size = int(min(by - 30 - a_top, W - 160))
    paste_art(img, root, spec["art"], a_top, size)
    brand(d)
    return img


def make_homework(spec, root, main, mark):
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    label_pill(d, f"BOWLING SUNDAY · {spec['type']}", main)
    f = font("SemiBold", 30)
    t = f"이런 볼러에게: {spec['for']}"
    d.text(((W - d.textlength(t, font=f)) / 2, 140), t, font=f, fill=GRAY)
    y = rich_center(d, 192, spec["title"], font("ExtraBold", 66), 84, INK, mark=mark)
    # 단계 (아래에서부터)
    steps = spec["steps"]
    row = 92
    sy = H - 80 - row * len(steps)
    fs = font("Bold", 34)
    for i, st in enumerate(steps):
        yy = sy + i * row
        d.rounded_rectangle((70, yy, W - 70, yy + row - 14), radius=24, fill=tint(main, 0.12))
        d.ellipse((92, yy + 12, 144, yy + 64), fill=main)
        n = str(i + 1)
        fn = font("ExtraBold", 32)
        d.text((118 - d.textlength(n, font=fn) / 2, yy + 18), n, font=fn, fill=(255, 255, 255))
        d.text((170, yy + 18), st, font=fs, fill=INK)
    a_top = y + 26
    size = int(min(sy - 28 - a_top, W - 160))
    paste_art(img, root, spec["art"], a_top, size)
    brand(d)
    return img


def make_phases(spec, root):
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LIGHT, WHITE, LINE
    import figure
    img = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(img)
    fn = font("ExtraBold", 28)
    d.text((72, 70), "/", font=fn, fill=ORANGE)
    d.text((72 + d.textlength("/ ", font=fn), 70), f"BOWLING SUNDAY · {spec['type']}", font=fn, fill=BINK)
    if spec.get("no"):
        t = f"No.{spec['no']:02d}"
        d.text((W - 72 - d.textlength(t, font=fn), 70), t, font=fn, fill=BGRAY)
    y = 138
    for line in spec["title"].split("\n"):
        d.text((72, y), line, font=font("ExtraBold", 66), fill=BINK)
        y += 86
    phases = spec["phases"]
    n = len(phases)
    gap = 14
    pw = (W - 144 - gap * (n - 1)) / n
    top = y + 34
    ph = 500
    fh = 300 if n <= 4 else 248
    for i, p in enumerate(phases):
        x = 72 + i * (pw + gap)
        on = i == spec.get("focus")
        d.rounded_rectangle((x, top, x + pw, top + ph), radius=20, fill=WHITE,
                            outline=ORANGE if on else LINE, width=5 if on else 2)
        d.text((x + 16, top + 12), str(i + 1), font=font("ExtraBold", 28), fill=ORANGE if on else BGRAY)
        near = (60, 60, 66) if on else (150, 150, 156)
        far = (150, 150, 156) if on else (205, 205, 208)
        xs = [v[0] for v in figure.POSES[p["pose"]].values() if v]
        cx0 = (min(xs) + max(xs)) / 2
        figure.draw(d, p["pose"], x + pw / 2 - cx0 * fh, top + 40, fh, near, far,
                    hi=p.get("hi") if on else None)
        fy = top + 40 + fh + 14
        fnm = font("Bold", 24)
        d.text((x + (pw - d.textlength(p["name"], font=fnm)) / 2, fy), p["name"], font=fnm, fill=BINK if on else BGRAY)
        fm = font("Medium", 19)
        my = fy + 40
        for ml in p["muscles"].split("\n"):
            d.text((x + (pw - d.textlength(ml, font=fm)) / 2, my), ml, font=fm, fill=BINK if on else BGRAY)
            my += 28
    y = top + ph + 34
    d.text((72, y), spec["focus_title"], font=font("ExtraBold", 34), fill=ORANGE)
    y += 54
    for line in spec["focus_text"].split("\n"):
        d.text((72, y), line, font=font("SemiBold", 31), fill=BINK)
        y += 46
    if spec.get("todo"):
        y += 14
        d.line((72, y, W - 72, y), fill=LINE, width=2)
        y += 22
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("Medium", 28), fill=BINK)
            y += 42
    d.text((72, H - 100), spec["source"], font=font("Medium", 20), fill=BGRAY)
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def make_motion(spec, root):
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE
    art = Image.open(root / spec["art"]).convert("RGB")
    bg = art.getpixel((4, 4))
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    y = 120
    for line in spec["title"].split("\n"):
        d.text((72, y), line, font=font("ExtraBold", 70), fill=BINK)
        y += 90
    y0, y1 = spec.get("crop", [0, art.height])
    band = art.crop((0, y0, art.width, y1))
    sc = W / art.width
    band = band.resize((W, int(band.height * sc)), Image.LANCZOS)
    top = y + 10
    img.paste(band, (0, top))
    ty = top + band.height + 26
    d.line((60, ty, W - 60, ty), fill=(206, 206, 208), width=3)
    for i, p in enumerate(spec["phases"]):
        on = i == spec.get("focus")
        x = p["x"] * W
        r = 14 if on else 9
        d.ellipse((x - r, ty - r, x + r, ty + r), fill=ORANGE if on else (176, 176, 180))
        fn = font("ExtraBold" if on else "Bold", 25)
        d.text((x - d.textlength(p["name"], font=fn) / 2, ty + 24), p["name"], font=fn, fill=ORANGE if on else BINK)
        fm = font("Medium", 19)
        my = ty + 62
        for ml in p["muscles"].split("\n"):
            d.text((x - d.textlength(ml, font=fm) / 2, my), ml, font=fm, fill=BINK if on else BGRAY)
            my += 27
    y = ty + 190
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 28
    d.text((72, y), spec["focus_title"], font=font("ExtraBold", 33), fill=ORANGE)
    y += 52
    for line in spec["focus_text"].split("\n"):
        d.text((72, y), line, font=font("SemiBold", 30), fill=BINK)
        y += 44
    if spec.get("todo"):
        y += 12
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("Medium", 27), fill=(80, 80, 86))
            y += 40
    d.text((72, H - 100), spec["source"], font=font("Medium", 20), fill=BGRAY)
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


PIN_POS = {1: (0, 0), 2: (-0.5, 1), 3: (0.5, 1), 4: (-1, 2), 5: (0, 2), 6: (1, 2),
           7: (-1.5, 3), 8: (-0.5, 3), 9: (0.5, 3), 10: (1.5, 3)}


def _spline(pts, n=24):
    out = []
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
    out.append(pts[-1])
    return out


def _arrow(d, a, b, r, col, w=5):
    import math
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    sx, sy = a[0] + math.cos(ang) * (r + 6), a[1] + math.sin(ang) * (r + 6)
    ex, ey = b[0] - math.cos(ang) * (r + 8), b[1] - math.sin(ang) * (r + 8)
    d.line((sx, sy, ex, ey), fill=col, width=w)
    h = 16
    for s in (0.5, -0.5):
        d.line((ex, ey, ex - math.cos(ang + s) * h, ey - math.sin(ang + s) * h), fill=col, width=w)


def make_pins(spec, root):
    """핀 배치 도식 (kind "pins", SUN03): 위에서 본 핀 10개 + 볼이 지나는 길 + 핀끼리 쓰러뜨리는 순서.
    {"kind": "pins", "tag": "...", "title": "...", "ball_hits": [1,3,5,9],
     "ball_path": [[lat,row],...] (lat 는 핀 간격 12인치 단위, row 는 앞줄부터 0~3),
     "chains": [[1,2,4,7],[3,6,10],[5,8]], "zones": [{"text": "포켓", "at": [lat,row], "on": true}],
     "list_title": "...", "list": [["볼", "1 · 3 · 5 · 9번", true], ...],
     "focus_title": "...", "focus_text": "...", "todo": "...", "note": "...", "source": "..."}"""
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE, LIGHT
    img = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(img)
    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    y = 120
    for line in spec["title"].split("\n"):
        d.text((72, y), line, font=font("ExtraBold", 70), fill=BINK)
        y += 90
    # 핀 데크 (볼러 쪽이 아래)
    cx, sx, sy, pr = 330, 132, 104, 34
    by = y + 12 + 3 * sy + 80
    deck = (cx - 2.2 * sx, by - 3 * sy - 80, cx + 2.2 * sx, by + 130)
    d.rounded_rectangle(deck, radius=28, fill=(255, 255, 255))

    def P(lat, row):
        return (cx + lat * sx, by - row * sy)
    # 핀끼리 쓰러뜨리는 순서 (회색 화살표)
    for ch in spec.get("chains", []):
        for a, b in zip(ch, ch[1:]):
            _arrow(d, P(*PIN_POS[a]), P(*PIN_POS[b]), pr, (170, 170, 176))
    # 볼이 지나는 길 (주황 띠)
    path = [P(*p) for p in spec["ball_path"]]
    curve = _spline(path)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    band = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(band)
    for qx, qy in _spline(path, 80):
        bd.ellipse((qx - 22, qy - 22, qx + 22, qy + 22), fill=70)
    od.line(curve, fill=ORANGE + (255,), width=6, joint="curve")
    bx, byy = path[0]
    od.ellipse((bx - 34, byy - 34, bx + 34, byy + 34), fill=ORANGE + (255,))
    soft = Image.new("RGBA", (W, H), ORANGE + (0,))
    soft.putalpha(band)
    img.paste(soft, (0, 0), soft)
    img.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(img)
    hits = set(spec.get("ball_hits", []))
    fn = font("ExtraBold", 30)
    for n, (lat, row) in PIN_POS.items():
        x, yy = P(lat, row)
        on = n in hits
        d.ellipse((x - pr, yy - pr, x + pr, yy + pr), fill=ORANGE if on else (255, 255, 255),
                  outline=ORANGE if on else (150, 150, 156), width=4)
        t = str(n)
        d.text((x - d.textlength(t, font=fn) / 2, yy - 19), t, font=fn, fill=(255, 255, 255) if on else BINK)
    for z in spec.get("zones", []):
        x, yy = P(*z["at"])
        fz = font("ExtraBold" if z.get("on") else "SemiBold", 26)
        d.text((x - d.textlength(z["text"], font=fz) / 2, yy - 15), z["text"], font=fz,
               fill=ORANGE if z.get("on") else BGRAY)
    # 오른쪽 목록
    lx, ly = 650, deck[1] + 40
    d.text((lx, ly), spec["list_title"], font=font("ExtraBold", 30), fill=BINK)
    ly += 64
    for who, what, on in spec["list"]:
        col = ORANGE if on else BINK
        d.text((lx, ly), who, font=font("ExtraBold", 30), fill=col)
        d.text((lx + 108, ly), "→", font=font("Bold", 30), fill=BGRAY)
        d.text((lx + 158, ly), what, font=font("Bold" if on else "SemiBold", 30), fill=col)
        ly += 62
    if spec.get("note"):
        ly += 14
        for line in spec["note"].split("\n"):
            d.text((lx, ly), line, font=font("Medium", 22), fill=BGRAY)
            ly += 32
    y = deck[3] + 30
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 26
    d.text((72, y), spec["focus_title"], font=font("ExtraBold", 33), fill=ORANGE)
    y += 50
    for line in spec["focus_text"].split("\n"):
        d.text((72, y), line, font=font("SemiBold", 30), fill=BINK)
        y += 43
    if spec.get("todo"):
        y += 10
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("Medium", 27), fill=(80, 80, 86))
            y += 38
    assert y < H - 108, f"글이 출처와 겹쳐요 (y={y})"
    d.text((72, H - 100), spec["source"], font=font("Medium", 20), fill=BGRAY)
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def make_body(spec, root):
    """몸통 방향 도식 (kind "body", SUN03): 위에서 본 어깨 3가지 + 원인·해법 표. 그림 없이 코드로 그림.
    {"kind": "body", "tag": "...", "title": "...",
     "panels": [{"deg": 25, "name": "열린 상태", "sub": "볼이 오른쪽으로", "on": true}, ...]  (deg: 몸통이 오른쪽으로 돈 각도),
     "rows_title": "...", "rows": [["원인", "결과", "해법"], ...], "rows_on": 0,
     "todo": "...", "note": "...", "source": "..."}"""
    import math
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE, LIGHT
    img = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(img)
    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    y = 120
    for line in spec["title"].split("\n"):
        d.text((72, y), line, font=font("ExtraBold", 70), fill=BINK)
        y += 90
    top = y + 14
    n = len(spec["panels"])
    gap = 24
    pw = (W - 2 * 60 - gap * (n - 1)) / n
    ph = 400
    for i, p in enumerate(spec["panels"]):
        x0 = 60 + i * (pw + gap)
        on = p.get("on")
        d.rounded_rectangle((x0, top, x0 + pw, top + ph), radius=26, fill=(255, 255, 255),
                            outline=ORANGE if on else None, width=4 if on else 0)
        cx, cy = x0 + pw / 2, top + 210
        # 목표 라인 (점선, 위쪽이 핀)
        for yy in range(int(top + 28), int(top + ph - 120), 18):
            d.line((cx, yy, cx, yy + 9), fill=(196, 196, 200), width=3)
        a = math.radians(p["deg"])
        fx, fy = math.sin(a), -math.cos(a)        # 몸통이 향하는 방향
        sx_, sy_ = math.cos(a), math.sin(a)        # 어깨선 방향
        L, T = 92, 24
        poly = [(cx + sx_ * L + fx * T, cy + sy_ * L + fy * T), (cx + sx_ * L - fx * T, cy + sy_ * L - fy * T),
                (cx - sx_ * L - fx * T, cy - sy_ * L - fy * T), (cx - sx_ * L + fx * T, cy - sy_ * L + fy * T)]
        col = ORANGE if on else (90, 90, 96)
        d.polygon(poly, fill=(214, 214, 218) if not on else (255, 214, 182))
        for (ex, ey) in ((cx + sx_ * L, cy + sy_ * L), (cx - sx_ * L, cy - sy_ * L)):
            d.ellipse((ex - T, ey - T, ex + T, ey + T), fill=(214, 214, 218) if not on else (255, 214, 182))
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=BINK)
        # 볼 방향 화살표
        ax, ay = cx + fx * 50, cy + fy * 50
        bx, by_ = cx + fx * 150, cy + fy * 150
        d.line((ax, ay, bx, by_), fill=col, width=8)
        for s in (0.45, -0.45):
            d.line((bx, by_, bx - math.sin(a + s) * 26, by_ + math.cos(a + s) * 26), fill=col, width=8)
        fnn = font("ExtraBold", 32)
        d.text((cx - d.textlength(p["name"], font=fnn) / 2, top + ph - 92), p["name"], font=fnn, fill=ORANGE if on else BINK)
        fs = font("SemiBold", 24)
        d.text((cx - d.textlength(p["sub"], font=fs) / 2, top + ph - 46), p["sub"], font=fs, fill=BINK if on else BGRAY)
    y = top + ph + 22
    if spec.get("panel_note"):
        fpn = font("Medium", 22)
        d.text((W / 2 - d.textlength(spec["panel_note"], font=fpn) / 2, y), spec["panel_note"], font=fpn, fill=BGRAY)
        y += 34
    y += 14
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 26
    d.text((72, y), spec["rows_title"], font=font("ExtraBold", 33), fill=ORANGE)
    y += 58
    cols = spec.get("cols", [72, 390, 700])
    for j, row in enumerate(spec["rows"]):
        on = j == spec.get("rows_on")
        hh = 0
        for k, cell in enumerate(row):
            fc = font("ExtraBold" if k == 0 else "SemiBold", 28)
            yy = y
            for ln in cell.split("\n"):
                d.text((cols[k], yy), ln, font=fc, fill=ORANGE if (on and k == 1) else BINK)
                yy += 40
            hh = max(hh, yy - y)
            if k < len(row) - 1:
                d.text((cols[k + 1] - 44, y), "→", font=font("Bold", 28), fill=BGRAY)
        y += hh + 20
        if j < len(spec["rows"]) - 1:
            d.line((72, y - 10, W - 72, y - 10), fill=(232, 232, 228), width=2)
            y += 10
    if spec.get("todo"):
        y += 8
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("Medium", 27), fill=(80, 80, 86))
            y += 38
    assert y < H - 108, f"글이 출처와 겹쳐요 (y={y})"
    d.text((72, H - 100), spec["source"], font=font("Medium", 20), fill=BGRAY)
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def make_angle(spec, root):
    """레인 각도 도식 (kind "angle", SUN04): 위에서 본 레인 + 포켓에서 서는 자리까지 직선 두 개(전·후)
    + 거리별로 옮기는 판자 수. 그림 없이 코드로 그림. 판자 번호는 오른손 볼러 기준(오른쪽 끝이 1번).
    {"kind": "angle", "tag": "...", "title": "...", "pocket": 17,
     "levels": [{"ft": 45, "name": "겨냥 화살표", "before": 10, "after": 13, "move": "3장", "dist": "핀에서 약 45피트"}, ...],
     "list_title": "...", "note": "...", "focus_title": "...", "focus_text": "...", "todo": "...", "source": "..."}
    levels[].ft 는 핀에서 떨어진 거리(피트). 45 = 화살표, 60 = 파울라인 앞 도트, 75 = 서는 자리."""
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE, LIGHT
    img = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(img)
    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    y = 120
    for line in spec["title"].split("\n"):
        d.text((72, y), line, font=font("ExtraBold", 70), fill=BINK)
        y += 90
    top = y + 14
    # 레인 (판자 39장, 오른쪽 끝이 1번)
    bw = 9.6
    lx0 = 92
    lx1 = lx0 + 39 * bw
    deck_top = top + 26
    rs = 30                        # 핀 줄 간격
    y0 = deck_top + 22 + 3.5 * rs  # 포켓(기준점) 높이: 1번과 3번 핀 사이
    sy = 5.7                       # 1피트당 픽셀
    yb = y0 + 75 * sy + 20
    d.rounded_rectangle((lx0 - 26, deck_top - 26, lx1 + 26, yb + 34), radius=24, fill=(255, 255, 255))
    d.rectangle((lx0 - 14, deck_top, lx0 - 2, y0 + 60 * sy), fill=(226, 226, 230))
    d.rectangle((lx1 + 2, deck_top, lx1 + 14, y0 + 60 * sy), fill=(226, 226, 230))
    d.rectangle((lx0, deck_top, lx1, y0 + 60 * sy), fill=(250, 244, 234))

    def X(board):
        return lx1 - (board - 0.5) * bw

    def Y(ft):
        return y0 + ft * sy
    # 핀 (위에서 본 모습, 1번 핀이 볼러 쪽)
    pins = {1: (20, 0), 2: (26, 1), 3: (14, 1), 4: (32, 2), 5: (20, 2), 6: (8, 2),
            7: (38, 3), 8: (26, 3), 9: (14, 3), 10: (2, 3)}
    hi = set(spec.get("pins_hi", []))
    for n, (b, row) in pins.items():
        bx = X(b)
        py = y0 + (0.5 - row) * rs
        r = 10
        on = n in hi
        d.ellipse((bx - r, py - r, bx + r, py + r), fill=ORANGE if on else (255, 255, 255),
                  outline=ORANGE if on else (150, 150, 156), width=3)
    for n, txt in spec.get("pin_labels", {}).items():
        b, row = pins[int(n)]
        bx = X(b)
        py = y0 + (0.5 - row) * rs
        fl = font("Bold", 20)
        d.text((bx + 16, py - 12), txt, font=fl, fill=BINK)
    # 파울라인
    d.line((lx0 - 14, Y(60), lx1 + 14, Y(60)), fill=(60, 60, 66), width=4)
    # 화살표 7개 (45피트)
    for b in (5, 10, 15, 20, 25, 30, 35):
        ax, ay = X(b), Y(45)
        d.polygon([(ax, ay - 12), (ax - 6, ay + 6), (ax + 6, ay + 6)], fill=(170, 170, 176))
    # 도트 (파울라인 바로 앞, 서는 자리)
    for ft in (60.9, 75):
        for b in (3, 5, 8, 11, 14, 20, 26, 29, 32, 35, 37):
            if ft == 60.9 and b in (8, 14, 26, 32):
                continue
            cx_, cy_ = X(b), Y(ft)
            d.ellipse((cx_ - 3, cy_ - 3, cx_ + 3, cy_ + 3), fill=(170, 170, 176))
    # 직선 두 개: 포켓에서 서는 자리까지
    P = spec["pocket"]
    lv = spec["levels"]
    far = max(lv, key=lambda v: v["ft"])

    def end(key):
        return (X(far[key]), Y(far["ft"]))
    d.line((X(P), y0, *end("before")), fill=(160, 160, 166), width=5)
    d.line((X(P), y0, *end("after")), fill=ORANGE, width=7)
    d.ellipse((X(P) - 9, y0 - 9, X(P) + 9, y0 + 9), fill=BINK)
    fl = font("Bold", 20)
    d.text((X(P) + 14, y0 + 2), "포켓", font=fl, fill=BINK)
    for v in lv:
        yy = Y(v["ft"])
        xb, xa = X(v["before"]), X(v["after"])
        d.ellipse((xb - 7, yy - 7, xb + 7, yy + 7), fill=(160, 160, 166))
        d.ellipse((xa - 8, yy - 8, xa + 8, yy + 8), fill=ORANGE)
        fm = font("ExtraBold", 24)
        d.text((lx0 + 6, yy - 34), v["move"], font=fm, fill=ORANGE)
    # 범례
    ly_ = yb + 4
    d.line((lx0, ly_ + 12, lx0 + 36, ly_ + 12), fill=(160, 160, 166), width=5)
    d.text((lx0 + 46, ly_), "옮기기 전 겨냥선", font=font("SemiBold", 20), fill=BGRAY)
    d.line((lx0 + 206, ly_ + 12, lx0 + 242, ly_ + 12), fill=ORANGE, width=7)
    d.text((lx0 + 252, ly_), "옮긴 뒤", font=font("SemiBold", 20), fill=ORANGE)
    # 오른쪽 목록
    rx = lx1 + 76
    ry = top + 30
    for line in spec["list_title"].split("\n"):
        d.text((rx, ry), line, font=font("ExtraBold", 30), fill=BINK)
        ry += 44
    ry += 22
    for v in sorted(lv, key=lambda v: v["ft"]):
        d.text((rx, ry), v["move"], font=font("ExtraBold", 46), fill=ORANGE)
        d.text((rx + 120, ry + 2), v["name"], font=font("Bold", 30), fill=BINK)
        d.text((rx + 120, ry + 42), v["dist"], font=font("Medium", 22), fill=BGRAY)
        ry += 104
    if spec.get("note"):
        ry += 6
        for line in spec["note"].split("\n"):
            d.text((rx, ry), line, font=font("Medium", 23), fill=BGRAY)
            ry += 34
    y = max(yb + 34, ry) + 30
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 26
    d.text((72, y), spec["focus_title"], font=font("ExtraBold", 33), fill=ORANGE)
    y += 50
    for line in spec["focus_text"].split("\n"):
        d.text((72, y), line, font=font("SemiBold", 30), fill=BINK)
        y += 43
    if spec.get("todo"):
        y += 10
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("Medium", 27), fill=(80, 80, 86))
            y += 38
    assert y < H - 108, f"글이 출처와 겹쳐요 (y={y})"
    d.text((72, H - 100), spec["source"], font=font("Medium", 20), fill=BGRAY)
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def make_calorie(spec, root):
    """큰 숫자 + 비교 막대 (kind "calorie", SUN04): GPT 실루엣 띠 그림 + 큰 숫자 + 계산식 + 가로 막대 비교.
    {"kind": "calorie", "tag": "...", "title": "...", "art": "assets/gpt/sunNN/x.png", "crop": [y0, y1],
     "big": "111", "unit": "kcal", "big_pre": "약", "big_note": "줄1\\n줄2", "formula": "...",
     "bars_title": "...", "bars": [["볼링", 3.0, true], ["걷기", 3.3, false], ...], "bar_max": 8,
     "todo": "...", "source": "..."}"""
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE
    art = Image.open(root / spec["art"]).convert("RGB")
    bg = art.getpixel((4, 4))
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    y = 120
    for line in spec["title"].split("\n"):
        d.text((72, y), line, font=font("ExtraBold", 66), fill=BINK)
        y += 84
    y0, y1 = spec.get("crop", [0, art.height])
    band = art.crop((0, y0, art.width, y1))
    band = band.resize((W, int(band.height * W / art.width)), Image.LANCZOS)
    img.paste(band, (0, y))
    y += band.height + 8
    # 큰 숫자
    fb = font("ExtraBold", 132)
    fp = font("ExtraBold", 44)
    x = 72
    if spec.get("big_pre"):
        d.text((x, y + 70), spec["big_pre"], font=fp, fill=ORANGE)
        x += d.textlength(spec["big_pre"], font=fp) + 12
    d.text((x, y - 6), spec["big"], font=fb, fill=ORANGE)
    x += d.textlength(spec["big"], font=fb) + 10
    d.text((x, y + 70), spec["unit"], font=fp, fill=ORANGE)
    nx = 640
    ny = y + 22
    for line in spec.get("big_note", "").split("\n"):
        d.text((nx, ny), line, font=font("Bold", 28), fill=BINK)
        ny += 42
    y += 140
    if spec.get("formula"):
        ff = font("SemiBold", 25)
        d.rounded_rectangle((72, y, W - 72, y + 54), radius=14, fill=(255, 255, 255))
        d.text((W / 2 - d.textlength(spec["formula"], font=ff) / 2, y + 11), spec["formula"], font=ff, fill=(80, 80, 86))
        y += 54 + 22
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 20
    d.text((72, y), spec["bars_title"], font=font("ExtraBold", 31), fill=BINK)
    y += 56
    bx0, bx1 = 360, W - 160
    mx = spec.get("bar_max", 8)
    for name, v, on in spec["bars"]:
        col = ORANGE if on else (196, 196, 200)
        d.text((72, y), name, font=font("ExtraBold" if on else "SemiBold", 27), fill=ORANGE if on else BINK)
        bw_ = (bx1 - bx0) * v / mx
        d.rounded_rectangle((bx0, y + 6, bx0 + bw_, y + 32), radius=13, fill=col)
        t = f"{v:.1f}"
        d.text((bx0 + bw_ + 14, y), t, font=font("Bold", 27), fill=ORANGE if on else BGRAY)
        y += 47
    if spec.get("todo"):
        y += 8
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("Medium", 27), fill=(80, 80, 86))
            y += 38
    assert y < H - 108, f"글이 출처와 겹쳐요 (y={y})"
    d.text((72, H - 100), spec["source"], font=font("Medium", 20), fill=BGRAY)
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def make_poster(spec, root):
    """주황 포스터 (kind "poster", SUN04): 주황 바탕 + 흰 큰 숫자 + 흰 실루엣 그림 + 누적 막대 + 비교 카드.
    {"kind": "poster", "tag": "...", "lead": "볼링 한 게임에", "big": "111", "unit": "kcal", "big_pre": "약",
     "art": "assets/gpt/sunNN/poster.png", "art_box": [x, y, size], "big_note": "...",
     "stack_title": "...", "stack": [["1게임", 111, "111kcal"], ["3게임", 334, "334kcal"], ["대회 하루", [668, 891], "668~891kcal"]],
     "food_title": "...", "foods": [["콜라", "250mL", "약 100kcal", "약 1게임"], ...],
     "todo": "...", "source": "..."}"""
    from brand import ORANGE, INK as BINK
    WH = (255, 255, 255)
    SOFT = (255, 214, 182)
    art = Image.open(root / spec["art"]).convert("RGB")
    bg = art.getpixel((4, 4))
    img = Image.new("RGB", (W, H), bg)
    if spec.get("art_crop"):
        art = art.crop(tuple(spec["art_crop"]))
    ax, ay, aw = spec["art_box"]
    art = art.resize((aw, int(art.height * aw / art.width)), Image.LANCZOS)
    asz = art.height
    img.paste(art, (ax, ay))
    d = ImageDraw.Draw(img)
    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=SOFT)
    d.text((72, 130), spec["lead"], font=font("ExtraBold", 58), fill=WH)
    fb = font("ExtraBold", spec.get("big_size", 170))
    fp = font("ExtraBold", 48)
    x, y = 72, 200
    if spec.get("big_pre"):
        d.text((x, y + 104), spec["big_pre"], font=fp, fill=WH)
        x += d.textlength(spec["big_pre"], font=fp) + 10
    d.text((x, y), spec["big"], font=fb, fill=WH)
    x += d.textlength(spec["big"], font=fb) + 8
    d.text((x, y + 104), spec["unit"], font=fp, fill=WH)
    ny = y + 200
    for line in spec.get("big_note", "").split("\n"):
        d.text((72, ny), line, font=font("SemiBold", 26), fill=SOFT)
        ny += 38
    # 누적 막대
    y = max(ny, ay + asz) + 26
    d.text((72, y), spec["stack_title"], font=font("ExtraBold", 31), fill=WH)
    y += 56
    vmax = max(v[1] if isinstance(v[1], (int, float)) else v[1][1] for v in spec["stack"])
    bx0, bx1 = 250, W - 300
    for name, v, label in spec["stack"]:
        d.text((72, y), name, font=font("Bold", 28), fill=WH)
        if isinstance(v, (int, float)):
            d.rounded_rectangle((bx0, y + 4, bx0 + (bx1 - bx0) * v / vmax, y + 36), radius=16, fill=WH)
            ex = bx0 + (bx1 - bx0) * v / vmax
        else:
            lo, hi = v
            d.rounded_rectangle((bx0, y + 4, bx0 + (bx1 - bx0) * hi / vmax, y + 36), radius=16, fill=SOFT)
            d.rounded_rectangle((bx0, y + 4, bx0 + (bx1 - bx0) * lo / vmax, y + 36), radius=16, fill=WH)
            ex = bx0 + (bx1 - bx0) * hi / vmax
        d.text((ex + 16, y), label, font=font("ExtraBold", 28), fill=WH)
        y += 54
    # 음식 비교 카드
    y += 24
    d.text((72, y), spec["food_title"], font=font("ExtraBold", 31), fill=WH)
    y += 56
    n = len(spec["foods"])
    gap = 20
    cw = (W - 144 - gap * (n - 1)) / n
    ch = 196
    for i, (name, amt, kcal, games) in enumerate(spec["foods"]):
        x0 = 72 + i * (cw + gap)
        d.rounded_rectangle((x0, y, x0 + cw, y + ch), radius=24, fill=WH)
        cx = x0 + cw / 2

        def ctext(t, yy, f, col):
            d.text((cx - d.textlength(t, font=f) / 2, yy), t, font=f, fill=col)
        ctext(name, y + 20, font("ExtraBold", 32), BINK)
        ctext(amt, y + 62, font("SemiBold", 24), (120, 120, 126))
        ctext(kcal, y + 98, font("Bold", 26), BINK)
        ctext(games, y + 138, font("ExtraBold", 32), ORANGE)
    y += ch + 26
    if spec.get("todo"):
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("SemiBold", 26), fill=WH)
            y += 38
    yy = H - 100 - 30 * (len(spec["source"].split("\n")) - 1)
    assert y < yy - 8, f"글이 출처와 겹쳐요 (y={y})"
    for line in spec["source"].split("\n"):
        d.text((72, yy), line, font=font("Medium", 19), fill=SOFT)
        yy += 30
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=SOFT)
    return img


def make_snack(spec, root):
    """흰 바탕 칼로리 카드 (kind "snack", SUN04): 귀여운 캐릭터 그림 + 큰 숫자 + 누적 막대 + 음식 그림 카드.
    그림 한 장(art)에서 부분을 잘라 쓴다: "hero": [x0,y0,x1,y1], foods[].crop: [x0,y0,x1,y1].
    {"kind": "snack", "tag": "...", "lead": "...", "big_pre": "약", "big": "111", "unit": "kcal", "big_note": "...",
     "art": "assets/gpt/sunNN/cute.png", "hero": [...], "hero_box": [x, y, w],
     "stack_title": "...", "stack": [["1게임", 111, "111kcal"], ["대회 하루", [668, 891], "668~891kcal"]],
     "food_title": "...", "foods": [{"crop": [...], "name": "콜라", "amt": "250mL", "kcal": "약 100kcal", "games": "약 1게임"}],
     "todo": "...", "source": "줄1\\n줄2"}"""
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE
    WH = (255, 255, 255)
    PALE = (255, 222, 196)
    img = Image.new("RGB", (W, H), WH)
    import numpy as np
    a = np.array(Image.open(root / spec["art"]).convert("RGB"))
    a[(a >= 246).all(axis=2)] = 255          # 그림 바탕의 거의 흰색을 카드 흰색과 맞춤
    art = Image.fromarray(a)
    hx, hy, hw = spec["hero_box"]
    hero = art.crop(tuple(spec["hero"]))
    hero = hero.resize((hw, int(hero.height * hw / hero.width)), Image.LANCZOS)
    img.paste(hero, (hx, hy))
    d = ImageDraw.Draw(img)
    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    d.text((72, 128), spec["lead"], font=font("ExtraBold", 56), fill=BINK)
    fb = font("ExtraBold", spec.get("big_size", 150))
    fp = font("ExtraBold", 44)
    x, y = 72, 196
    if spec.get("big_pre"):
        d.text((x, y + 92), spec["big_pre"], font=fp, fill=ORANGE)
        x += d.textlength(spec["big_pre"], font=fp) + 10
    d.text((x, y), spec["big"], font=fb, fill=ORANGE)
    x += d.textlength(spec["big"], font=fb) + 8
    d.text((x, y + 92), spec["unit"], font=fp, fill=ORANGE)
    ny = y + 180
    for line in spec.get("big_note", "").split("\n"):
        d.text((72, ny), line, font=font("SemiBold", 25), fill=BGRAY)
        ny += 36
    y = max(ny, hy + hero.height) + 20
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 22
    d.text((72, y), spec["stack_title"], font=font("ExtraBold", 30), fill=BINK)
    y += 52
    vmax = max(v[1] if isinstance(v[1], (int, float)) else v[1][1] for v in spec["stack"])
    bx0, bx1 = 240, W - 300
    for name, v, label in spec["stack"]:
        d.text((72, y), name, font=font("Bold", 27), fill=BINK)
        if isinstance(v, (int, float)):
            ex = bx0 + (bx1 - bx0) * v / vmax
            d.rounded_rectangle((bx0, y + 5, ex, y + 33), radius=14, fill=ORANGE)
        else:
            lo, hi = v
            ex = bx0 + (bx1 - bx0) * hi / vmax
            d.rounded_rectangle((bx0, y + 5, ex, y + 33), radius=14, fill=PALE)
            d.rounded_rectangle((bx0, y + 5, bx0 + (bx1 - bx0) * lo / vmax, y + 33), radius=14, fill=ORANGE)
        d.text((ex + 14, y), label, font=font("ExtraBold", 27), fill=ORANGE)
        y += 48
    y += 18
    d.text((72, y), spec["food_title"], font=font("ExtraBold", 30), fill=BINK)
    y += 52
    foods = spec["foods"]
    n = len(foods)
    gap = 20
    cw = (W - 144 - gap * (n - 1)) / n
    ih = spec.get("food_img_h", 120)
    ch = ih + 186
    for i, f in enumerate(foods):
        x0 = 72 + i * (cw + gap)
        d.rounded_rectangle((x0, y, x0 + cw, y + ch), radius=24, fill=WH, outline=LINE, width=3)
        fi = art.crop(tuple(f["crop"]))
        sc = min((cw - 40) / fi.width, ih / fi.height)
        fi = fi.resize((int(fi.width * sc), int(fi.height * sc)), Image.LANCZOS)
        img.paste(fi, (int(x0 + (cw - fi.width) / 2), int(y + 16 + (ih - fi.height) / 2)))
        cx = x0 + cw / 2

        def ctext(t, yy, fnt, col):
            d.text((cx - d.textlength(t, font=fnt) / 2, yy), t, font=fnt, fill=col)
        yy = y + 16 + ih + 10
        ctext(f["name"] + " " + f["amt"], yy, font("Bold", 25), BINK)
        ctext(f["kcal"], yy + 40, font("SemiBold", 24), BGRAY)
        ctext(f["games"], yy + 80, font("ExtraBold", 32), ORANGE)
    y += ch + 22
    if spec.get("todo"):
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("Medium", 26), fill=(80, 80, 86))
            y += 37
    yy = H - 100 - 30 * (len(spec["source"].split("\n")) - 1)
    assert y < yy - 8, f"글이 출처와 겹쳐요 (y={y})"
    for line in spec["source"].split("\n"):
        d.text((72, yy), line, font=font("Medium", 19), fill=BGRAY)
        yy += 30
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def make_meal(spec, root):
    """흰 바탕 시간표 카드 (kind "meal", SUN05): 캐릭터 그림 + 큰 숫자 + '몇 시간 전' 가로 막대(음식 그림) + 피할 것 카드.
    그림 한 장(art)에서 부분을 잘라 쓴다(snack 과 같은 방식).
    {"kind": "meal", "tag": "...", "lead": "...", "big": "3~4", "unit": "시간 전", "big_note": "줄1\\n줄2",
     "art": "...", "hero": [x0,y0,x1,y1], "hero_box": [x, y, w], "hours": 4,
     "chart_title": "...", "clock_note": "오전 10시 대회라면", "clock_end": 10,
     "bar_x0": 372, "rows": [{"crop": [...](없어도 됨), "art": "..."(crop 의 그림, 없으면 art), "name": "정식", "sub": "밥·국·반찬", "span": [3, 4], "clock": "오전 6~7시"}],
     "avoid": {"art": "..."(없으면 art), "crop": [...], "title": "...", "text": "줄1\\n줄2"}, "todo": "...", "source": "줄1\\n줄2"}"""
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE
    WH = (255, 255, 255)
    PALE = (255, 222, 196)
    img = Image.new("RGB", (W, H), WH)
    import numpy as np
    def load(path):
        a = np.array(Image.open(root / path).convert("RGB"))
        a[(a >= 246).all(axis=2)] = 255      # 그림 바탕의 거의 흰색을 카드 흰색과 맞춤
        return Image.fromarray(a)
    art = load(spec["art"])
    hx, hy, hw = spec["hero_box"]
    hero = art.crop(tuple(spec["hero"]))
    hero = hero.resize((hw, int(hero.height * hw / hero.width)), Image.LANCZOS)
    img.paste(hero, (hx, hy))
    d = ImageDraw.Draw(img)

    def fit(im, bw, bh):
        sc = min(bw / im.width, bh / im.height)
        return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)

    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    d.text((72, 128), spec["lead"], font=font("ExtraBold", 56), fill=BINK)
    fb = font("ExtraBold", spec.get("big_size", 150))
    fp = font("ExtraBold", 44)
    x, y = 72, 196
    d.text((x, y), spec["big"], font=fb, fill=ORANGE)
    x += d.textlength(spec["big"], font=fb) + 12
    d.text((x, y + 92), spec["unit"], font=fp, fill=ORANGE)
    assert x + d.textlength(spec["unit"], font=fp) < hx + 10, "큰 숫자가 그림과 겹쳐요"
    ny = y + 180
    for line in spec.get("big_note", "").split("\n"):
        d.text((72, ny), line, font=font("SemiBold", 25), fill=BGRAY)
        ny += 36
    y = max(ny, hy + hero.height) + 18
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 22
    d.text((72, y), spec["chart_title"], font=font("ExtraBold", 30), fill=BINK)
    if spec.get("clock_note"):
        fcn = font("SemiBold", 23)
        d.text((W - 72 - d.textlength(spec["clock_note"], font=fcn), y + 6), spec["clock_note"], font=fcn, fill=BGRAY)
    y += 58
    hours = spec.get("hours", 4)
    bx0, bx1 = spec.get("bar_x0", 372), W - 72
    px = lambda h: bx1 - (bx1 - bx0) * h / hours   # 몇 시간 전 → x (오른쪽 끝이 시합)
    rh = spec.get("row_h", 96)
    top = y
    # 세로 눈금선
    for h in range(hours + 1):
        xx = px(h)
        for yy in range(int(top - 6), int(top + rh * len(spec["rows"])), 12):
            d.line((xx, yy, xx, yy + 5), fill=LINE, width=2)
    for i, r in enumerate(spec["rows"]):
        ry = top + i * rh
        nx = 72
        if r.get("crop"):                    # 음식 그림(있을 때만)
            fi = fit(load(r.get("art", spec["art"])).crop(tuple(r["crop"])), 84, rh - 16)
            img.paste(fi, (int(72 + (84 - fi.width) / 2), int(ry + (rh - fi.height) / 2)))
            nx = 172
        d.text((nx, ry + 12), r["name"], font=font("Bold", 27), fill=BINK)
        if r.get("sub"):
            d.text((nx, ry + 50), r["sub"], font=font("Medium", 21), fill=BGRAY)
        assert nx + d.textlength(r["name"], font=font("Bold", 27)) < bx0 - 12, f"이름이 막대와 겹쳐요: {r['name']}"
        lo, hi = r["span"]
        x0, x1 = px(hi), px(lo)
        first = i == 0
        d.rounded_rectangle((x0, ry + 14, x1, ry + 54), radius=20, fill=ORANGE if first else PALE)
        lab = r.get("label", f"{lo}~{hi}시간 전" if lo else f"{hi}시간 이내")
        fl = font("ExtraBold", 24)
        tw = d.textlength(lab, font=fl)
        assert tw < x1 - x0 - 12, f"막대 글자가 넘쳐요: {lab}"
        d.text(((x0 + x1 - tw) / 2, ry + 20), lab, font=fl, fill=WH if first else ORANGE)
        if r.get("clock"):
            fc = font("SemiBold", 21)
            d.text(((x0 + x1 - d.textlength(r["clock"], font=fc)) / 2, ry + 60), r["clock"], font=fc, fill=BGRAY)
    y = top + rh * len(spec["rows"]) + 4
    d.line((bx0, y, bx1, y), fill=BINK, width=3)
    fa = font("SemiBold", 21)
    for h in range(hours + 1):
        xx = px(h)
        d.line((xx, y - 6, xx, y + 6), fill=BINK, width=3)
        t = "시합" if h == 0 else f"{h}시간 전"
        tx = min(max(xx - d.textlength(t, font=fa) / 2, bx0 - 30), bx1 - d.textlength(t, font=fa))
        d.text((tx, y + 12), t, font=fa, fill=ORANGE if h == 0 else BGRAY)
    y += 56
    av = spec.get("avoid")
    if av:
        lines = av["text"].split("\n")
        ch = 70 + 36 * len(lines)
        d.rounded_rectangle((72, y, W - 72, y + ch), radius=24, fill=WH, outline=LINE, width=3)
        fi = fit(load(av.get("art", spec["art"])).crop(tuple(av["crop"])), 100, ch - 30)
        img.paste(fi, (int(96 + (100 - fi.width) / 2), int(y + (ch - fi.height) / 2)))
        d.text((226, y + 20), av["title"], font=font("ExtraBold", 28), fill=BINK)
        yy = y + 64
        for line in lines:
            d.text((226, yy), line, font=font("Medium", 24), fill=(80, 80, 86))
            yy += 36
        y += ch + 22
    if spec.get("todo"):
        for line in spec["todo"].split("\n"):
            d.text((72, y), line, font=font("Medium", 26), fill=(80, 80, 86))
            y += 37
    yy = H - 100 - 30 * (len(spec["source"].split("\n")) - 1)
    assert y < yy - 8, f"글이 출처와 겹쳐요 (y={y})"
    for line in spec["source"].split("\n"):
        d.text((72, yy), line, font=font("Medium", 19), fill=BGRAY)
        yy += 30
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def _key_white(im):
    """테두리와 이어진 흰 배경만 투명하게 하고, 그림 테두리에 맞춰 자른다(ep12.key_white 와 같은 방식)."""
    import numpy as np
    from scipy import ndimage
    from PIL import ImageFilter
    a = np.asarray(im.convert("RGBA")).astype(np.int16)
    rgb = a[..., :3]
    white = (rgb.min(axis=2) > 236) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 14)
    lab, _ = ndimage.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    alpha = np.where(np.isin(lab, list(edge)), 0, 255).astype(np.uint8)
    alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.8)))
    out = Image.fromarray(np.dstack([a[..., :3].astype(np.uint8), alpha]), "RGBA")
    bb = out.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    return out.crop(bb) if bb else out


def make_gap(spec, root):
    """흰 바탕 실제 크기 도식 카드 (kind "gap", SUN06): 캐릭터 그림 + 큰 숫자 + 정면에서 본 핀 두 개와 볼(실제 비율)
    + 치수 화살표 + 오른쪽 비교 카드(보드·동전) + 할 일.
    핀·볼 그림은 art 에서 잘라(pin_crop, ball_crop) 실제 크기(cm × scale px)로 맞춘다.
    {"kind": "gap", "tag": "...", "lead": "...", "big_pre": "약", "big": "3.5", "unit": "cm", "big_note": "줄1\\n줄2",
     "art": "...", "hero": [x0,y0,x1,y1], "hero_box": [x, y, w], "diagram_title": "...", "scale": 9,
     "pin_crop": [...], "ball_crop": [...], "pin_spacing_cm": 30.48, "pin_w_cm": 12.11, "pin_h_cm": 38.1,
     "ball_d_cm": 21.83, "gap_label": "핀 사이 틈 18.4cm", "ball_label": "볼 지름 21.8cm", "over_label": "...",
     "cards": [{"draw": "boards"|"coin", "title": "...", "sub": "..."}], "card_cm_px": 28, "window_cm": 3.45,
     "todo": "줄1\\n줄2", "source": "줄1\\n줄2"}"""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE, LIGHT
    import numpy as np
    WH = (255, 255, 255)
    PALE = (255, 222, 196)
    img = Image.new("RGB", (W, H), WH)
    src = Image.open(root / spec["art"]).convert("RGB")
    a = np.array(src)
    a[(a >= 246).all(axis=2)] = 255
    art = Image.fromarray(a)
    hx, hy, hw = spec["hero_box"]
    hero = art.crop(tuple(spec["hero"]))
    hero = hero.resize((hw, int(hero.height * hw / hero.width)), Image.LANCZOS)
    img.paste(hero, (hx, hy))
    d = ImageDraw.Draw(img)
    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    flead = font("ExtraBold", spec.get("lead_size", 56))
    d.text((72, 128), spec["lead"], font=flead, fill=BINK)
    assert 72 + d.textlength(spec["lead"], font=flead) < hx + 10, "리드가 그림과 겹쳐요"
    fb = font("ExtraBold", spec.get("big_size", 150))
    fp = font("ExtraBold", 44)
    x, y = 72, 196
    if spec.get("big_pre"):
        d.text((x, y + 92), spec["big_pre"], font=fp, fill=ORANGE)
        x += d.textlength(spec["big_pre"], font=fp) + 10
    d.text((x, y), spec["big"], font=fb, fill=ORANGE)
    x += d.textlength(spec["big"], font=fb) + 10
    d.text((x, y + 92), spec["unit"], font=fp, fill=ORANGE)
    assert x + d.textlength(spec["unit"], font=fp) < hx + 10, "큰 숫자가 그림과 겹쳐요"
    ny = y + 180
    for line in spec.get("big_note", "").split("\n"):
        d.text((72, ny), line, font=font("SemiBold", 25), fill=BGRAY)
        ny += 36
    y = max(ny, hy + hero.height) + 18
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 22
    d.text((72, y), spec["diagram_title"], font=font("ExtraBold", 30), fill=BINK)
    y += spec.get("diagram_pad", 66)

    # 도식: 정면에서 본 나란히 선 핀 두 개 + 가운데 볼 (실제 비율)
    s = spec.get("scale", 9)
    cx = spec.get("diagram_cx", 330)
    sp, pw, ph, bd = spec["pin_spacing_cm"], spec["pin_w_cm"], spec["pin_h_cm"], spec["ball_d_cm"]
    gy = y + ph * s                                  # 바닥선
    pin = _key_white(src.crop(tuple(spec["pin_crop"]))).resize((int(pw * s), int(ph * s)), Image.LANCZOS)
    for sx in (-1, 1):
        px0 = cx + sx * sp / 2 * s - pin.width / 2
        img.paste(pin, (int(px0), int(gy - pin.height)), pin)
    ball = _key_white(src.crop(tuple(spec["ball_crop"]))).resize((int(bd * s), int(bd * s)), Image.LANCZOS)
    img.paste(ball, (int(cx - ball.width / 2), int(gy - ball.height)), ball)
    d.line((cx - (sp / 2 + pw / 2) * s - 30, gy, cx + (sp / 2 + pw / 2) * s + 30, gy), fill=LINE, width=3)

    def harrow(x0, x1, yy, col, w=3):
        d.line((x0, yy, x1, yy), fill=col, width=w)
        for xx, dirn in ((x0, 1), (x1, -1)):
            d.polygon([(xx, yy), (xx + dirn * 12, yy - 7), (xx + dirn * 12, yy + 7)], fill=col)
            d.line((xx, yy - 12, xx, yy + 12), fill=col, width=2)

    def ctext(t, cxx, yy, fnt, col):
        d.text((cxx - d.textlength(t, font=fnt) / 2, yy), t, font=fnt, fill=col)

    gl, gr = cx - (sp / 2 - pw / 2) * s, cx + (sp / 2 - pw / 2) * s
    bl, br = cx - bd / 2 * s, cx + bd / 2 * s
    # 틈과 볼 가장자리 세로 점선
    for xx, col in ((gl, BGRAY), (gr, BGRAY)):
        for yy in range(int(gy - pin.height * 0.32), int(gy + 40), 10):
            d.line((xx, yy, xx, yy + 5), fill=col, width=2)
    y1 = gy + 34
    harrow(gl, gr, y1, BGRAY)
    ctext(spec["gap_label"], cx, y1 + 14, font("Bold", 24), BGRAY)
    y2 = y1 + 70
    harrow(bl, br, y2, BINK)
    d.line((bl, y2, gl, y2), fill=ORANGE, width=7)
    d.line((gr, y2, br, y2), fill=ORANGE, width=7)
    ctext(spec["ball_label"], cx, y2 + 14, font("Bold", 24), BINK)
    if spec.get("over_label"):
        ctext(spec["over_label"], cx, y2 + 50, font("ExtraBold", 24), ORANGE)
        yend = y2 + 50 + 34
    else:
        yend = y2 + 44
    assert bl > 60 and cx + (sp / 2 + pw / 2) * s < spec.get("cards_x", 640) - 10, "도식이 카드와 겹쳐요"

    # 오른쪽 비교 카드
    cards = spec.get("cards", [])
    kx0, kx1 = spec.get("cards_x", 640), W - 72
    ktop = y - 6
    kh = (yend - ktop - 20 * (len(cards) - 1)) / max(1, len(cards))
    cm = spec.get("card_cm_px", 28)
    win = spec.get("window_cm", 3.45) * cm
    for i, c in enumerate(cards):
        ky = ktop + i * (kh + 20)
        d.rounded_rectangle((kx0, ky, kx1, ky + kh), radius=24, fill=WH, outline=LINE, width=3)
        kcx = (kx0 + kx1) / 2
        gy0 = ky + 26
        gh = kh - 140
        if c["draw"] == "boards":
            n = c.get("n", 4)
            bw = c.get("board_cm", 2.70) * cm
            bx = kcx - n * bw / 2
            for j in range(n):
                d.rectangle((bx + j * bw, gy0, bx + (j + 1) * bw, gy0 + gh), fill=LIGHT if j % 2 == 0 else (236, 236, 232))
                d.line((bx + j * bw, gy0, bx + j * bw, gy0 + gh), fill=(205, 205, 200), width=2)
            d.line((bx + n * bw, gy0, bx + n * bw, gy0 + gh), fill=(205, 205, 200), width=2)
            wx = bx + bw * c.get("win_from", 1)
            d.rounded_rectangle((wx, gy0 + gh / 2 - 13, wx + win, gy0 + gh / 2 + 13), radius=13, fill=ORANGE)
        else:  # coin
            r = c.get("coin_cm", 2.65) * cm / 2
            tot = 2 * r + 34 + win
            ox = kcx - tot / 2
            ccy = gy0 + gh / 2
            d.ellipse((ox, ccy - r, ox + 2 * r, ccy + r), fill=(232, 232, 228), outline=(190, 190, 186), width=3)
            d.ellipse((ox + 7, ccy - r + 7, ox + 2 * r - 7, ccy + r - 7), outline=(205, 205, 200), width=2)
            wx = ox + 2 * r + 34
            d.rounded_rectangle((wx, ccy - 13, wx + win, ccy + 13), radius=13, fill=ORANGE)
        if c.get("bar_label"):              # 주황 막대 옆에 막대 길이 표시
            fbl = font("ExtraBold", 22)
            byc = gy0 + gh / 2
            assert wx + win + 12 + d.textlength(c["bar_label"], font=fbl) < kx1 - 16, "막대 글자가 카드를 넘어요"
            d.text((wx + win + 12, byc - 14), c["bar_label"], font=fbl, fill=ORANGE)
        ft = font("ExtraBold", 27)
        assert d.textlength(c["title"], font=ft) < kx1 - kx0 - 30, f"카드 제목이 넘쳐요: {c['title']}"
        ctext(c["title"], kcx, ky + kh - 100, ft, BINK)
        fs = font("Medium", 21)
        for k, line in enumerate(c.get("sub", "").split("\n")):
            assert d.textlength(line, font=fs) < kx1 - kx0 - 30, f"카드 설명이 넘쳐요: {line}"
            ctext(line, kcx, ky + kh - 60 + k * 30, fs, BGRAY)
    y = yend + 26
    if spec.get("todo"):
        for line in spec["todo"].split("\n"):
            assert d.textlength(line, font=font("Medium", 26)) < W - 144, f"할 일이 넘쳐요: {line}"
            d.text((72, y), line, font=font("Medium", 26), fill=(80, 80, 86))
            y += 37
    yy = H - 100 - 30 * (len(spec["source"].split("\n")) - 1)
    assert y < yy - 8, f"글이 출처와 겹쳐요 (y={y})"
    for line in spec["source"].split("\n"):
        assert d.textlength(line, font=font("Medium", 19)) < W - 144, f"출처가 넘쳐요: {line}"
        d.text((72, yy), line, font=font("Medium", 19), fill=BGRAY)
        yy += 30
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def make_warmup(spec, root):
    """흰 바탕 단계 카드 (kind "warmup", SUN07): 캐릭터 그림 + 큰 숫자 + 단계 카드 3장(단계마다 작은 캐릭터) + 시각 막대.
    그림 한 장(art)에서 부분을 잘라 쓴다(snack 과 같은 방식). steps[].art 가 있으면 그 그림에서 자른다.
    {"kind": "warmup", "tag": "...", "lead": "...", "big": "15~21", "unit": "분", "big_note": "줄1\\n줄2",
     "art": "...", "hero": [x0,y0,x1,y1], "hero_box": [x, y, w],
     "steps_title": "...", "clock_note": "...",
     "steps": [{"crop": [x0,y0,x1,y1], "art": "..."(없으면 art), "name": "몸 풀기", "time": "5~7분", "text": "줄1\\n줄2"}],
     "timeline": {"ticks": ["6시 39분", "6시 46분", "6시 53분", "7시 게임"], "seg": ["7분", "7분", "7분"]},
     "todo": "줄1\\n줄2", "source": "줄1\\n줄2"}"""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from brand import ORANGE, INK as BINK, GRAY as BGRAY, LINE
    import numpy as np
    WH = (255, 255, 255)
    PALE = (255, 222, 196)
    MID = (255, 170, 110)
    img = Image.new("RGB", (W, H), WH)

    def load(path):
        a = np.array(Image.open(root / path).convert("RGB"))
        a[(a >= 246).all(axis=2)] = 255      # 그림 바탕의 거의 흰색을 카드 흰색과 맞춤
        return Image.fromarray(a)

    def fit(im, bw, bh):
        sc = min(bw / im.width, bh / im.height)
        return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)

    art = load(spec["art"])
    hx, hy, hw = spec["hero_box"]
    hero = art.crop(tuple(spec["hero"]))
    hero = hero.resize((hw, int(hero.height * hw / hero.width)), Image.LANCZOS)
    img.paste(hero, (hx, hy))
    d = ImageDraw.Draw(img)

    if spec.get("tag"):
        d.text((72, 70), spec["tag"], font=font("SemiBold", 26), fill=BGRAY)
    fl = font("ExtraBold", 56)
    assert 72 + d.textlength(spec["lead"], font=fl) < hx - 10, "리드가 그림과 겹쳐요"
    d.text((72, 128), spec["lead"], font=fl, fill=BINK)
    fb = font("ExtraBold", spec.get("big_size", 150))
    fp = font("ExtraBold", 44)
    x, y = 72, 196
    d.text((x, y), spec["big"], font=fb, fill=ORANGE)
    x += d.textlength(spec["big"], font=fb) + 12
    d.text((x, y + 92), spec["unit"], font=fp, fill=ORANGE)
    assert x + d.textlength(spec["unit"], font=fp) < hx + 10, "큰 숫자가 그림과 겹쳐요"
    ny = y + 180
    fn = font("SemiBold", 25)
    for line in spec.get("big_note", "").split("\n"):
        assert 72 + d.textlength(line, font=fn) < hx - 6, f"설명이 그림과 겹쳐요: {line}"
        d.text((72, ny), line, font=fn, fill=BGRAY)
        ny += 36
    y = max(ny, hy + hero.height) + 18
    d.line((72, y, W - 72, y), fill=LINE, width=2)
    y += 22
    d.text((72, y), spec["steps_title"], font=font("ExtraBold", 30), fill=BINK)
    if spec.get("clock_note"):
        fcn = font("SemiBold", 23)
        d.text((W - 72 - d.textlength(spec["clock_note"], font=fcn), y + 6), spec["clock_note"], font=fcn, fill=BGRAY)
    y += 60

    # 단계 카드 3장
    steps = spec["steps"]
    gap = 22
    cw = (W - 144 - gap * (len(steps) - 1)) / len(steps)
    ch = spec.get("card_h", 352)
    fig_h = spec.get("fig_h", 150)
    fname = font("ExtraBold", 30)
    ftime = font("ExtraBold", 23)
    ftext = font("Medium", 22)
    for i, s in enumerate(steps):
        x0 = 72 + i * (cw + gap)
        x1 = x0 + cw
        d.rounded_rectangle((x0, y, x1, y + ch), radius=24, fill=WH, outline=LINE, width=3)
        fi = fit(load(s.get("art", spec["art"])).crop(tuple(s["crop"])), cw - 40, fig_h)
        img.paste(fi, (int(x0 + (cw - fi.width) / 2), int(y + 18 + (fig_h - fi.height))))
        by = y + 18 + fig_h + 16
        # 번호 동그라미 + 이름
        r = 19
        d.ellipse((x0 + 20, by, x0 + 20 + 2 * r, by + 2 * r), fill=ORANGE)
        fnum = font("ExtraBold", 24)
        num = str(i + 1)
        d.text((x0 + 20 + r - d.textlength(num, font=fnum) / 2, by + 4), num, font=fnum, fill=WH)
        d.text((x0 + 20 + 2 * r + 10, by - 1), s["name"], font=fname, fill=BINK)
        assert x0 + 20 + 2 * r + 10 + d.textlength(s["name"], font=fname) < x1 - 12, f"단계 이름이 넘쳐요: {s['name']}"
        # 시간 알약
        py = by + 50
        tw = d.textlength(s["time"], font=ftime)
        d.rounded_rectangle((x0 + 20, py, x0 + 20 + tw + 28, py + 36), radius=18, fill=PALE)
        d.text((x0 + 34, py + 4), s["time"], font=ftime, fill=ORANGE)
        ty = py + 50
        for line in s["text"].split("\n"):
            assert d.textlength(line, font=ftext) < cw - 36, f"단계 설명이 넘쳐요: {line}"
            d.text((x0 + 20, ty), line, font=ftext, fill=(80, 80, 86))
            ty += 32
        assert ty < y + ch - 8, f"단계 카드 글이 넘쳐요: {s['name']}"
    y += ch + 30

    # 시각 막대
    tl = spec.get("timeline")
    if tl:
        n = len(tl["seg"])
        bx0, bx1 = 72, W - 72
        sw = (bx1 - bx0) / n
        cols = [ORANGE, MID, PALE]
        fs = font("ExtraBold", 24)
        for i, lab in enumerate(tl["seg"]):
            sx0 = bx0 + i * sw
            sx1 = sx0 + sw
            d.rounded_rectangle((sx0 + (0 if i == 0 else 3), y, sx1 - (0 if i == n - 1 else 3), y + 44), radius=22 if i in (0, n - 1) else 6, fill=cols[i % 3])
            if 0 < i < n - 1:                  # 가운데 칸은 네모, 양 끝 칸은 바깥쪽만 둥글게
                d.rectangle((sx0 + 3, y, sx1 - 3, y + 44), fill=cols[i % 3])
            elif i == 0 and n > 1:
                d.rectangle((sx0 + 22, y, sx1 - 3, y + 44), fill=cols[i % 3])
            elif n > 1:
                d.rectangle((sx0 + 3, y, sx1 - 22, y + 44), fill=cols[i % 3])
            t = f"{i + 1}단계 {lab}"
            d.text(((sx0 + sx1 - d.textlength(t, font=fs)) / 2, y + 8), t, font=fs, fill=WH if i < 2 else ORANGE)
        y += 54
        fa = font("SemiBold", 22)
        for i, t in enumerate(tl["ticks"]):
            xx = bx0 + i * sw
            d.line((xx, y - 6, xx, y + 4), fill=BINK, width=3)
            tx = min(max(xx - d.textlength(t, font=fa) / 2, bx0), bx1 - d.textlength(t, font=fa))
            d.text((tx, y + 10), t, font=fa, fill=ORANGE if i == len(tl["ticks"]) - 1 else BGRAY)
        y += 58

    if spec.get("todo"):
        ft = font("Medium", 26)
        for line in spec["todo"].split("\n"):
            assert d.textlength(line, font=ft) < W - 144, f"할 일이 넘쳐요: {line}"
            d.text((72, y), line, font=ft, fill=(80, 80, 86))
            y += 37
    yy = H - 100 - 30 * (len(spec["source"].split("\n")) - 1)
    assert y < yy - 8, f"글이 출처와 겹쳐요 (y={y})"
    for line in spec["source"].split("\n"):
        assert d.textlength(line, font=font("Medium", 19)) < W - 144, f"출처가 넘쳐요: {line}"
        d.text((72, yy), line, font=font("Medium", 19), fill=BGRAY)
        yy += 30
    d.text((72, H - 64), "@enbowl_korea", font=font("SemiBold", 22), fill=BGRAY)
    return img


def make(spec, root):
    pal = spec.get("palette", {})
    if spec.get("kind") == "warmup":
        return make_warmup(spec, root)
    if spec.get("kind") == "gap":
        return make_gap(spec, root)
    if spec.get("kind") == "meal":
        return make_meal(spec, root)
    if spec.get("kind") == "snack":
        return make_snack(spec, root)
    if spec.get("kind") == "poster":
        return make_poster(spec, root)
    if spec.get("kind") == "calorie":
        return make_calorie(spec, root)
    if spec.get("kind") == "angle":
        return make_angle(spec, root)
    if spec.get("kind") == "body":
        return make_body(spec, root)
    if spec.get("kind") == "pins":
        return make_pins(spec, root)
    if spec.get("kind") == "motion":
        return make_motion(spec, root)
    if spec.get("kind") == "phases":
        return make_phases(spec, root)
    if spec.get("kind") == "myth":
        return make_myth(spec, root, tuple(pal.get("main", (88, 60, 160))), tuple(pal.get("mark", (255, 220, 90))))
    if spec.get("kind") == "homework":
        return make_homework(spec, root, tuple(pal.get("main", (88, 60, 160))), tuple(pal.get("mark", (255, 220, 90))))
    return make_legacy(spec, root)


def make_legacy(spec, root):
    pal = spec.get("palette", {})
    main = tuple(pal.get("main", (88, 60, 160)))
    mark = tuple(pal.get("mark", (255, 220, 90)))
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # 상단 라벨
    label = f"BOWLING SUNDAY · {spec['type']}"
    f = font("Bold", 30)
    tw = d.textlength(label, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 26, 56, W / 2 + tw / 2 + 26, 108), radius=26, fill=main)
    d.text((W / 2 - tw / 2, 62), label, font=f, fill=(255, 255, 255))

    # 헤드라인 (형광펜 마킹)
    y = rich_center(d, 140, spec["headline"], font("ExtraBold", 72), 92, INK, mark=mark)
    if spec.get("sub"):
        y = rich_center(d, y + 6, spec["sub"], font("Medium", 36), 50, GRAY)

    # 그림
    top = int(y + 34)
    size = min(H - top - 60, W - 80)
    art = Image.open(root / spec["art"]).convert("RGB").resize((size, size), Image.LANCZOS)
    art = rounded(art, 44)
    img.paste(art, (int((W - size) / 2), top), art)

    # 하단 브랜드
    f = font("SemiBold", 26)
    t = "@enbowl_korea"
    d.text(((W - d.textlength(t, font=f)) / 2, H - 46), t, font=f, fill=(170, 170, 176))
    return img


if __name__ == "__main__":
    post = Path(sys.argv[1])
    root = Path(__file__).resolve().parent.parent.parent
    spec = json.loads((post / "content.json").read_text(encoding="utf-8"))["sun"]
    make(spec, root).save(post / "image.jpg", quality=92)
    print("저장:", post / "image.jpg")
