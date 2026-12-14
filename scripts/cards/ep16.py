"""EP.16 카드뉴스: 한국 프로볼링은 어떻게 시작됐을까 (이승훈, 2024, 중앙대 교육대학원 석사학위논문)
등장인물: 사람 4인방 중 연구원·동호인 + 핀 캐릭터(연표 해설) / 색: 딥 그린 + 살구 마킹
GPT 그림은 표지 1장만 만들어짐(2026-12-11 OpenAI 잔액 소진). 나머지 장은 코드 그림.
python scripts/cards/ep16.py posts/2026-12-14-EP16/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep16/")
T = {"main": (31, 92, 70), "mark": (255, 211, 176), "accent": (255, 196, 150), "ink": (26, 30, 28),
     "bg": (251, 251, 250), "gray": (118, 124, 120), "line": (214, 226, 220), "soft": (236, 244, 240),
     "red": (214, 64, 58), "peach": (255, 236, 222), "dim": (196, 206, 200)}
WHITE = (255, 255, 255)
MAXW = W - 120
YEARS = ["1954", "1969", "1973", "1978", "1991", "1992", "1995"]


def base():
    img = Image.new("RGB", (W, H), T["bg"]); return img, ImageDraw.Draw(img)


def footer(d):
    f = font("Medium", 22); t = "@enbowl_korea"
    d.text((W / 2 - d.textlength(t, font=f) / 2, H - 52), t, font=f, fill=(170, 176, 172))


def ctext(d, x, y, t, f, col):
    w = d.textlength(t, font=f)
    assert w <= MAXW, f"글자 넘침: {t} ({w:.0f}px)"
    d.text((x - w / 2, y), t, font=f, fill=col)


def rc(d, y, text, f, lh, col, hl=None, mark=None):
    for line in text.split("\n"):
        w = d.textlength(line.replace("*", ""), font=f)
        assert w <= MAXW, f"글자 넘침: {line} ({w:.0f}px)"
    return rich_center(d, y, text, f, lh, col, hl=hl, mark=mark)


def ltext(d, x, y, t, f, col, maxw):
    assert d.textlength(t, font=f) <= maxw, f"글자 넘침: {t}"
    d.text((x, y), t, font=f, fill=col)


def strip(d, cur):
    """맨 위 연표 띠: 지금 장의 연도만 진하게"""
    x0, x1, y = 110, W - 110, 64
    d.line((x0, y, x1, y), fill=T["line"], width=4)
    n = len(YEARS); f = font("Bold", 22)
    for i, yr in enumerate(YEARS):
        x = x0 + (x1 - x0) * i / (n - 1)
        on = yr == cur
        r = 13 if on else 8
        d.ellipse((x - r, y - r, x + r, y + r), fill=T["main"] if on else T["dim"])
        tw = d.textlength(yr, font=f)
        d.text((x - tw / 2, y + 20), yr, font=f, fill=T["main"] if on else T["dim"])


def year_head(d, yr, title, y=130):
    ctext(d, W / 2, y, yr, font("Black", 120), T["main"])
    return rc(d, y + 150, title, font("ExtraBold", 52), 74, T["ink"], mark=T["mark"])


def pin(d, cx, top, h, face=True, band=T["red"]):
    """코드로 그린 핀 캐릭터(머리 위 빨간 줄무늬 헤어밴드)"""
    s = h / 300
    ink = (42, 45, 58)
    head = (cx - 38 * s, top, cx + 38 * s, top + 84 * s)
    neck = (cx - 24 * s, top + 70 * s, cx + 24 * s, top + 130 * s)
    body = (cx - 62 * s, top + 118 * s, cx + 62 * s, top + 290 * s)
    for box in (body, neck, head):
        d.ellipse(box, fill=WHITE, outline=ink, width=max(2, int(3 * s)))
    d.rectangle((cx - 22 * s, top + 72 * s, cx + 22 * s, top + 140 * s), fill=WHITE)
    d.line((cx - 23 * s, top + 74 * s, cx - 30 * s, top + 128 * s), fill=ink, width=max(2, int(3 * s)))
    d.line((cx + 23 * s, top + 74 * s, cx + 30 * s, top + 128 * s), fill=ink, width=max(2, int(3 * s)))
    for yy in (28, 44):
        d.rounded_rectangle((cx - 36 * s, top + yy * s, cx + 36 * s, top + (yy + 8) * s), radius=3, fill=band)
    if face:
        ey = top + 180 * s
        d.ellipse((cx - 24 * s, ey, cx - 14 * s, ey + 14 * s), fill=ink)
        d.ellipse((cx + 14 * s, ey, cx + 24 * s, ey + 14 * s), fill=ink)
        d.arc((cx - 14 * s, ey + 10 * s, cx + 14 * s, ey + 32 * s), 20, 160, fill=ink, width=max(2, int(3 * s)))
        d.ellipse((cx - 44 * s, ey + 18 * s, cx - 30 * s, ey + 28 * s), fill=(250, 196, 190))
        d.ellipse((cx + 30 * s, ey + 18 * s, cx + 44 * s, ey + 28 * s), fill=(250, 196, 190))
        # 팔다리
        d.line((cx - 60 * s, top + 200 * s, cx - 92 * s, top + 168 * s), fill=ink, width=max(2, int(4 * s)))
        d.line((cx + 60 * s, top + 200 * s, cx + 92 * s, top + 230 * s), fill=ink, width=max(2, int(4 * s)))
        d.line((cx - 22 * s, top + 288 * s, cx - 24 * s, top + 312 * s), fill=ink, width=max(2, int(4 * s)))
        d.line((cx + 22 * s, top + 288 * s, cx + 24 * s, top + 312 * s), fill=ink, width=max(2, int(4 * s)))


def pin_say(d, x, y, text, h=170):
    """왼쪽에 핀 캐릭터, 오른쪽에 말풍선"""
    pin(d, x + 60, y, h)
    f = font("SemiBold", 32)
    lines = text.split("\n")
    tw = max(d.textlength(l, font=f) for l in lines)
    bx0 = x + 150; bx1 = bx0 + tw + 60
    assert bx1 <= W - 60, f"말풍선 넘침: {text}"
    by0 = y + 20; by1 = by0 + 36 + 46 * len(lines)
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=28, fill=T["peach"])
    d.polygon([(bx0 + 2, by0 + 40), (bx0 - 26, by0 + 58), (bx0 + 2, by0 + 70)], fill=T["peach"])
    for i, l in enumerate(lines):
        d.text((bx0 + 30, by0 + 16 + i * 46), l, font=f, fill=T["ink"])


def tile(d, x, y, w, h, big, small, fill=None, bigcol=None):
    d.rounded_rectangle((x, y, x + w, y + h), radius=26, fill=fill or T["soft"])
    fb = font("Black", 64)
    ctext(d, x + w / 2, y + 28, big, fb, bigcol or T["main"])
    ctext(d, x + w / 2, y + 116, small, font("SemiBold", 32), T["ink"])


def note_box(d, y, text, h, f=None, fill=None):
    d.rounded_rectangle((90, y, W - 90, y + h), radius=26, fill=fill or T["soft"])
    rc(d, y + 30, text, f or font("SemiBold", 35), 52, T["ink"], hl=T["main"])


# 1. 표지
def s_cover():
    im = Image.open(G + "01_cover.png").convert("RGBA")
    s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    top = 60; img = im.crop((0, top, W, top + H))
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.6) / (H * 0.4)) ** 0.9 * 0.96))
    shade = Image.new("RGBA", (W, H), (16, 52, 40, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, H - 312, "@enbowl_korea", font("Medium", 26), (222, 238, 230))
    f = font("ExtraBold", 72); y = H - 266
    for line in ["한국 프로볼링,", "*어떻게 시작됐을까요?*"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(12, 40, 30))
            x += d.textlength(p, font=f)
        y += 92
    ctext(d, W / 2, y + 16, "1954년 첫 볼링장부터 1995년 출범까지", font("Medium", 32), (232, 244, 238))
    return img.convert("RGB")


# 2. 1954 첫 볼링장
def s_1954():
    img, d = base(); strip(d, "1954")
    y = year_head(d, "1954", "국내 *첫 볼링장*이 생겼어요")
    ctext(d, W / 2, y + 6, "1월 14일, 6·25 직후 미8군 용산기지 안", font("SemiBold", 36), T["gray"])
    # 수동 6레인 그림
    lx0, ly0, lw, lh, gap = 150, y + 90, 110, 300, 30
    for i in range(6):
        x = lx0 + i * (lw + gap)
        d.rectangle((x, ly0, x + lw, ly0 + lh), fill=(240, 220, 182))
        for k in range(1, 4):
            d.line((x + lw * k / 4, ly0, x + lw * k / 4, ly0 + lh), fill=(226, 202, 160), width=2)
        for r, n in enumerate((4, 3, 2, 1)):
            for j in range(n):
                px = x + lw / 2 + (j - (n - 1) / 2) * 22; py = ly0 + 24 + r * 22
                d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=WHITE, outline=(150, 140, 130), width=2)
    chip_y = ly0 + lh + 24
    ctext(d, W / 2, chip_y, "수동 6레인", font("ExtraBold", 44), T["main"])
    note_box(d, chip_y + 86, "1962년 말 준공한 *워커힐 호텔* 본관 지하에도\n수동 4레인이 생겼어요. 처음엔 외국인 위주였어요.", 170, font("SemiBold", 34))
    rc(d, chip_y + 280, "1966년 기사 기준 1게임 130원, 신발 대여 30원", font("Medium", 32), 48, T["gray"])
    pin_say(d, 120, chip_y + 350, "'수동'은 사람이 핀을\n손으로 다시 세우는 레인이에요", 150)
    footer(d); return img


# 3. 1969~1972 대중화
def s_1969():
    img, d = base(); strip(d, "1969")
    y = year_head(d, "1969", "일반인을 위한 *첫 사설 볼링장*")
    ctext(d, W / 2, y + 6, "8월 15일, 서울 충무로 코리아볼링센터", font("SemiBold", 36), T["gray"])
    # 20레인 띠
    x0, yy = 120, y + 100; n = 20; lw = (W - 240 - (n - 1) * 8) / n
    for i in range(n):
        x = x0 + i * (lw + 8)
        d.rounded_rectangle((x, yy, x + lw, yy + 190), radius=6, fill=(240, 220, 182))
        d.ellipse((x + lw / 2 - 8, yy + 14, x + lw / 2 + 8, yy + 30), fill=WHITE, outline=(150, 140, 130), width=2)
    ctext(d, W / 2, yy + 214, "수동 20레인", font("ExtraBold", 44), T["main"])
    ctext(d, W / 2, yy + 320, "1972년 무렵", font("Bold", 38), T["ink"])
    bw = 400; g = 40; bx = (W - bw * 2 - g) / 2; ty = yy + 384
    tile(d, bx, ty, bw, 180, "15곳", "볼링장")
    tile(d, bx + bw + g, ty, bw, 180, "약 10만 명", "볼링 인구")
    rc(d, ty + 224, "미군 기지와 호텔 안에서 시작한 볼링이\n*일반인의 운동*으로 넓어지기 시작했어요.", font("Bold", 38), 58, T["ink"], mark=T["mark"])
    footer(d); return img


# 4. 1973 위기
def s_1973():
    img, d = base(); strip(d, "1973")
    y = year_head(d, "1973", "볼링장이 *절반 넘게* 사라졌어요")
    rows = [("유기장법", "볼링장이 '유기시설'에 들어가 12월 새 허가 중단"),
            ("오일쇼크", "영업시간 단축, 한 달에 4일 휴업")]
    yy = y + 20
    for k, v in rows:
        d.rounded_rectangle((90, yy, W - 90, yy + 92), radius=24, fill=WHITE, outline=T["line"], width=3)
        d.text((124, yy + 26), k, font=font("Bold", 34), fill=T["red"])
        ltext(d, 300, yy + 28, v, font("SemiBold", 30), T["ink"], W - 420)
        yy += 108
    # 막대
    by = yy + 40; full = 560; bx = 270
    for lab, n, ln, col in (("줄기 전", 48, "759레인", T["dim"]), ("줄어든 뒤", 21, "143레인", T["main"])):
        w = full * n / 48
        d.text((90, by + 30), lab, font=font("Bold", 34), fill=T["ink"])
        d.rounded_rectangle((bx, by, bx + w, by + 104), radius=18, fill=col)
        f = font("Black", 52); t = f"{n}곳"
        d.text((bx + 28, by + 18), t, font=f, fill=WHITE if col == T["main"] else T["ink"])
        d.text((bx + w + 24, by + 32), ln, font=font("SemiBold", 32), fill=T["gray"])
        by += 136
    rc(d, by + 10, "유기장법: 오락시설을 규제하던 법", font("Medium", 28), 42, T["gray"])
    note_box(d, by + 80, "1974년 한강볼링장이 *자동 핀세터*로 재개장하며\n다시 붐이 일었어요.", 170, font("SemiBold", 35), fill=T["peach"])
    rc(d, by + 270, "자동 핀세터: 쓰러진 핀을 기계가 다시 세우는 장치", font("Medium", 28), 42, T["gray"])
    footer(d); return img


def medal(d, cx, cy, r, col, label):
    d.polygon([(cx - r * 0.6, cy - r * 2.0), (cx - r * 0.1, cy - r * 0.8), (cx + r * 0.1, cy - r * 0.8), (cx + r * 0.6, cy - r * 2.0)], fill=T["red"])
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=(90, 80, 60), width=3)
    f = font("Black", int(r * 0.9)); tw = d.textlength(label, font=f)
    d.text((cx - tw / 2, cy - r * 0.6), label, font=f, fill=(60, 50, 30))


# 5. 1978~1988 국제 무대
def s_1978():
    img, d = base(); strip(d, "1978")
    y = year_head(d, "1978", "*아시안게임* 정식 종목이 됐어요")
    ctext(d, W / 2, y + 6, "제8회 방콕 아시안게임, 한국은 볼링 종합 3위", font("SemiBold", 34), T["gray"])
    cy = y + 200
    for cx, col, lab, n in ((W * 0.3, (246, 205, 84), "금", "1"), (W * 0.5, (210, 214, 220), "은", "1"), (W * 0.7, (214, 160, 110), "동", "2")):
        medal(d, cx, cy, 62, col, lab)
        ctext(d, cx, cy + 80, n + "개", font("ExtraBold", 40), T["ink"])
    ctext(d, W / 2, cy + 150, "안병구 선수 개인종합 금메달", font("SemiBold", 32), T["gray"])
    rows = [("1980·81", "유기장법에서 볼링장 제외(서울 1980, 전국 1981.6)"),
            ("1984", "전국체전 정식 종목"),
            ("1986", "서울 아시안게임 마스터즈 금: 이지연·변용환"),
            ("1988", "서울올림픽 전시 종목 금: 권종률(결승 254 대 223)")]
    yy = cy + 220
    for k, v in rows:
        d.rounded_rectangle((70, yy, W - 70, yy + 86), radius=22, fill=T["soft"])
        d.text((100, yy + 24), k, font=font("Black", 32), fill=T["main"])
        ltext(d, 270, yy + 26, v, font("SemiBold", 29), T["ink"], W - 360)
        yy += 100
    footer(d); return img


# 6. 1991 준비 시작
def s_1991():
    img, d = base(); strip(d, "1991")
    y = year_head(d, "1991", "*프로 출범 준비*가 시작됐어요")
    rows = [("12월 9일", "롯데월드에서 한국프로볼링협회(가칭) 발기인 대회", "창립준비위원장 김구익"),
            ("12월 21일", "SBS배 볼링대회로 세미프로 리그 시작", "총상금 9,560만 원")]
    yy = y + 20
    for k, v, sub in rows:
        d.rounded_rectangle((70, yy, W - 70, yy + 132), radius=24, fill=WHITE, outline=T["line"], width=3)
        d.text((100, yy + 24), k, font=font("Black", 34), fill=T["main"])
        ltext(d, 100, yy + 76, v, font("SemiBold", 30), T["ink"], W - 200)
        sw = d.textlength(sub, font=font("Medium", 26))
        d.text((W - 100 - sw, yy + 30), sub, font=font("Medium", 26), fill=T["gray"])
        yy += 150
    d.rounded_rectangle((70, yy + 10, W - 70, yy + 260), radius=26, fill=T["soft"])
    ctext(d, W / 2, yy + 36, "당시 계획한 선발 방식", font("Bold", 34), T["main"])
    rc(d, yy + 96, "국가대표 5년 이상 베테랑 몇 명 지명\n+ 평균 *195점 이상* 선발전\n1기 15명, 이후 매년 30명", font("SemiBold", 32), 48, T["ink"], hl=T["main"])
    ty = yy + 300; bw = 420; g = 40; bx = (W - bw * 2 - g) / 2
    tile(d, bx, ty, bw, 180, "388곳", "볼링장", fill=T["peach"])
    tile(d, bx + bw + g, ty, bw, 180, "약 400만 명", "볼링 인구", fill=T["peach"])
    ctext(d, W / 2, ty + 200, "1992년 기사 기준", font("Medium", 28), T["gray"])
    footer(d); return img


# 7. 1992 무산과 갈등
def s_1992():
    img, d = base(); strip(d, "1992")
    y = year_head(d, "1992", "첫 출범은 *무산됐어요*")
    ctext(d, W / 2, y + 6, "3월 28일 창립총회, 그러나 정부 승인 유보", font("SemiBold", 34), T["gray"])
    # 두 단체 줄다리기
    yy = y + 100
    for cx, t, col in ((W * 0.25, "프로볼링협회\n(준비)", T["red"]), (W * 0.75, "대한볼링협회\n(아마추어)", (40, 62, 120))):
        pin(d, cx, yy, 200, band=col)
        rc2 = t.split("\n")
        for i, l in enumerate(rc2):
            ctext(d, cx, yy + 230 + i * 44, l, font("Bold" if i == 0 else "Medium", 32 if i == 0 else 28), col if i == 0 else T["gray"])
    d.line((W * 0.25 + 60, yy + 120, W * 0.75 - 60, yy + 120), fill=(160, 120, 80), width=10)
    nb = yy + 340
    note_box(d, nb, "대한볼링협회는 프로 1기 선발전에 나가는 선수의\n*아마추어 자격을 박탈*하겠다는 방침을 냈어요.", 170, font("SemiBold", 33))
    rc(d, nb + 200, "1994년 히로시마 아시안게임을 앞두고\n국가대표 선수가 빠져나갈 걱정이 컸거든요.", font("SemiBold", 34), 52, T["ink"])
    d.rounded_rectangle((150, nb + 330, W - 150, nb + 440), radius=26, fill=T["peach"])
    rc(d, nb + 352, "선발전 참가 75명 중 국가대표급 *10여 명*", font("Bold", 34), 52, T["ink"], hl=T["red"])
    ctext(d, W / 2, nb + 452, "1992년 기사 기준", font("Medium", 26), T["gray"])
    footer(d); return img


# 8. 1995 협약과 출범
def s_1995():
    img, d = base(); strip(d, "1995")
    y = year_head(d, "1995", "협약을 맺고 *정식 출범*했어요", y=120)
    steps = [("5.30", "창립총회 (60명 참석, 초대 회장 최경렬)"),
             ("5.31", "두 협회 협약"),
             ("8.28", "문화체육부 법인 설립 허가, 공식 출범")]
    yy = y + 10
    for k, v in steps:
        d.ellipse((96, yy + 10, 124, yy + 38), fill=T["main"])
        d.text((146, yy), k, font=font("Black", 34), fill=T["main"])
        ltext(d, 260, yy + 2, v, font("SemiBold", 31), T["ink"], W - 330)
        yy += 60
    ctext(d, W / 2, yy + 4, "전 프로볼링협회 부회장 김희용이 대한볼링협회장이 되며 재추진", font("Medium", 26), T["gray"])
    yy += 60
    d.rounded_rectangle((70, yy, W - 70, yy + 560), radius=28, fill=T["soft"])
    ctext(d, W / 2, yy + 26, "5월 31일 협약 내용", font("ExtraBold", 38), T["main"])
    items = ["프로테스트·등록 때 대한볼링협회와 사전 협조",
             "국가대표 경력 5년 이상은 1차 실기 면제",
             "프로대회 협찬금의 5%를 아마추어 훈련비로",
             "프로·아마 합동 연수와 교류전",
             "프로아마 협력기구 설치"]
    iy = yy + 100
    for i, t in enumerate(items, 1):
        d.ellipse((104, iy + 2, 152, iy + 50), fill=WHITE)
        ctext(d, 128, iy + 6, str(i), font("Black", 30), T["main"])
        ltext(d, 176, iy + 6, t, font("SemiBold", 31), T["ink"], W - 260)
        iy += 88
    footer(d); return img


# 9. 1기 선발 깔때기
def s_funnel():
    img, d = base()
    rc(d, 80, "1기 프로는 이렇게 뽑혔어요", font("ExtraBold", 56), 78, T["main"])
    ctext(d, W / 2, 168, "1995년 11~12월", font("SemiBold", 34), T["gray"])
    rows = [(450, "1차 테스트 출전", "11.15~18 · 서울 볼링장 4곳 · 하루 15게임씩 60게임"),
            (221, "평균 190점 이상 통과", "1위 평균 217.9점, 4일째 퍼펙트도 나왔어요"),
            (46, "2차 테스트 상위", "11.22~25 · 60게임 상대평가"),
            (40, "최종 1기 프로", "12.12부터 6박 7일 합숙 교육 + 필기·면접")]
    yy = 250; full = 900
    for i, (n, lab, sub) in enumerate(rows):
        w = [920, 790, 660, 580][i]
        col = T["main"] if i == 3 else [(190, 214, 204), (150, 190, 174), (100, 156, 134)][i]
        d.polygon([(W / 2 - w / 2, yy), (W / 2 + w / 2, yy), (W / 2 + w / 2 - 30, yy + 120), (W / 2 - w / 2 + 30, yy + 120)], fill=col)
        tcol = WHITE if i >= 2 else T["ink"]
        f = font("Black", 60); t = f"{n}명"
        tw = d.textlength(t, font=f); lw_ = d.textlength(lab, font=font("Bold", 32))
        x = W / 2 - (tw + 24 + lw_) / 2
        d.text((x, yy + 22), t, font=f, fill=T["mark"] if i == 3 else tcol)
        d.text((x + tw + 24, yy + 46), lab, font=font("Bold", 32), fill=tcol)
        ctext(d, W / 2, yy + 132, sub, font("Medium", 27), T["gray"])
        yy += 200
    pin_say(d, 140, yy + 6, "60게임씩 두 번,\n핀도 정말 바빴어요", 150)
    footer(d); return img


# 10. 정리
def s_summary():
    img, d = base()
    rc(d, 60, "BOWLING SCIENCE · 정리", font("Bold", 30), 44, T["gray"])

    def sec(y, title, lines, fill):
        d.rounded_rectangle((60, y, W - 60, y + 50 + 48 * len(lines)), radius=24, fill=fill)
        d.text((92, y + 16), title, font=font("Bold", 31), fill=T["mark"] if fill == T["main"] else T["main"])
        for i, t in enumerate(lines):
            f = font("SemiBold", 30); assert d.textlength(t, font=f) < W - 120 - 270, t
            d.text((300, y + 16 + i * 48), t, font=f, fill=WHITE if fill == T["main"] else T["ink"])
        return y + 50 + 48 * len(lines) + 18
    y = 124
    y = sec(y, "의미", ["미국·일본 다음 세계 3번째 프로볼링 국가", "국내 7번째 승인 프로스포츠 단체(당시)", "2023년 동호회 가입률 볼링 4위"], T["soft"])
    y = sec(y, "연구 시사점", ["1995년 협약에 프로·아마 교류전도 있어요", "교류전·프로 레슨 소식에 참가해 보기"], T["main"])
    y = sec(y, "한계", ["협회 자료·신문·잡지 중심 문헌 연구", "초창기 프로·임원 인터뷰 없음", "석사학위논문"], T["soft"])
    # 표지 그림에서 인물 부분만 잘라 둥근 틀에
    im = Image.open(G + "01_cover.png").convert("RGB")
    crop = im.crop((90, 110, 990, 620))
    bh = 1240 - y; bw = int(crop.width * bh / crop.height)
    if bw > W - 160:
        bw = W - 160; bh = int(crop.height * bw / crop.width)
    crop = crop.resize((bw, bh), Image.LANCZOS)
    m = Image.new("L", crop.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), radius=30, fill=255)
    img.paste(crop, (int((W - bw) / 2), y + 4), m)
    f = font("Regular", 22)
    ctext(d, W / 2, H - 86, "출처: 이승훈 (2024). 한국프로볼링의 출범과정에 관한 연구.", f, T["gray"])
    ctext(d, W / 2, H - 56, "중앙대학교 교육대학원 석사학위논문.  @enbowl_korea", f, T["gray"])
    return img


SLIDES = [s_cover, s_1954, s_1969, s_1973, s_1978, s_1991, s_1992, s_1995, s_funnel, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep16"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep16_sheet.jpg"), quality=90)
