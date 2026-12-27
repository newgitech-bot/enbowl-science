"""EP.27 새해 인사: timeline.json · content.json · audio.json 만들기 (나레이션 없음).
72 BPM 한 마디 3.333초. 능선 꼭대기 10.0, 구멍이 드러나는 순간 13.333, 큰 인사 문구 20.0 이 음악의 첫 박이다."""
import json
import sys
from pathlib import Path

P = Path(sys.argv[1] if len(sys.argv) > 1 else "posts/2026-12-30-EP27")
TOTAL, CREST, HIT = 27.3, 10.0, 13.333
shots = [("fly", 0.0, 6.667), ("climb", 6.667, 11.0), ("rise", 11.0, 16.667), ("summary", 16.667, TOTAL)]


def dump(name, x):
    (P / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


dump("timeline.json", {"shots": [dict(name=n, start=a, end=b) for n, a, b in shots], "total": TOTAL, "crest": CREST, "hit": HIT})
dump("audio.json", {"track": "epic", "duration": TOTAL, "crest": CREST, "hit": HIT, "events": []})
dump("content.json", {
    "format": "reel", "style": "sunrise-ball", "ep": 27, "publish_date": "2026-12-30", "kind": "새해 인사", "thumb_offset_ms": 15800,
    "overlay": {"frames": round(TOTAL * 24), "caption_style": "stroke", "captions": [], "subtitles": [], "cover_t": 15.8,
                "greet": [{"start": 18.33, "text": "2026년도 수고 많으셨어요", "size": 58, "y": 215},
                          {"start": HIT + 6.667, "text": "*2027*년 새해 복 많이 받으세요", "size": 80, "y": 312}]}})
