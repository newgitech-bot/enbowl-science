#!/usr/bin/env python3
"""CosyVoice 2 로 준서님 목소리를 복제해 narration.json 을 읽는다.
참고 음성은 voice/ref.flac.gpg 를 Secrets 의 VOICE_KEY 로 복호화해서 쓴다 (원본은 저장소에 없음).
사용법 (CosyVoice 폴더 안에서): python ../scripts/tts_clone.py ../posts/<폴더> <출력폴더이름>
"""
import base64, json, os, subprocess, sys, wave
from pathlib import Path
sys.path.insert(0, os.getcwd()); sys.path.append(os.path.join(os.getcwd(), "third_party/Matcha-TTS"))
import soundfile as sf
from cosyvoice.cli.cosyvoice import CosyVoice2

REF_TEXT = ("안녕하세요, 앤볼이에요. 볼링을 치다 보면 연습 때는 잘 들어가던 공이, 중요한 프레임에서만 빠지는 경우가 있죠? "
            "저도 선수 생활을 하면서 이런 순간을 정말 많이 겪었어요. 그래서 오늘은 그 이유를 실제 연구로 확인해 봤어요. "
            "세계 랭커 열한 명이 참여했고, 스트라이크 비율은 사십육 퍼센트에서 삼십일 퍼센트로 줄었어요. "
            "결과가 꽤 흥미로워요. 포스텝부터 릴리스까지, 평소 리듬이 왜 중요한지 같이 알아볼까요?")
post = Path(sys.argv[1]); outname = sys.argv[2] if len(sys.argv) > 2 else "narration_clone"
# 참고 음성: 저장소의 voice/ref.flac.gpg 를 Secrets 의 VOICE_KEY 로 복호화
enc = Path(__file__).resolve().parent.parent / "voice" / "ref.flac.gpg"
G = ["gpg", "--batch", "--yes", "--pinentry-mode", "loopback", "--passphrase", os.environ["VOICE_KEY"]]
key = enc.parent / "key.asc.gpg"  # 공개키로 암호화된 참고 음성이면, 비밀키를 VOICE_KEY 로 풀어 가져온다
if key.exists():
    subprocess.run(G + ["-o", "/tmp/voice_key.asc", "-d", str(key)], check=True)
    subprocess.run(["gpg", "--batch", "--import", "/tmp/voice_key.asc"], check=True)
    os.remove("/tmp/voice_key.asc")
subprocess.run(G + ["-o", "/tmp/ref.flac", "-d", str(enc)], check=True)
src = "/tmp/ref.flac"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", "24000", "/tmp/ref.wav"], check=True)

prompt_text = os.environ.get("VOICE_REF_TEXT", "").strip() or REF_TEXT
if not prompt_text:
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe("/tmp/ref.wav", language="ko")
    prompt_text = " ".join(s.text.strip() for s in segs)
print("참고 음성 문장:", prompt_text)
# 참고 음성은 '알아볼까요?'(올라가는 끝)로 끝나서, 복제한 목소리도 평서문 끝이 질문처럼 올라가곤 했다.
# 내려가는 평서문(기본 '줄었어요.')에서 잘라 그 앞까지만 참고로 쓴다. VOICE_REF_END="" 로 끄기.
REF_END = os.environ.get("VOICE_REF_END", "줄었어요.")
try:
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe("/tmp/ref.wav", language="ko", word_timestamps=True)
    segs = list(segs)
    print("받아쓰기:", " ".join(x.text.strip() for x in segs))
    ws = [w for s_ in segs for w in (s_.words or [])]
    key_ = REF_END.rstrip(".?! ")[:2]
    hit = [k for k, w in enumerate(ws) if key_ and key_ in w.word]
    if REF_END and REF_END in prompt_text and hit:
        k = hit[-1]
        end = ws[k].end + 0.3
        if k + 1 < len(ws):
            end = min(end, (ws[k].end + ws[k + 1].start) / 2)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/ref.wav", "-t", f"{end:.3f}", "/tmp/ref_cut.wav"], check=True)
        os.replace("/tmp/ref_cut.wav", "/tmp/ref.wav")
        prompt_text = prompt_text[:prompt_text.index(REF_END) + len(REF_END)]
        print(f"참고 음성을 {end:.2f}초 '{REF_END}' 에서 자름 → {prompt_text}")
except Exception as e:
    print("받아쓰기·자르기 건너뜀:", e)

cv = CosyVoice2("pretrained_models/CosyVoice2-0.5B", load_jit=False, load_trt=False, fp16=False)
prompt = "/tmp/ref.wav"  # 최신 CosyVoice 는 파일 경로를 받음
spec = json.loads((post / "narration.json").read_text(encoding="utf-8"))
out = post / outname; out.mkdir(exist_ok=True)
info = []
import torch, re
import numpy as np


