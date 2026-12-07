"""Transcribe speech with word timestamps (faster-whisper, CPU is fine).

    transcribe.py MEDIA OUT.json [--lang es] [--no-vad] [--multilingual] [--prompt "names, places"]

MEDIA can be a video or audio file. Run it twice on anything with music or loud effects:
    transcribe.py ep.mp4 pass1.json                  # voice-activity filter on: clean, but can skip speech under music
    transcribe.py ep.mp4 pass2.json --no-vad         # catches quiet lines, but can invent text in silence
then give both to draft_lesson.py, which keeps pass 1 and only adds the lines pass 2 found.
Use --multilingual for a lesson where the teacher switches between English and Spanish.
"""
import argparse
import json
import os
import subprocess
import tempfile
import time

from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("media"); ap.add_argument("out")
ap.add_argument("--lang", default="es"); ap.add_argument("--no-vad", action="store_true")
ap.add_argument("--multilingual", action="store_true"); ap.add_argument("--prompt", default=None)
ap.add_argument("--model", default="large-v3-turbo"); ap.add_argument("--threads", type=int, default=4)
a = ap.parse_args()

wav = a.media
if not a.media.lower().endswith(".wav"):
    wav = os.path.join(tempfile.mkdtemp(), "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.media, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)

model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=a.threads)
t0 = time.time()
kw = dict(word_timestamps=True, vad_filter=not a.no_vad, condition_on_previous_text=False, beam_size=5)
if a.multilingual:
    kw["multilingual"] = True
else:
    kw["language"] = a.lang
if a.prompt:
    kw["initial_prompt"] = a.prompt            # names Whisper keeps misspelling
segs, _ = model.transcribe(wav, **kw)
out = []
for s in segs:
    out.append({"start": s.start, "end": s.end, "text": s.text.strip(), "avg_logprob": s.avg_logprob,
                "no_speech_prob": s.no_speech_prob, "words": [{"w": w.word, "s": w.start, "e": w.end} for w in (s.words or [])]})
    print(f"{s.start:7.2f} {s.end:7.2f} {s.text.strip()}", flush=True)
json.dump(out, open(a.out, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(f"{len(out)} segments in {time.time() - t0:.0f}s -> {a.out}")
