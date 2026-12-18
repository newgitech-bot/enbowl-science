"""EP.20 비트 목록: (장면, 장면 안 시작 비율, 짚을 칸(None = 정비표 전체), 카메라 최소 높이 m).
anim_ep20.py(앤볼·카메라)와 build_ep20.py(효과음)가 같이 쓴다."""
BEATS = [
    ("hook", 0.0, None, 1.0),
    ("info", 0.0, "ptype", 2.4), ("info", 0.33, "pdiff", 2.4), ("info", 0.62, "pvol", 2.4),
    ("volume", 0.0, "pvol", 1.7),
    ("zones", 0.0, "zend", 2.0), ("zones", 0.55, "z43", 2.4),
    ("length", 0.0, "m43", 2.4), ("length", 0.48, "dry", 2.4),
    ("rule31", 0.0, "z43", 2.0),
    ("table", 0.0, "btab", 2.0),
    ("units", 0.0, "r1c", 2.0), ("units", 0.55, "r1l", 2.0),
    ("stack", 0.0, "graph", 2.0),
    ("ratio", 0.0, "zratio", 2.0),
    ("calc", 0.0, "rl1", 1.9), ("calc", 0.5, "rr1", 1.9),
    ("lr", 0.0, "l4", 2.2), ("lr", 0.27, "r4", 2.2), ("lr", 0.55, "usbc", 2.4),
    ("zvol", 0.0, "zvolrow", 2.0), ("zvol", 0.55, "zv7", 2.2),
    ("summary", 0.0, None, 1.0),
]
