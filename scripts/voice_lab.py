#!/usr/bin/env python3
"""목소리 후보 여러 개 만들기 (한 줄씩, 여러 컴퓨터에서 동시에).
사용법 (CosyVoice 폴더 안): python ../scripts/voice_lab.py ../posts/<폴더>/narration.json MODEL(v2|v3) 줄번호 출력폴더
기본은 v3 (CosyVoice 3, 2027-01-02 준서님이 고른 목소리), 줄마다 후보 4개.
후보마다 원본 wav 와 받아쓰기(단어 시각)를 남기고, 고르기와 말끝 다듬기는 scripts/voice_ends.py 가 한다.
홀수 후보는 뒤에 이어지는 말을 붙여 읽혀서, 문장 끝이 '녹음의 끝'이 되지 않게 한다(끝이 덜 어색함)."""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, os.getcwd()); sys.path.append("third_party/Matcha-TTS")
import soundfile as sf, torch
SPEC, MODEL, IDX, OUT = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), Path(sys.argv[4]); spec = json.loads(SPEC.read_text(encoding="utf-8")); line = spec["lines"][IDX]; OUT.mkdir(parents=True, exist_ok=True)
REF_TEXT = ("안녕하세요, 앤볼이에요. 볼링을 치다 보면 연습 때는 잘 들어가던 공이, 중요한 프레임에서만 빠지는 경우가 있죠? "
            "저도 선수 생활을 하면서 이런 순간을 정말 많이 겪었어요. 그래서 오늘은 그 이유를 실제 연구로 확인해 봤어요. "
            "세계 랭커 열한 명이 참여했고, 스트라이크 비율은 사십육 퍼센트에서 삼십일 퍼센트로 줄었어요.")
V = Path(__file__).resolve().parent.parent / "voice"; G = ["gpg", "--batch", "--yes", "--pinentry-mode", "loopback", "--passphrase", os.environ["VOICE_KEY"]]
if (V / "key.asc.gpg").exists():
    subprocess.run(G + ["-o", "/tmp/k.asc", "-d", str(V / "key.asc.gpg")], check=True); subprocess.run(["gpg", "--batch", "--import", "/tmp/k.asc"], check=True); os.remove("/tmp/k.asc")
subprocess.run(G + ["-o", "/tmp/ref.flac", "-d", str(V / "ref.flac.gpg")], check=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/ref.flac", "-ac", "1", "-ar", "24000", "/tmp/ref0.wav"], check=True)
from faster_whisper import WhisperModel
asr = WhisperModel("medium", device="cpu", compute_type="int8")


def words(f):
    s, _ = asr.transcribe(f, language="ko", beam_size=5, word_timestamps=True); return [[round(w.start, 3), round(w.end, 3), w.word] for x in s for w in (x.words or [])]


ws = words("/tmp/ref0.wav"); k = [i for i, w in enumerate(ws) if "줄었" in w[2]][-1]; end = min(ws[k][1] + .3, (ws[k][1] + ws[k + 1][0]) / 2 if k + 1 < len(ws) else 99)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/ref0.wav", "-t", f"{end:.3f}", "/tmp/ref.wav"], check=True); print("참고 음성", round(end, 2))
if MODEL == "v3":
    from cosyvoice.cli.cosyvoice import AutoModel
    cv = AutoModel(model_dir="pretrained_models/Fun-CosyVoice3-0.5B"); ptext = "You are a helpful assistant.<|endofprompt|>" + REF_TEXT
else:
    from cosyvoice.cli.cosyvoice import CosyVoice2
    cv = CosyVoice2("pretrained_models/CosyVoice2-0.5B", load_jit=False, load_trt=False, fp16=False); ptext = REF_TEXT
TAIL = spec.get("tail", " 그럼 다음으로 넘어가 볼게요."); res = []
for c in range(int(spec.get("candidates", 4))):
    t = line["text"] + (TAIL if c % 2 else ""); torch.manual_seed(31000 + 100 * IDX + c)
    try:
        x = torch.cat([r["tts_speech"] for r in cv.inference_zero_shot(t, ptext, "/tmp/ref.wav", stream=False, speed=float(spec.get("clone_speed", 1.12)), text_frontend=False)], dim=1).squeeze(0).cpu().numpy()
    except Exception as e:  # noqa: BLE001
        print("실패", c, repr(e)[:300], flush=True); continue
    f = OUT / f"{IDX:02d}_{line['scene']}_{MODEL}_{c}.flac"; sf.write(str(f), x, cv.sample_rate, subtype="PCM_16"); w = words(str(f)); res.append({"file": f.name, "model": MODEL, "c": c, "tail": bool(c % 2), "words": w, "text": line["text"], "scene": line["scene"]}); print(f.name, round(len(x) / cv.sample_rate, 2), "".join(q[2] for q in w), flush=True)
    (OUT / f"{IDX:02d}_{line['scene']}_{MODEL}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
