import json, time, sys
from pathlib import Path
import numpy as np

WAV = Path(r"D:\AAA_Courses\实验对比\_lesson_audio.wav")
OUT_TXT = Path(r"D:\AAA_Courses\计算机网路\yuketang_recordings\第七章_应用层_2_2026-11-26_transcript.txt")
OUT_JSONL = Path(r"D:\AAA_Courses\实验对比\_transcript_chunks.jsonl")

CHUNK_SEC = 300
SR = 16000

def main():
    import soundfile as sf
    import torch
    print("cuda", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "", flush=True)
    wav, sr = sf.read(str(WAV), dtype="float32")
    if sr != SR:
        raise SystemExit(f"sr={sr}, expect {SR}")
    print("audio seconds", len(wav) / SR, flush=True)
    t0 = time.time()
    from funasr import AutoModel
    model = AutoModel(
        model="paraformer-zh",
        vad_model="fsmn-vad",
        punc_model="ct-punc",
        device="cuda:0",
        disable_update=True,
    )
    print("model ready", round(time.time() - t0, 1), "s", flush=True)

    chunk_n = CHUNK_SEC * SR
    chunks = []
    f = open(OUT_JSONL, "w", encoding="utf-8")
    for ci, start in enumerate(range(0, len(wav), chunk_n), 1):
        seg = wav[start:start + chunk_n]
        t1 = time.time()
        res = model.generate(input=seg, batch_size_s=300)
        text = res[0].get("text", "") if res else ""
        item = {"index": ci, "start_sec": start // SR, "end_sec": min(len(wav), start + chunk_n) // SR, "text": text}
        chunks.append(item)
        f.write(json.dumps(item, ensure_ascii=False) + "\n")
        f.flush()
        print(f"chunk {ci} {item['start_sec']}-{item['end_sec']}s  {round(time.time()-t1,1)}s chars={len(text)}", flush=True)
    f.close()

    full = "\n".join(c["text"] for c in chunks)
    OUT_TXT.parent.mkdir(parents=True, exist_ok=True)
    OUT_TXT.write_text(full, encoding="utf-8")
    print("done total", round(time.time() - t0, 1), "s chars", len(full), "->", OUT_TXT, flush=True)

if __name__ == "__main__":
    main()
