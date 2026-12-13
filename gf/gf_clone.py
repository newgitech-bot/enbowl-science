#!/usr/bin/env python3
"""먹스타 릴스 테스트: 여자친구 목소리를 CosyVoice 2 로 복제해 gf/script.json 을 읽는다.
참고 음성 gf/ref.flac.gpg 는 저장소 공개키(voice/pub.asc)로 암호화돼 있고,
Secrets 의 VOICE_KEY 로 비밀키(voice/key.asc.gpg)를 풀어 복호화한다. (scripts/tts_clone.py 와 같은 방식)
문장마다 후보 N개를 만들고, 평서문 끝이 질문처럼 올라가는 정도가 가장 작은 후보를 고른다.
사용법 (CosyVoice 폴더 안에서): python ../gf/gf_clone.py ../gf ../gf_out
"""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, os.getcwd()); sys.path.append(os.path.join(os.getcwd(), "third_party/Matcha-TTS"))
import numpy as np, soundfile as sf, torch, librosa
from cosyvoice.cli.cosyvoice import CosyVoice2

src = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
repo = Path(__file__).resolve().parent.parent
G = ["gpg", "--batch", "--yes", "--pinentry-mode", "loopback", "--passphrase", os.environ["VOICE_KEY"]]
subprocess.run(G + ["-o", "/tmp/voice_key.asc", "-d", str(repo / "voice" / "key.asc.gpg")], check=True)
subprocess.run(["gpg", "--batch", "--import", "/tmp/voice_key.asc"], check=True)
os.remove("/tmp/voice_key.asc")
subprocess.run(["gpg", "--batch", "--yes", "-o", "/tmp/gf_ref.flac", "-d", str(src / "ref.flac.gpg")], check=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/gf_ref.flac", "-ac", "1", "-ar", "24000", "/tmp/gf_ref.wav"], check=True)

spec = json.loads((src / "script.json").read_text(encoding="utf-8"))
cv = CosyVoice2("pretrained_models/CosyVoice2-0.5B", load_jit=False, load_trt=False, fp16=False)
sr = cv.sample_rate
N = int(spec.get("candidates", 1))


def trim(x, keep=0.05):
    e = np.convolve(np.abs(x), np.ones(int(sr * 0.02)) / int(sr * 0.02), mode="same")
    idx = np.where(e > max(e.max() * 0.04, 1e-4))[0]
    if len(idx) == 0:
        return x
    y = x[max(0, idx[0] - int(sr * keep)): min(len(x), idx[-1] + int(sr * keep))].copy()
    n = int(sr * 0.03); y[-n:] *= np.linspace(1, 0, n)
    return y


def end_rise(x):
    """마지막 0.35초 음높이 vs 그 앞 0.8초 음높이 (반음). 클수록 끝이 올라감."""
    f0, vf, _ = librosa.pyin(x, fmin=90, fmax=500, sr=sr, frame_length=1024, hop_length=240)
    t = np.arange(len(f0)) * 240 / sr
    ok = vf & ~np.isnan(f0)
    if ok.sum() < 8:
        return 0.0, 0.0
    tv = t[ok]; fv = f0[ok]; last = tv[-1]
    tail = fv[tv > last - 0.35]; body = fv[(tv <= last - 0.35) & (tv > last - 1.15)]
    if len(tail) < 3 or len(body) < 3:
        return 0.0, float(np.median(fv))
    return float(12 * np.log2(np.median(tail) / np.median(body))), float(np.median(fv))


gap = np.zeros(int(sr * 0.3), dtype=np.float32)
parts, info, t = [], [], 0.0
for i, line in enumerate(spec["lines"], 1):
    cands = []
    for k in range(N):
        torch.manual_seed(1000 * i + k)
        gen = cv.inference_zero_shot(line, spec["ref_text"], "/tmp/gf_ref.wav", stream=False,
                                     speed=float(spec.get("speed", 1.0)))
        y = trim(torch.cat([r["tts_speech"] for r in gen], dim=1).squeeze(0).cpu().numpy().astype(np.float32))
        rise, f0 = end_rise(y)
        # 끝 올림 + (느낌표 아닌 문장은 더 엄격) - 밝기(평균 음높이) 약간 가산
        strict = 1.0 if line.rstrip().endswith("!") else 1.5
        score = max(rise, 0) * strict - 0.01 * f0
        cands.append((score, rise, f0, y))
        print(f"[{i}.{k}] rise {rise:+.1f}st f0 {f0:.0f}Hz {len(y)/sr:.2f}s", flush=True)
    score, rise, f0, y = min(cands, key=lambda c: c[0])
    sf.write(out / f"line{i:02d}.wav", y, sr)
    info.append({"text": line, "start": round(t, 2), "end": round(t + len(y) / sr, 2),
                 "rise_st": round(rise, 1), "f0": round(f0)})
    t += len(y) / sr + len(gap) / sr
    parts += [y, gap]
    print(f"[{i}] 선택: rise {rise:+.1f}st f0 {f0:.0f}Hz  {line}", flush=True)
full = np.concatenate(parts[:-1])
sf.write(out / "voice_full.wav", full, sr)
(out / "timing.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
os.remove("/tmp/gf_ref.flac"); os.remove("/tmp/gf_ref.wav")