# 말 속도: 기준 녹음을 '줄었어요.'에서 자른 뒤 조금 느려져서 1.12 배로 읽는다 (2026-12-05 준서님 요청).
# narration.json 의 "speed" 는 구글 음성용이라 여기선 "clone_speed" 만 본다.
SPEED = float(spec.get("clone_speed", 1.12))


def synth(text, whole=False):
    """whole=True 면 CosyVoice 가 문장마다 쪼개지 않고 한 번에 읽는다(문단 흐름 유지)."""
    kw = {"speed": SPEED}
    if whole:
        kw["text_frontend"] = False
    try:
        gen = cv.inference_zero_shot(text, prompt_text, prompt, stream=False, **kw)
    except TypeError:  # 옛 버전 호환
        gen = cv.inference_zero_shot(text, prompt_text, prompt, stream=False)
    chunks = [r["tts_speech"] for r in gen]
    return torch.cat(chunks, dim=1).squeeze(0).cpu().numpy()


def trim(x, sr, keep=0.06):
    """앞뒤 무음을 잘라 내고 끝을 짧게 페이드"""
    e = np.convolve(np.abs(x), np.ones(int(sr * 0.02)) / int(sr * 0.02), mode="same")
    th = max(e.max() * 0.04, 1e-4)
    idx = np.where(e > th)[0]
    if len(idx) == 0:
        return x
    a_, b_ = max(0, idx[0] - int(sr * keep)), min(len(x), idx[-1] + int(sr * keep))
    y = x[a_:b_].copy()
    n = int(sr * 0.04); y[-n:] *= np.linspace(1, 0, n)
    return y


def tail_len(x, sr):
    """마지막 음절이 늘어진 정도: 끝에서 거꾸로 본 '연속 유성음' 길이(초)"""
    e = np.convolve(np.abs(x), np.ones(int(sr * 0.02)) / int(sr * 0.02), mode="same")
    th = e.max() * 0.12
    i = len(e) - 1
    while i > 0 and e[i] < th:
        i -= 1
    j = i
    while j > 0 and e[j] >= th:
        j -= int(sr * 0.005)
    return (i - j) / sr


DIG = "영일이삼사오육칠팔구"


def num_ko(m):
    """받아쓰기의 아라비아 숫자를 한글 읽기로 (대본은 '십오 퍼센트'처럼 한글로 씀)"""
    t = m.group(0).replace(",", "")
    ip, _, fp = t.partition(".")
    n = int(ip) if ip else 0
    out = ""
    for v, u in ((1000, "천"), (100, "백"), (10, "십")):
        q, n = divmod(n, v)
        if q:
            out += ("" if q == 1 else DIG[q]) + u
    if n or not out:
        out += DIG[n]
    if fp:
        out += "점" + "".join(DIG[int(c)] for c in fp)
    return out


def native_ko(m):
    """보드 번호 '7쪽' → '일곱쪽' (국내에서는 보드를 일곱 쪽, 열네 쪽으로 읽음, 2027-01-02 준서님)"""
    n = int(m.group(1))
    if not 0 < n < 40:
        return m.group(0)
    return ["", "열", "스물", "서른"][n // 10].replace("스물", "스무" if n == 20 else "스물") + ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉"][n % 10] + "쪽"


def ko_nums(t):
    t = t.replace("%", "퍼센트")
    t = re.sub(r"(\d+)\s*쪽", native_ko, t)
    return re.sub(r"\d[\d,]*(?:\.\d+)?", num_ko, t)


def cer(a, b):
    b = ko_nums(b)
    a = re.sub(r"[^가-힣0-9]", "", a); b = re.sub(r"[^가-힣0-9]", "", b)
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ca != cb))
    return d[len(b)] / max(1, len(a))


MODE = spec.get("clone_mode", "flow")
best_mode = MODE == "sentence_best"


def norm(t):
    return re.sub(r"[^가-힣0-9]", "", t)


