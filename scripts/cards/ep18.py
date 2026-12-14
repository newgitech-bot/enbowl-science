"""EP.18 카드뉴스: 던지기 전 루틴 vs 던진 뒤 루틴 (Mesagno, Hill & Larkin, 2015)
등장인물: 사람 4인방 중 동호인(질문·실험 참가자)·코치(설명)·프로(시범) / 색: 브릭 + 라일락 마킹
그림: GPT 그림 요청이 OpenAI 크레딧 소진(429)으로 실패해, 설정 시트(assets/characters/)의 포즈를 잘라 쓰고
      레인·차트·순서도는 코드로 그림.
python scripts/cards/ep18.py posts/2026-12-17-EP18/cards
"""
import os
import sys

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from ep12 import key_white
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
CH = os.path.join(ROOT, "assets/characters/")
T = {"main": (168, 67, 42), "mark": (227, 215, 255), "accent": (227, 215, 255), "ink": (34, 26, 24),
     "bg": (252, 251, 250), "gray": (124, 116, 112), "line": (236, 222, 216), "soft": (250, 237, 232),
     "lilac": (120, 96, 190), "lilacsoft": (240, 235, 255), "ctrl": (178, 172, 168)}
WHITE = (255, 255, 255)
MAXW = W - 120
GROUPS = [("던지기 전 루틴", T["main"]), ("둘 다", (214, 120, 84)), ("던진 뒤 루틴", T["lilac"]), ("대조 그룹", T["ctrl"])]


def base():
    img = Image.new("RGB", (W, H), T["bg"]); return img, ImageDraw.Draw(img)


def footer(d):
    f = font("Medium", 22); t = "@enbowl_korea"
    d.text((W / 2 - d.textlength(t, font=f) / 2, H - 52), t, font=f, fill=(176, 168, 164))


def ctext(d, x, y, t, f, col):
    w = d.textlength(t, font=f)
    assert w <= MAXW, f"글자 넘침: {t} ({w:.0f}px)"
    d.text((x - w / 2, y), t, font=f, fill=col)


def rc(d, y, text, f, lh, col, hl=None, mark=None):
    for line in text.split("\n"):
        w = d.textlength(line.replace("*", ""), font=f)
        assert w <= MAXW, f"글자 넘침: {line} ({w:.0f}px)"
    return rich_center(d, y, text, f, lh, col, hl=hl, mark=mark)


_poses = {}


def pose(who, idx, h):
    """설정 시트(가로 세 포즈)에서 idx 번째 포즈를 잘라 흰 배경을 지운다."""
    key = (who, idx)
    if key not in _poses:
        im = Image.open(CH + who + ".png").convert("RGB")
        a = np.asarray(im)
        ink = (a.min(axis=2) < 225).sum(axis=0)
        cuts = [0]
        for c in (512, 1024):
            lo = c - 140
            cuts.append(lo + int(np.argmin(ink[lo:c + 140])))
        cuts.append(im.width)
        x0, x1 = cuts[idx], cuts[idx + 1]
        _poses[key] = key_white(im.crop((x0, 0, x1, im.height)))
    p = _poses[key]
    return p.resize((int(p.width * h / p.height), h), Image.LANCZOS)


def paste_c(img, im, cx, y):
    img.paste(im, (int(cx - im.width / 2), int(y)), im)


