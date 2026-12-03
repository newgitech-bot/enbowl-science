"""나레이션 자막 만들기: narration.json + audio.json(voice 시작 시각) + durations.json → 자막 구간 목록.
강조할 숫자·핵심어는 sub 에서 *100위* 처럼 별표로 감싼다(노란색).
문장마다 "sub" 가 있으면 그걸 쓰고(숫자는 아라비아 숫자로 적은 자막용 문장), 없으면 "text" 를 쓴다.
한 덩어리는 한 줄 18자 안팎으로 자르고, 목소리 길이를 글자 수 비율로 나눠 시간을 정한다.
사용: python subtitles.py POST_DIR SPEC_JSON   (SPEC_JSON 의 "subtitles" 를 채워 다시 저장)
"""
import json
import re
import sys
from pathlib import Path

MAXC = 15


def chunks(text):
    """문장(.?!) 단위로 먼저 나누고, 긴 문장은 어절 기준으로 고르게 나눠 한 덩어리 MAXC자 안팎으로."""
    out = []
    for sent in re.split(r"(?<=[.?!])\s+", text.strip()):
        words = sent.split()
        if not words:
            continue
        L = len(sent)
        k = max(1, -(-L // MAXC))  # 올림
        target = L / k
        cur = ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > target + 3 and len(out) < 999:
                out.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
                if cur.endswith(",") and len(cur) >= target * 0.5:
                    out.append(cur); cur = ""
        if cur:
            if out and len(cur) <= 4 and len(out[-1]) + 1 + len(cur) <= MAXC + 4:
                out[-1] += " " + cur
            else:
                out.append(cur)
    out = [c.rstrip(",.") for c in out]
    # *강조* 가 덩어리 경계에서 잘리면 양쪽을 닫고 다시 연다
    fixed, open_ = [], False
    for c in out:
        if open_: c = "*" + c
        if c.count("*") % 2: c += "*"; open_ = True
        else: open_ = False
        fixed.append(c.replace("**", ""))
    return fixed


def build(post):
    post = Path(post)
    nar = json.loads((post / "narration.json").read_text(encoding="utf-8"))
    audio = json.loads((post / "audio.json").read_text(encoding="utf-8"))
    voices = [e for e in audio["events"] if e[0] == "voice"]
    dur = {}
    for d in post.glob("narration*/durations.json"):
        for x in json.loads(d.read_text(encoding="utf-8")):
            dur[str(d.parent.name) + "/" + x["file"]] = x["duration"]
    subs = []
    for i, line in enumerate(nar["lines"]):
        if i >= len(voices):
            break
        start, path = voices[i][1], voices[i][2]
        key = "/".join(Path(path).parts[-2:])
        total = dur.get(key) or 3.0
        cs = chunks(line.get("sub") or line["text"])
        n = sum(len(c.replace("*", "")) for c in cs) or 1
        t = start
        for c in cs:
            d = total * len(c.replace("*", "")) / n
            subs.append({"start": round(t, 2), "end": round(t + d, 2), "text": c})
            t += d
    return subs


if __name__ == "__main__":
    post, spec_path = sys.argv[1], sys.argv[2]
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    if spec.get("subtitles", "auto") == "auto":
        if not (Path(post) / "narration.json").exists():
            print("narration.json 없음, 자막 생략"); sys.exit(0)
        spec["subtitles"] = build(post)
        Path(spec_path).write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
        print("자막", len(spec["subtitles"]), "개")