def rises(x, sr, text, words):
    """평서문(. 로 끝나는 문장) 끝 음절이 올라가는 개수와 문장 수. 끝 단어 마지막 부분의 음높이 변화(반음)로 본다."""
    try:
        import librosa
    except Exception:
        return 0, 0
    if not words:   # 한숨('하.')처럼 받아쓰기가 비면 끝올림 검사를 건너뛴다
        return 0, 0
    sents = [t for t in re.split(r"(?<=[.?!])\s*", text.strip()) if t]
    tot = sum(len(norm(t)) for t in sents) or 1
    hyp_tot = sum(len(norm(w[2])) for w in words) or 1
    n_up, n_dec, acc = 0, 0, 0
    for t in sents:
        acc += len(norm(t))
        if not t.rstrip().endswith("."):
            continue
        target, c, k = acc / tot * hyp_tot, 0, 0
        while k < len(words) - 1 and c + len(norm(words[k][2])) < target - 0.5:
            c += len(norm(words[k][2])); k += 1
        a_, b_ = words[k][0], words[k][1] + 0.06
        seg = x[max(0, int(a_ * sr)):min(len(x), int(b_ * sr))]
        if len(seg) < int(0.15 * sr):
            continue
        f0, vf, _ = librosa.pyin(seg.astype(np.float32), fmin=70, fmax=400, sr=sr, frame_length=1024, hop_length=240)
        f0 = f0[vf] if vf is not None else f0[~np.isnan(f0)]
        if len(f0) < 6:
            continue
        n_dec += 1
        m = len(f0)
        head, tail = np.median(f0[: m // 2]), np.median(f0[-max(2, m // 4):])
        if 12 * np.log2(tail / head) > 1.5:
            n_up += 1
    return n_up, n_dec


def paragraphs(lines, maxc=int(spec.get("para_chars", 125))):
    """이어지는 줄을 maxc 글자 안쪽으로 묶는다 (정리 장면은 따로)."""
    groups, cur, n = [], [], 0
    for i, ln in enumerate(lines):
        L = len(ln["text"])
        if cur and (n + L > maxc or ln.get("break_before") or ln["scene"] == "summary"):
            groups.append(cur); cur, n = [], 0
        cur.append(i); n += L
    if cur:
        groups.append(cur)
    return groups


def split_at_lines(x, sr, texts, words):
    """문단 음성을 줄 경계에서 자른다. words: [(start, end, text)] (받아쓰기 단어 시각)."""
    tot = sum(len(norm(t)) for t in texts)
    hyp_tot = sum(len(norm(w[2])) for w in words) or 1
    e = np.convolve(np.abs(x), np.ones(int(sr * 0.02)) / int(sr * 0.02), mode="same")
    cuts, acc = [], 0
    for t in texts[:-1]:
        acc += len(norm(t))
        target = acc / tot * hyp_tot
        c, k = 0, 0
        while k < len(words) - 1 and c + len(norm(words[k][2])) < target:
            c += len(norm(words[k][2])); k += 1
        # words[k] 가 경계를 넘는 단어: 그 단어 앞/뒤 중 더 가까운 쪽 틈
        before = abs(target - c); after = abs(c + len(norm(words[k][2])) - target)
        j = k if before <= after else min(k + 1, len(words) - 1)
        a_, b_ = (words[j - 1][1], words[j][0]) if j > 0 else (words[0][0] - 0.2, words[0][0])
        if b_ - a_ < 0.04:
            a_, b_ = a_ - 0.12, b_ + 0.12
        lo, hi = max(0, int(a_ * sr)), min(len(x) - 1, int(b_ * sr))
        cuts.append(lo + int(np.argmin(e[lo:hi + 1])) if hi > lo else lo)
    edges = [0] + cuts + [len(x)]
    outs = []
    for a_, b_ in zip(edges[:-1], edges[1:]):
        y = x[a_:b_].copy()
        y = trim(y, sr, keep=0.05)
        outs.append(y)
    return outs


if MODE == "flow":
    # 문단(2~3줄) 단위로 한 번에 읽어 억양이 이어지게 하고, 받아쓰기 단어 시각으로 줄마다 다시 자른다.
    from faster_whisper import WhisperModel
    asr = WhisperModel(spec.get("asr_model", "small"), device="cpu", compute_type="int8")
    NC = int(spec.get("candidates", 3))
    sr = cv.sample_rate
    lines = spec["lines"]
    OK = float(spec.get("cer_ok", 0.15))

    def best_take(text, seed):
        cands = []
        for c in range(NC + 2):  # 끝이 올라간 것만 남으면 2번까지 더 만든다
            if c >= NC and min(cands, key=lambda z: z[0])[5] == 0:
                break
            torch.manual_seed(seed + c)
            x = trim(synth(text, whole=True), sr)
            tmp = f"/tmp/take_{seed}_{c}.wav"
            sf.write(tmp, x, sr, subtype="PCM_16")
            segs, _ = asr.transcribe(tmp, language="ko", beam_size=5, word_timestamps=True)
            segs = list(segs)
            words = [(w.start, w.end, ko_nums(w.word)) for s_ in segs for w in (s_.words or [])]
            hyp = " ".join(s_.text.strip() for s_ in segs)
            rate = len(x) / sr / max(1, len(norm(text)))
            up, dec = rises(x, sr, text, words)
            score = cer(text, hyp) + 0.5 * max(0.0, abs(rate - 0.125) - 0.035) + 0.2 * up
            cands.append((score, c, x, words, hyp, up))
            print(f"  후보{c}: 점수 {score:.3f} 글자당 {rate:.3f}s 끝올림 {up}/{dec} | {hyp}", flush=True)
            if score < 0.04 and up == 0:
                break
        cands.sort(key=lambda z: z[0])
        return cands[0][:5]

    for gi, idxs in enumerate(paragraphs(lines)):
        texts = [lines[i]["text"] for i in idxs]
        print(f"문단{gi} ({len(idxs)}줄)", flush=True)
        score, c, x, words, hyp = best_take(" ".join(texts), 7000 + 100 * gi)
        if len(idxs) > 1 and score <= OK and words:
            parts = split_at_lines(x, sr, texts, words)
            print(f"-> 문단{gi} 후보{c} 사용 (점수 {score:.3f})", flush=True)
        elif len(idxs) == 1:
            parts = [x]
        else:
            # 문단으로 읽다 빠뜨리거나 틀리면 줄마다 따로 (예전 방식)
            print(f"-> 문단{gi} 점수 {score:.3f} 높음, 줄마다 따로 만든다", flush=True)
            parts = [best_take(t, 9000 + 100 * gi + 10 * k)[2] for k, t in enumerate(texts)]
        for i, y in zip(idxs, parts):
            f = out / f"{i:02d}_{lines[i]['scene']}.wav"
            sf.write(str(f), y, sr, subtype="PCM_16")
            info.append({**lines[i], "file": f.name, "duration": round(len(y) / sr, 3), "para": gi})
            print(f.name, round(len(y) / sr, 2), lines[i]["text"], flush=True)
    (out / "durations.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(0)

best_mode = spec.get("clone_mode") == "sentence_best"
NC = int(spec.get("candidates", 3))
asr = None
if best_mode:
    from faster_whisper import WhisperModel
    asr = WhisperModel(spec.get("asr_model", "small"), device="cpu", compute_type="int8")
sr = cv.sample_rate
for i, line in enumerate(spec["lines"]):
    f = out / f"{i:02d}_{line['scene']}.wav"
    if not best_mode:
        sf.write(str(f), synth(line["text"]), sr, subtype="PCM_16")
    else:
        # 문장 단위로 NC 번씩 만들고, 받아쓰기 정확도(CER) + 끝음 늘어짐으로 가장 좋은 것을 고른다
        sents = [x.strip() for x in re.split(r"(?<=[.?!])\s+", line["text"]) if x.strip()]
        parts = []
        for si, sent in enumerate(sents):
            cands = []
            for c in range(NC):
                torch.manual_seed(1000 * i + 10 * si + c)
                x = trim(synth(sent), sr)
                tmp = f"/tmp/cand_{i}_{si}_{c}.wav"
                sf.write(tmp, x, sr, subtype="PCM_16")
                segs, _ = asr.transcribe(tmp, language="ko", beam_size=5)
                hyp = " ".join(s_.text.strip() for s_ in segs)
                score = cer(sent, hyp) + 0.2 * max(0.0, tail_len(x, sr) - 0.25)
                cands.append((score, c, x, hyp))
                print(f"  {f.name} 문장{si} 후보{c}: 점수 {score:.3f} 끝음 {tail_len(x, sr):.2f}s | {hyp}", flush=True)
            cands.sort(key=lambda z: z[0])
            parts.append(cands[0][2])
            print(f"  -> 문장{si} 후보{cands[0][1]} 선택", flush=True)
        gap = np.zeros(int(sr * 0.18))
        y = parts[0]
        for p_ in parts[1:]:
            y = np.concatenate([y, gap, p_])
        sf.write(str(f), y, sr, subtype="PCM_16")
    with wave.open(str(f)) as w:
        d = w.getnframes() / w.getframerate()
    info.append({**line, "file": f.name, "duration": round(d, 3)})
    print(f.name, round(d, 2), line["text"], flush=True)
(out / "durations.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")

# 지시문(instruct)이 있으면 같은 대본을 '밝고 활기찬 말투' 버전으로 한 벌 더 만든다 (비교용)
instr = spec.get("instruct", "").strip()
if instr:
    out2 = post / (outname + "_fun"); out2.mkdir(exist_ok=True)
    info2 = []
    try:
        for i, line in enumerate(spec["lines"]):
            f = out2 / f"{i:02d}_{line['scene']}.wav"
            chunks = [r["tts_speech"] for r in cv.inference_instruct2(line["text"], instr + "<|endofprompt|>", prompt, stream=False)]
            sf.write(str(f), torch.cat(chunks, dim=1).squeeze(0).cpu().numpy(), cv.sample_rate, subtype="PCM_16")
            with wave.open(str(f)) as w:
                d = w.getnframes() / w.getframerate()
            info2.append({**line, "file": f.name, "duration": round(d, 3)})
            print("fun", f.name, round(d, 2), flush=True)
        (out2 / "durations.json").write_text(json.dumps(info2, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        print("instruct 실패:", e)