def chip(d, cx, y, t, f, fill, col, pad=24, h=60):
    tw = d.textlength(t, font=f)
    d.rounded_rectangle((cx - tw / 2 - pad, y, cx + tw / 2 + pad, y + h), radius=h // 2, fill=fill)
    d.text((cx - tw / 2, y + (h - f.size) / 2 - 4), t, font=f, fill=col)


def head(d, small, big):
    rc(d, 100, small, font("Medium", 44), 62, T["ink"])
    rc(d, 166, big, font("ExtraBold", 60), 84, T["main"], mark=T["mark"])


def note_box(d, y, text, h, f=None, fill=None):
    d.rounded_rectangle((90, y, W - 90, y + h), radius=26, fill=fill or T["soft"])
    rc(d, y + 28, text, f or font("SemiBold", 36), 54, T["ink"], hl=T["main"])


# 1. 표지
def s_cover():
    img = Image.new("RGBA", (W, H), (250, 246, 242, 255)); d = ImageDraw.Draw(img)
    # 손그림 느낌의 단순한 레인 배경
    hz = 470
    d.rectangle((0, 0, W, hz), fill=(247, 240, 236))
    d.polygon([(W / 2 - 70, hz), (W / 2 + 70, hz), (W / 2 + 420, H), (W / 2 - 420, H)], fill=(240, 222, 196))
    for i in range(-6, 7):
        d.line((W / 2 + i * 11, hz, W / 2 + i * 70, H), fill=(226, 204, 176), width=2)
    for k, (dx, dy) in enumerate([(0, 0), (-14, -10), (14, -10), (-28, -20), (0, -20), (28, -20)]):
        x, y = W / 2 + dx, hz - 8 + dy
        d.ellipse((x - 5, y - 26, x + 5, y - 14), fill=WHITE, outline=(60, 50, 50))
        d.rounded_rectangle((x - 6, y - 16, x + 6, y + 6), radius=5, fill=WHITE, outline=(60, 50, 50))
    d.line((0, hz, W, hz), fill=(214, 200, 190), width=3)
    pro = pose("pro", 0, 560); coach = pose("coach", 0, 600); am = pose("amateur", 0, 700)
    paste_c(img, pro, W * 0.2, 300); paste_c(img, coach, W * 0.8, 270); paste_c(img, am, W / 2, 230)
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.6) / (H * 0.4)) ** 0.9 * 0.96))
    shade = Image.new("RGBA", (W, H), (70, 26, 16, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, 70, "BOWLING SCIENCE  EP.18", font("Bold", 30), T["main"])
    ctext(d, W / 2, H - 352, "@enbowl_korea", font("Medium", 26), (246, 232, 228))
    f = font("ExtraBold", 66); y = H - 300
    for line in ["투구 루틴은 *던지기 전*일까요,", "*던진 뒤*일까요?"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(60, 20, 12))
            x += d.textlength(p, font=f)
        y += 88
    ctext(d, W / 2, y + 22, "호주 리그 볼러 33명, 4주 실험 (2015)", font("Medium", 32), (248, 236, 232))
    return img.convert("RGB")


# 2. 질문
def s_question():
    img, d = base()
    rc(d, 100, "한 프레임 실수하고 나면\n다음 투구까지 흔들리는 경우가 있어요", font("SemiBold", 46), 66, T["ink"])
    paste_c(img, pose("amateur", 2, 520), W / 2, 290)
    f = font("Bold", 36)
    for cx, t, sub, col, fill in ((W * 0.25, "던지기 전 루틴", "숨 고르기 · 볼 닦기", T["main"], T["soft"]),
                                  (W * 0.75, "던진 뒤 루틴", "결과 돌아보기", T["lilac"], T["lilacsoft"])):
        bw = 400
        d.rounded_rectangle((cx - bw / 2, 840, cx + bw / 2, 990), radius=30, fill=fill, outline=col, width=3)
        ctext(d, cx, 866, t, f, col)
        ctext(d, cx, 926, sub, font("Medium", 30), T["ink"])
    d.ellipse((W / 2 - 46, 869, W / 2 + 46, 961), fill=T["ink"])
    ctext(d, W / 2, 890, "VS", font("Black", 40), WHITE)
    rc(d, 1060, "어떤 루틴이 점수에 도움이 되는지\n*리그 볼러들*이 4주 동안 직접 해 봤어요.", font("Bold", 40), 62, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 연구 방법
def s_method():
    img, d = base()
    head(d, "호주 리그 볼러 36명을", "*네 그룹*으로 무작위로 나눴어요")
    stats = [("142~207", "에버리지"), ("40.5세", "평균 나이"), ("33명", "끝까지 분석")]
    bw = 290; g = 20; x0 = (W - (bw * 3 + g * 2)) / 2
    for i, (a, b) in enumerate(stats):
        x = x0 + i * (bw + g)
        d.rounded_rectangle((x, 300, x + bw, 440), radius=24, fill=T["soft"])
        ctext(d, x + bw / 2, 320, a, font("Black", 46), T["main"])
        ctext(d, x + bw / 2, 384, b, font("SemiBold", 30), T["ink"])
    gw = 440; gh = 120; gx = (W - gw * 2 - 30) / 2
    for i, (t, col) in enumerate(GROUPS):
        x = gx + (i % 2) * (gw + 30); y = 490 + (i // 2) * (gh + 22)
        d.rounded_rectangle((x, y, x + gw, y + gh), radius=26, fill=WHITE, outline=col, width=4)
        d.ellipse((x + 28, y + gh / 2 - 16, x + 60, y + gh / 2 + 16), fill=col)
        d.text((x + 82, y + gh / 2 - 24), t, font=font("Bold", 40), fill=T["ink"])
    ctext(d, W / 2, 780, "대조 그룹은 루틴 교육 없이 같은 기간 연습했어요", font("Medium", 30), T["gray"])
    note_box(d, 850, "루틴을 녹음한 *아이팟*을 들으며\n일주일에 3게임씩 4주, 모두 *12게임* 연습", 170, font("SemiBold", 38))
    rc(d, 1060, "연습 전후로 약 4.5m 앞 목표를 노려 30구를 던지고,\n리그 점수도 12게임씩 비교했어요.", font("Medium", 32), 50, T["gray"])
    rc(d, 1170, "부상으로 3명이 빠져 33명을 분석했어요.", font("Medium", 30), 46, T["gray"])
    footer(d); return img


# 4. 던지기 전 루틴
def s_pre():
    img, d = base()
    head(d, "던지기 전 루틴은", "*사람마다 따로* 만들었어요")
    paste_c(img, pose("pro", 0, 520), W * 0.27, 300)
    steps = [("깊게 숨 쉬기", "긴장 풀기"), ("수건으로 볼 닦기", "정해 둔 동작"), ("목표 바라보기", "집중"), ("짧은 혼잣말", "필요할 때만")]
    y = 310
    for i, (a, b) in enumerate(steps, 1):
        x = 470
        d.rounded_rectangle((x, y, W - 80, y + 108), radius=26, fill=T["soft"] if i % 2 else WHITE, outline=T["line"], width=3)
        d.ellipse((x + 20, y + 30, x + 68, y + 78), fill=T["main"])
        ctext(d, x + 44, y + 34, str(i), font("Black", 32), WHITE)
        d.text((x + 90, y + 18), a, font=font("Bold", 36), fill=T["ink"])
        d.text((x + 90, y + 64), b, font=font("Medium", 26), fill=T["gray"])
        y += 124
    note_box(d, 880, "이 가운데 맞는 것을 골라 순서를 정하고,\n루틴을 넣은 *연습 동작(섀도 샷) 5번*을\n같은 순서로 해내면 익힌 것으로 봤어요.", 220, font("SemiBold", 36))
    rc(d, 1140, "혼잣말은 예를 들어 '천천히' 같은 짧은 단서 단어예요.", font("Medium", 30), 46, T["gray"])
    footer(d); return img


# 5. 던진 뒤 루틴
def s_post():
    img, d = base()
    head(d, "던진 뒤 루틴은", "*질문 세 개*를 순서대로 물어요")
    paste_c(img, pose("coach", 1, 480), W * 0.8, 330)
    qs = ["잘 던졌나?", "노린 목표를 지나갔나?", "포켓에 들어갔나?"]
    y = 320; x0 = 90; bw = 560
    for i, q in enumerate(qs, 1):
        d.rounded_rectangle((x0, y, x0 + bw, y + 100), radius=26, fill=T["lilacsoft"], outline=T["lilac"], width=3)
        d.text((x0 + 30, y + 26), f"{i}", font=font("Black", 40), fill=T["lilac"])
        d.text((x0 + 84, y + 28), q, font=font("Bold", 38), fill=T["ink"])
        if i < 3:
            d.polygon([(x0 + bw / 2 - 16, y + 108), (x0 + bw / 2 + 16, y + 108), (x0 + bw / 2, y + 128)], fill=T["lilac"])
        y += 136
    bw2 = 430; gap = 40; xs = (W - bw2 * 2 - gap) / 2; y = 760
    for i, (h, t, col) in enumerate((("하나라도 '아니요'", "서는 자리·목표\n그대로 두기", T["gray"]),
                                      ("셋 다 '예'", "핀 맞은 자리를 보고\n자리·목표 조정", T["lilac"]))):
        x = xs + i * (bw2 + gap)
        d.rounded_rectangle((x, y, x + bw2, y + 240), radius=26, fill=WHITE, outline=col, width=3)
        ctext(d, x + bw2 / 2, y + 30, h, font("Bold", 36), col)
        yy = y + 106
        for ln in t.split("\n"):
            ctext(d, x + bw2 / 2, yy, ln, font("SemiBold", 34), T["ink"]); yy += 50
    rc(d, 1050, "실수가 내 투구 탓인지 확인하기 전에는\n*레인 탓으로 자리를 옮기지 않는* 방식이에요.", font("Bold", 38), 60, T["ink"], mark=T["mark"])
    rc(d, 1190, "코치 두 명과 연구자가 만든 질문으로, 이 연구에서 처음 시험했어요.", font("Medium", 28), 42, T["gray"])
    footer(d); return img


def bars(d, y0, title, rows, vmax, fmt, unit_note):
    ctext(d, W / 2, y0, title, font("Bold", 38), T["ink"])
    lx = 330; rx = W - 110; y = y0 + 90
    for name, col, a, b in rows:
        d.text((90, y + 14), name, font=font("Bold", 32), fill=col if col != T["ctrl"] else T["gray"])
        for k, (v, c) in enumerate(((a, (226, 220, 216)), (b, col))):
            yy = y + k * 46
            w = (rx - lx) * v / vmax
            d.rounded_rectangle((lx, yy, lx + w, yy + 36), radius=10, fill=c)
            d.text((lx + w + 12, yy + 2), fmt(v), font=font("Bold", 28), fill=T["ink"] if k else T["gray"])
        y += 120
    ctext(d, W / 2, y + 4, unit_note, font("Medium", 26), T["gray"])
    return y + 50


# 6. 결과 1 정확도
def s_accuracy():
    img, d = base()
    head(d, "목표를 노리는 정확도는", "*뚜렷한 차이가 없었어요*")
    rows = [("던지기 전", GROUPS[0][1], 3.40, 2.69), ("둘 다", GROUPS[1][1], 4.01, 3.47),
            ("던진 뒤", GROUPS[2][1], 2.97, 3.24), ("대조", GROUPS[3][1], 3.54, 3.30)]
    d.rounded_rectangle((330, 330, 380, 352), radius=6, fill=(226, 220, 216)); d.text((392, 324), "연습 전", font=font("Medium", 26), fill=T["gray"])
    d.rounded_rectangle((560, 330, 610, 352), radius=6, fill=T["main"]); d.text((622, 324), "연습 후", font=font("Medium", 26), fill=T["gray"])
    bars(d, 375, "목표에서 볼 길까지 평균 오차 (cm, 짧을수록 정확)", rows, 4.6, lambda v: f"{v:.2f}", "30구 평균, 그룹별 평균값")
    note_box(d, 1040, "던지기 전 루틴 그룹이 *3.40 → 2.69cm*로 가장 많이 줄었지만\n그룹 사이 차이는 통계적으로 의미가 없었어요.", 170, font("SemiBold", 33))
    footer(d); return img


# 7. 결과 2 리그 점수
def s_score():
    img, d = base()
    head(d, "리그 점수는 33명 전체 평균이", "*179.50 → 184.76*으로 올랐어요")
    rows = [("던지기 전", GROUPS[0][1], [180.10, 190.29, 191.24]), ("둘 다", GROUPS[1][1], [177.39, 187.36, 183.81]),
            ("던진 뒤", GROUPS[2][1], [179.38, 181.39, 185.06]), ("대조", GROUPS[3][1], [181.26, 180.95, 179.56])]
    # 꺾은선
    lx, rx, ty, by = 200, W - 260, 340, 780
    lo, hi = 175, 195
    def py(v): return by - (by - ty) * (v - lo) / (hi - lo)
    for v in (175, 180, 185, 190, 195):
        d.line((lx, py(v), rx, py(v)), fill=T["line"], width=2)
        d.text((lx - 80, py(v) - 16), str(v), font=font("Medium", 26), fill=T["gray"])
    xs = [lx + 40, (lx + rx) / 2, rx - 40]
    for x, t in zip(xs, ("연습 전", "연습 직후", "그다음 12게임")):
        ctext(d, x, by + 18, t, font("SemiBold", 28), T["ink"])
    laby = {}
    for name, col, vals in sorted(rows, key=lambda r: -r[2][-1]):
        yy = py(vals[-1]) - 17
        if laby: yy = max(yy, max(laby.values()) + 38)
        laby[name] = yy
    for name, col, vals in rows:
        pts = [(x, py(v)) for x, v in zip(xs, vals)]
        d.line(pts, fill=col, width=7, joint="curve")
        for x, y in pts: d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=col)
        lab = f"{name} {vals[-1]:.0f}"
        d.text((rx + 4, laby[name]), lab, font=font("Bold", 28), fill=col if col != T["ctrl"] else T["gray"])
    ctext(d, W / 2, by + 66, "그룹별 12게임 평균 점수", font("Medium", 26), T["gray"])
    note_box(d, 900, "전체로는 오른 뒤 그다음 12게임에서도 *184.53*을 지켰어요.\n(연습 전과 비교한 차이 p = .03)", 170, font("SemiBold", 33))
    rc(d, 1100, "그룹마다 오른 폭은 달라 보이지만,\n*그룹 사이 차이*는 통계로 확인되지 않았어요.", font("Bold", 36), 56, T["ink"], mark=T["mark"])
    footer(d); return img


# 8. 인터뷰
def s_interview():
    img, d = base()
    head(d, "루틴을 배운 볼러 24명 중", "*23명*이 나아졌다고 느꼈어요")
    paste_c(img, pose("amateur", 1, 440), W * 0.24, 320)
    items = ["집중과 감정 조절", "내 플레이 돌아보기", "자신감", "동기"]
    y = 340
    for t in items:
        d.rounded_rectangle((440, y, W - 90, y + 86), radius=43, fill=T["soft"])
        d.ellipse((466, y + 31, 490, y + 55), fill=T["main"])
        d.text((512, y + 20), t, font=font("Bold", 38), fill=T["ink"])
        y += 104
    ctext(d, W / 2 + 175, y + 6, "인터뷰에서 나온 공통 주제", font("Medium", 26), T["gray"])
    note_box(d, 840, "던지기 전 루틴을 배운 볼러는\n*'준비된 느낌'*과 *'내가 조절한다는 느낌'*도 말했어요.", 170, font("SemiBold", 35))
    note_box(d, 1040, "처음 *2주쯤*은 루틴이 오히려\n신경 쓰였다는 볼러도 여럿 있었어요.", 170, font("SemiBold", 36), fill=T["lilacsoft"])
    footer(d); return img


# 9. 해석과 할 일
def s_todo():
    img, d = base()
    rc(d, 90, "연구진의 해석", font("ExtraBold", 52), 74, T["main"])
    d.rounded_rectangle((90, 180, W - 90, 360), radius=28, fill=T["soft"])
    rc(d, 210, "점수 향상의 중심은 *던지기 전 루틴*,\n던진 뒤 루틴은 실수 뒤 감정을 추스르는\n보조 역할로 봤어요.", font("SemiBold", 35), 52, T["ink"], hl=T["main"])
    paste_c(img, pose("coach", 2, 400), W / 2, 390)
    bw = 430; gap = 40; xs = (W - bw * 2 - gap) / 2
    for i, (h, t, col) in enumerate((("던지기 전", "숨 한 번 · 볼 닦기 · 목표 보기\n순서 정해 매 투구 반복", T["main"]),
                                     ("실수한 뒤", "자리 옮기기 전에\n질문 세 개부터 확인", T["lilac"]))):
        x = xs + i * (bw + gap); y = 830
        d.rounded_rectangle((x, y, x + bw, y + 250), radius=26, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, y, x + bw, y + 16), radius=8, fill=col)
        ctext(d, x + bw / 2, y + 44, h, font("Bold", 38), col)
        yy = y + 120
        for ln in t.split("\n"):
            f = font("SemiBold", 31); assert d.textlength(ln, font=f) < bw - 30, ln
            ctext(d, x + bw / 2, yy, ln, f, T["ink"]); yy += 48
    rc(d, 1120, "처음엔 어색할 수 있으니 *연습 게임*에서 먼저 익히고\n대회에서는 몸에 밴 다음 써 보세요.", font("SemiBold", 34), 52, T["ink"], mark=T["mark"])
    footer(d); return img


# 10. 정리
def s_summary():
    img, d = base()
    rc(d, 70, "BOWLING SCIENCE · 정리", font("Bold", 30), 44, T["gray"])

    def sec(y, title, lines, fill):
        d.rounded_rectangle((70, y, W - 70, y + 58 + 50 * len(lines)), radius=24, fill=fill)
        d.text((104, y + 18), title, font=font("Bold", 32), fill=T["main"] if fill != T["main"] else T["mark"])
        for i, t in enumerate(lines):
            f = font("SemiBold", 31); assert d.textlength(t, font=f) < W - 140 - 260, t
            d.text((300, y + 18 + i * 50), t, font=f, fill=WHITE if fill == T["main"] else T["ink"])
        return y + 58 + 50 * len(lines) + 22
    y = 140
    y = sec(y, "결과", ["정확도는 그룹 차이 없음", "리그 점수 전체 179.50 → 184.76", "24명 중 23명 '나아졌다'"], T["soft"])
    y = sec(y, "연구 시사점", ["던지기 전 순서를 정해 반복", "실수 뒤엔 질문 세 개부터"], T["main"])
    y = sec(y, "한계", ["호주 리그 볼러 33명", "그룹 사이 차이는 확인 안 됨", "점수는 12게임 평균", "대조 그룹도 루틴 썼을 수 있음"], T["soft"])
    hh = 1290 - y - 10
    ims = [pose("pro", 1, hh), pose("amateur", 0, hh), pose("coach", 0, hh)]
    tw = sum(i.width for i in ims) + 40 * 2; x = (W - tw) / 2
    for im in ims:
        img.paste(im, (int(x), int(y)), im); x += im.width + 40
    f = font("Regular", 22)
    ctext(d, W / 2, H - 52, "출처: Mesagno, Hill & Larkin (2015), Psychology of Sport and Exercise, 19, 85-94", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_method, s_pre, s_post, s_accuracy, s_score, s_interview, s_todo, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep18"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep18_sheet.jpg"), quality=90)
