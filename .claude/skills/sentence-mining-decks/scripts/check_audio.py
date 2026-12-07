"""Listen to every clip with Whisper and compare it with the text it should say.

    check_audio.py DIR [DIR ...] [--lang es] [--threshold 0.9] [--show 6]

Each DIR holds an expected.json written by the build scripts: {audio file relative to DIR: the text it should say}.
Prints how many clips match exactly after ignoring case, accents and punctuation, and the worst ones.
Whisper writes spoken numbers as digits ("noventa y cinco" -> "95"); with num2words installed they are turned
back into Spanish words before comparing, so that is not reported as a mismatch.
How to read a low score is in SKILL.md (short shouts and loanwords score low even when the clip is fine).
"""
import argparse
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import strip_accents

from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("dirs", nargs="+"); ap.add_argument("--lang", default="es")
ap.add_argument("--threshold", type=float, default=0.9); ap.add_argument("--show", type=int, default=6)
a = ap.parse_args()
try:
    from num2words import num2words
except ImportError:
    num2words = None


def digits_to_words(text, lang):
    if not num2words:
        return text
    def one(m):
        try:
            return num2words(int(m.group()), lang=lang)
        except Exception:
            return m.group()
    return re.sub(r"\d+", one, text)


norm = lambda s: " ".join(re.findall(r"[a-z0-9]+", strip_accents(s.lower())))
model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
rows = []
for d in a.dirs:
    for f, want in json.load(open(os.path.join(d, "expected.json"), encoding="utf8")).items():
        segs, _ = model.transcribe(os.path.join(d, f), language=a.lang, beam_size=5, condition_on_previous_text=False)
        got = digits_to_words(" ".join(s.text.strip() for s in segs), a.lang)
        rows.append((difflib.SequenceMatcher(None, norm(want), norm(got)).ratio(), f, want, got))
bad = [r for r in rows if r[0] < a.threshold]
print(f"{len(rows)} clips; exact: {sum(r[0] == 1.0 for r in rows)}; below {a.threshold}: {len(bad)}")
for score, f, want, got in sorted(rows)[:a.show]:
    print(f"{score:.2f} {f}\n   WANT {want}\n   GOT  {got}")
sys.exit(1 if bad else 0)
