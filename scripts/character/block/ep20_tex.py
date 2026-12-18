"""EP.20 브런스윅 정비표(2026 PERFECT KOREA-2) 도식 텍스처. 패턴표 이미지를 쓰지 않고 숫자만 가져와 코드로 다시 그린다.
연구실 세로 화면(1.75 x 2.5 m)에 붙일 2800x4000 그림과, 레인 위 구역 띠 색을 만든다.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
TEX = os.path.join(HERE, "tex")
TW, TH = 2800, 4000

# ---------------- 패턴표 숫자 (준서님이 PDF 에서 뽑아 준 값 그대로) ----------------
ZONE_END = [5, 12, 19, 26, 33, 39, 43]
ZONE_VOL = [4.89, 5.77, 4.91, 3.98, 2.76, 1.71, 0.15]
ROWS = """15 15 15 15 20 20 25 30 35 45 60 70 80 90 100 100 100 100 100 100 100 100 100 100 100 100 100 90 80 70 60 45 35 30 25 20 15 15 15
0 5 5 7 10 10 20 20 30 40 50 60 70 80 90 90 90 90 90 90 90 90 90 90 90 90 90 80 70 60 50 40 30 20 20 10 5 5 0
0 0 2 5 5 5 15 15 25 30 40 50 60 70 80 80 80 80 80 80 80 80 80 80 80 80 80 70 60 50 45 35 25 15 10 5 2 0 0
0 0 0 0 2 2 5 10 20 25 30 40 50 60 65 65 65 65 65 65 65 65 65 65 65 65 65 65 50 50 40 30 20 10 5 2 0 0 0
0 0 0 0 0 0 2 5 10 15 20 30 40 50 50 50 50 50 50 50 50 50 50 50 50 50 50 40 30 20 15 10 5 2 0 0 0 0 0
0 0 0 0 0 0 0 0 2 5 10 20 30 30 40 40 40 40 40 40 40 40 40 40 40 40 40 30 20 10 5 2 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0 0 0 2 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 2 0 0 0 0 0 0 0 0 0"""
Z = [list(map(int, r.split())) for r in ROWS.splitlines()]
assert len(Z) == 7 and all(len(r) == 39 for r in Z)
BOARD_NAMES = [f"L{i}" for i in range(1, 20)] + ["C20"] + [f"R{i}" for i in range(19, 0, -1)]
ZONE_RATIO_L = ["5.2 : 1", "8.6 : 1", "###", "###", "###", "", "", ""]
ZONE_RATIO_R = ["4.0 : 1", "5.2 : 1", "7.0 : 1", "8.7 : 1", "###", "", "", ""]

NAVY = (32, 34, 52)
INK = (40, 42, 58)
GRAY = (150, 154, 168)
LINE = (214, 218, 228)
ORANGE = (255, 114, 0)
BLUE = (40, 96, 210)
BG = (250, 251, 253)
ZCOL = [(28, 70, 170), (45, 110, 215), (70, 150, 235), (105, 185, 240), (140, 205, 235), (175, 220, 232), (205, 232, 236)]


def font(w, s):
    return ImageFont.truetype(os.path.join(ROOT, f"fonts/Pretendard-{w}.otf"), s)


def heat(u):
    """오일 단위 0~100 → 색 (0 은 거의 흰색, 100 은 진한 파랑)"""
    k = u / 100.0
    a, b = (244, 247, 252), (30, 72, 180)
    return tuple(int(a[i] + (b[i] - a[i]) * k ** 0.8) for i in range(3))


def new():
    im = Image.new("RGB", (TW, TH), BG)
    return im, ImageDraw.Draw(im)


def header(d, title, sub=None):
    d.rectangle((0, 0, TW, 300), fill=NAVY)
    d.text((140, 150), title, font=font("Black", 130), fill=(255, 255, 255), anchor="lm")
    if sub:
        d.text((TW - 140, 150), sub, font=font("Bold", 74), fill=(255, 190, 140), anchor="rm")


def table(d, x0, y0, cw, rh, hl=None, nums=True, fs=None):
    """보드별 표 (줄 = 구역, 칸 = 보드 L1..C20..R1). hl: {(zone_idx, board_idx): 색}"""
    fs = fs or int(cw * 0.42)
    d.text((x0, y0 - rh * 1.6), "7 Pin Side", font=font("Bold", int(rh * 0.5)), fill=GRAY, anchor="lm")
    d.text((x0 + cw * 39, y0 - rh * 1.6), "10 Pin Side", font=font("Bold", int(rh * 0.5)), fill=GRAY, anchor="rm")
    for j, nm in enumerate(BOARD_NAMES):
        if nm in ("L1", "L5", "L10", "L15", "C20", "R15", "R10", "R5", "R1"):
            d.text((x0 + cw * (j + 0.5), y0 - rh * 0.55), nm, font=font("Bold", int(rh * 0.42)), fill=INK, anchor="mm")
    for i, row in enumerate(Z):
        y = y0 + i * rh
        for j, u in enumerate(row):
            x = x0 + j * cw
            d.rectangle((x, y, x + cw, y + rh), fill=heat(u), outline=(255, 255, 255), width=3)
            if nums:
                d.text((x + cw / 2, y + rh / 2), str(u), font=font("Bold", fs), fill=(255, 255, 255) if u >= 55 else INK, anchor="mm")
    if hl:
        for (i, j), c in hl.items():
            x, y = x0 + j * cw, y0 + i * rh
            d.rectangle((x + 2, y + 2, x + cw - 2, y + rh - 2), outline=c, width=max(8, int(cw * 0.12)))


def zone_labels(d, x0, y0, rh):
    for i in range(7):
        d.text((x0, y0 + (i + 0.5) * rh), f"Zone {i + 1}", font=font("Black", int(rh * 0.42)), fill=NAVY, anchor="rm")


def save(im, name):
    os.makedirs(TEX, exist_ok=True)
    p = os.path.join(TEX, name + ".png")
    im.save(p)
    return p


# ---------------- 화면 그림 ----------------
def t_info():
    im, d = new()
    header(d, "Pattern Information", "1단계")
    rows = [("Date", "12-Jun-2026", False), ("Pattern Type", "SPORT", True), ("Pattern Difficulty", "HIGH", True),
            ("Pattern Volume", "24.17 mL", True), ("Pattern Name", "26PERKO2", False), ("Split Pattern", "No", False),
            ("Start Oiling", "6", False)]
    y = 520
    for k, v, big in rows:
        h = 430 if big else 300
        d.rounded_rectangle((140, y, TW - 140, y + h - 40), 40, fill=(255, 255, 255), outline=ORANGE if big else LINE, width=14 if big else 6)
        d.text((240, y + (h - 40) / 2), k, font=font("Bold", 110 if big else 90), fill=GRAY if not big else INK, anchor="lm")
        d.text((TW - 240, y + (h - 40) / 2), v, font=font("Black", 190 if big else 110), fill=ORANGE if big else INK, anchor="rm")
        y += h
    d.text((TW / 2, TH - 200), "Brunswick · DIRECT+ Conditioning System · MAX", font=font("Bold", 80), fill=GRAY, anchor="mm")
    return save(im, "ep20_info")


VOL_X0, VOL_X1, VOL_Y = 260, 2540, 2150
VOL_MAX = 35.0


def vol_x(ml):
    return VOL_X0 + (VOL_X1 - VOL_X0) * ml / VOL_MAX


def t_vol():
    im, d = new()
    header(d, "Pattern Volume", "1단계")
    d.text((TW / 2, 900), "24.17 mL", font=font("Black", 420), fill=ORANGE, anchor="mm")
    d.text((TW / 2, 1300), "브런스윅 MAX 매뉴얼의 오일량 구분", font=font("Bold", 110), fill=INK, anchor="mm")
    segs = [(0, 19, (214, 228, 250), "적은 양", "19 mL 미만"), (19, 25, (255, 200, 150), "중간 양", "19~25 mL"),
            (25, VOL_MAX, (200, 206, 222), "많은 양", "25 mL 초과")]
    for a, b, c, nm, rng in segs:
        d.rectangle((vol_x(a), VOL_Y - 160, vol_x(b), VOL_Y + 160), fill=c, outline=(255, 255, 255), width=10)
        d.text(((vol_x(a) + vol_x(b)) / 2, VOL_Y + 330), nm, font=font("Black", 120), fill=INK, anchor="mm")
        d.text(((vol_x(a) + vol_x(b)) / 2, VOL_Y + 480), rng, font=font("Bold", 92), fill=GRAY, anchor="mm")
    for v in (19, 25):
        d.text((vol_x(v), VOL_Y - 260), str(v), font=font("Black", 110), fill=INK, anchor="mm")
    mx = vol_x(24.17)
    d.polygon([(mx - 90, VOL_Y - 560), (mx + 90, VOL_Y - 560), (mx, VOL_Y - 380)], fill=ORANGE)
    d.line((mx, VOL_Y - 380, mx, VOL_Y + 170), fill=ORANGE, width=18)
    d.text((mx, VOL_Y - 660), "24.17", font=font("Black", 120), fill=ORANGE, anchor="mm")
    d.text((TW / 2, TH - 200), "Brunswick MAX Operation & Service Manual (2022)", font=font("Bold", 76), fill=GRAY, anchor="mm")
    return save(im, "ep20_vol")


TAB_X0, TAB_Y0, TAB_CW, TAB_RH = 400, 1100, 60, 250


def t_table(name, hl=None, sub="3단계"):
    im, d = new()
    header(d, "Zone 별 보드 오일", sub)
    d.text((TW / 2, 520), "한 줄 = 한 구역 · 한 칸 = 보드 하나 · 숫자 = Units of Oil (0~100)", font=font("Bold", 84), fill=INK, anchor="mm")
    zone_labels(d, TAB_X0 - 30, TAB_Y0, TAB_RH)
    table(d, TAB_X0, TAB_Y0, TAB_CW, TAB_RH, hl=hl, fs=31)
    # 범례
    y = TAB_Y0 + 7 * TAB_RH + 220
    for i in range(11):
        u = i * 10
        d.rectangle((400 + i * 180, y, 400 + i * 180 + 170, y + 120), fill=heat(u))
        d.text((400 + i * 180 + 85, y + 200), str(u), font=font("Bold", 70), fill=INK, anchor="mm")
    d.text((400, y - 90), "Units of Oil", font=font("Black", 90), fill=NAVY, anchor="lm")
    # 구역 끝 거리
    y2 = y + 420
    d.text((400, y2), "Zone End Distance", font=font("Black", 90), fill=NAVY, anchor="lm")
    for i, e in enumerate(ZONE_END):
        x = 400 + i * 300
        d.rounded_rectangle((x, y2 + 100, x + 270, y2 + 300), 30, fill=(255, 255, 255), outline=LINE, width=6)
        d.text((x + 135, y2 + 200), str(e), font=font("Black", 110), fill=ORANGE if e == 43 else INK, anchor="mm")
        d.text((x + 135, y2 + 380), f"Z{i + 1}", font=font("Bold", 70), fill=GRAY, anchor="mm")
    return save(im, name)


GR_X0, GR_X1, GR_Y0, GR_Y1 = 330, 2560, 900, 2900


def t_stack(k):
    """구역 1..k 까지 쌓아 그린 그래프 (가로 보드, 세로 Units of Oil 0~100)"""
    im, d = new()
    header(d, "구역별 오일 그래프", "3단계")
    for v in range(0, 101, 20):
        y = GR_Y1 - (GR_Y1 - GR_Y0) * v / 100
        d.line((GR_X0, y, GR_X1, y), fill=LINE, width=6)
        d.text((GR_X0 - 40, y), str(v), font=font("Bold", 80), fill=GRAY, anchor="rm")
    d.text((GR_X0 - 40, GR_Y0 - 150), "Units of Oil", font=font("Black", 86), fill=NAVY, anchor="lm")
    cw = (GR_X1 - GR_X0) / 39
    for i in range(k):
        pts = [(GR_X0, GR_Y1)]
        for j, u in enumerate(Z[i]):
            y = GR_Y1 - (GR_Y1 - GR_Y0) * u / 100
            pts += [(GR_X0 + j * cw, y), (GR_X0 + (j + 1) * cw, y)]
        pts.append((GR_X1, GR_Y1))
        d.polygon(pts, fill=ZCOL[i], outline=(255, 255, 255))
        d.line(pts[1:-1], fill=(255, 255, 255), width=8)
    for j, nm in enumerate(BOARD_NAMES):
        if nm in ("L1", "L10", "C20", "R10", "R1"):
            d.text((GR_X0 + cw * (j + 0.5), GR_Y1 + 90), nm, font=font("Bold", 76), fill=INK, anchor="mm")
    # 범례
    for i in range(7):
        x = 330 + (i % 4) * 600
        y = 3250 + (i // 4) * 220
        on = i < k
        d.rectangle((x, y, x + 130, y + 130), fill=ZCOL[i] if on else (236, 238, 242))
        d.text((x + 170, y + 65), f"Zone {i + 1}", font=font("Black", 96), fill=INK if on else (200, 202, 210), anchor="lm")
    return save(im, f"ep20_stack{k}")


def t_lr():
    im, d = new()
    header(d, "Zone Ratio · 좌우 따로", "4단계")
    # 좌우 값 차이 예시: 1구역 4번 보드
    d.text((TW / 2, 560), "1구역 4번 보드", font=font("Black", 120), fill=NAVY, anchor="mm")
    for k, (lab, v) in enumerate((("L4", 15), ("R4", 20))):
        x = 700 + k * 1400
        d.rounded_rectangle((x - 450, 700, x + 450, 1300), 50, fill=heat(v), outline=ORANGE, width=16)
        d.text((x, 860), lab, font=font("Black", 130), fill=INK, anchor="mm")
        d.text((x, 1110), str(v), font=font("Black", 260), fill=ORANGE, anchor="mm")
    d.text((TW / 2, 1000), "≠", font=font("Black", 260), fill=INK, anchor="mm")
    # Zone Ratio 표
    y0 = 1600
    d.text((140, y0), "Zone Ratio", font=font("Black", 110), fill=NAVY, anchor="lm")
    cw = 300
    x0 = 420
    for i in range(8):
        d.text((x0 + cw * (i + 0.5), y0 + 170), str(i + 1), font=font("Black", 90), fill=GRAY, anchor="mm")
    for r, (lab, vals) in enumerate((("L", ZONE_RATIO_L), ("R", ZONE_RATIO_R))):
        y = y0 + 260 + r * 260
        d.text((x0 - 60, y + 110), lab, font=font("Black", 130), fill=NAVY, anchor="rm")
        for i, v in enumerate(vals):
            x = x0 + cw * i
            hl = i == 0
            d.rectangle((x, y, x + cw, y + 220), fill=(255, 240, 228) if hl else (255, 255, 255), outline=ORANGE if hl else LINE, width=12 if hl else 5)
            d.text((x + cw / 2, y + 110), v, font=font("Black", 80 if v != "###" else 70), fill=INK if v != "###" else GRAY, anchor="mm")
    # USBC Ratio Definitions (패턴표에 적힌 그대로)
    y = 2650
    d.text((140, y), "USBC Ratio Definitions", font=font("Black", 110), fill=NAVY, anchor="lm")
    defs = [("SPORT", "< 4 : 1"), ("CHALLENGE", "4-8 : 1"), ("RECREATIONAL", "> 8 : 1")]
    for i, (a, b) in enumerate(defs):
        yy = y + 160 + i * 260
        d.rounded_rectangle((140, yy, TW - 140, yy + 220), 30, fill=(255, 255, 255), outline=LINE, width=6)
        d.text((240, yy + 110), a, font=font("Black", 100), fill=INK, anchor="lm")
        d.text((TW - 240, yy + 110), b, font=font("Black", 110), fill=ORANGE, anchor="rm")
    d.text((TW / 2, TH - 170), "비율이 낮을수록 어려운 패턴 (USBC)", font=font("Black", 104), fill=INK, anchor="mm")
    return save(im, "ep20_lr")


def t_hook():
    """정비표 전체를 한 장에 줄여 그린 그림 (처음 받는 정비표 느낌)"""
    im, d = new()
    d.rectangle((0, 0, TW, 230), fill=NAVY)
    d.text((120, 115), "Brunswick", font=font("Black", 120), fill=(255, 255, 255), anchor="lm")
    d.text((TW - 120, 115), "DIRECT+ Conditioning System · MAX", font=font("Bold", 70), fill=(255, 190, 140), anchor="rm")
    # 맨 위 칸들
    boxes = [("Pattern Information", ["Pattern Type  SPORT", "Difficulty  HIGH", "Volume  24.17 mL"]),
             ("Pattern Parameters", ["Split Pattern  No", "Start Oiling  6", "Name  26PERKO2"]),
             ("Supplies Information", ["Cleaner  MAX10", "Mixture  9 : 1", "Spray End  50"])]
    for i, (t, ls) in enumerate(boxes):
        x = 100 + i * 880
        d.rounded_rectangle((x, 320, x + 840, 900), 30, fill=(255, 255, 255), outline=LINE, width=6)
        d.text((x + 40, 400), t, font=font("Black", 64), fill=NAVY, anchor="lm")
        for k, s in enumerate(ls):
            d.text((x + 40, 530 + k * 120), s, font=font("Bold", 62), fill=INK, anchor="lm")
    zone_labels(d, 330, 1180, 150)
    table(d, 360, 1180, 58, 150, nums=True, fs=24)
    # 쌓은 그래프 (작게)
    x0, x1, y0, y1 = 360, 2622, 2500, 3200
    cw = (x1 - x0) / 39
    for i in range(7):
        pts = [(x0, y1)]
        for j, u in enumerate(Z[i]):
            y = y1 - (y1 - y0) * u / 100
            pts += [(x0 + j * cw, y), (x0 + (j + 1) * cw, y)]
        pts.append((x1, y1))
        d.polygon(pts, fill=ZCOL[i])
    d.text((x0, y0 - 80), "Units of Oil", font=font("Black", 60), fill=NAVY, anchor="lm")
    # 구역 구성 막대
    y = 3400
    for i, e in enumerate(ZONE_END):
        a = 0 if i == 0 else ZONE_END[i - 1]
        xa, xb = 360 + (x1 - 360) * a / 60, 360 + (x1 - 360) * e / 60
        d.rectangle((xa, y, xb, y + 180), fill=ZCOL[i], outline=(255, 255, 255), width=6)
        d.text((xb, y + 260), str(e), font=font("Black", 60), fill=INK, anchor="mm")
    d.text((360, y - 70), "Zone Layout", font=font("Black", 60), fill=NAVY, anchor="lm")
    return save(im, "ep20_hook")


def t_paper():
    """앤볼이 든 종이 (작은 정비표 모양)"""
    im = Image.new("RGB", (600, 840), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 600, 70), fill=NAVY)
    for i in range(7):
        for j in range(39):
            u = Z[i][j]
            d.rectangle((40 + j * 13.3, 300 + i * 34, 40 + (j + 1) * 13.3, 300 + (i + 1) * 34), fill=heat(u))
    for k in range(4):
        d.rectangle((40, 110 + k * 40, 260 + (k % 2) * 120, 130 + k * 40), fill=(200, 204, 214))
    for i in range(7):
        d.rectangle((40 + i * 75, 600, 40 + (i + 1) * 75, 680), fill=ZCOL[i])
    return save(im, "ep20_paper")


def make_all():
    out = {"info": t_info(), "vol": t_vol(), "table": t_table("ep20_table"),
           "units": t_table("ep20_units", hl={**{(0, j): ORANGE for j in range(14, 27)},
                                              **{(0, j): (40, 96, 210) for j in (0, 1, 2, 3, 36, 37, 38)}}),
           "lr": t_lr(), "hook": t_hook(), "paper": t_paper()}
    for k in range(1, 8):
        out[f"stack{k}"] = t_stack(k)
    return out


if __name__ == "__main__":
    import sys
    p = make_all()
    if len(sys.argv) > 1:
        for k, v in p.items():
            Image.open(v).resize((700, 1000)).save(os.path.join(sys.argv[1], f"{k}.png"))
    print(p)
