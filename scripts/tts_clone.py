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
try:  # 확인용: 실제로 읽은 문장을 받아 적어 로그에 남긴다
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe("/tmp/ref.wav", language="ko")
    print("받아쓰기:", " ".join(x.text.strip() for x in segs))
except Exception as e:
    print("받아쓰기 건너뜀:", e)

cv = CosyVoice2("pretrained_models/CosyVoice2-0.5B", load_jit=False, load_trt=False, fp16=False)
prompt = "/tmp/ref.wav"  # 최신 CosyVoice 는 파일 경로를 받음
spec = json.loads((post / "narration.json").read_text(encoding="utf-8"))
out = post / outname; out.mkdir(exist_ok=True)
info = []
import torch, re
import numpy as np


def synth(text):
    chunks = [r["tts_speech"] for r in cv.inference_zero_shot(text, prompt_text, prompt, stream=False)]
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


def cer(a, b):
    a = re.sub(r"[^가-힣0-9]", "", a); b = re.sub(r"[^가-힣0-9]", "", b)
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ca != cb))
    return d[len(b)] / max(1, len(a))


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
