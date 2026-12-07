"""Turn one or more transcripts into a draft lesson to fill in.

    draft_lesson.py OUT.json PASS1.json [PASS2.json ...] [--title "..."] [--source ep.mp4] [--max-len 9]

- The first transcript wins. Segments from later ones are added only where they do not overlap a kept segment.
- Segments longer than --max-len seconds are split at sentence ends, using the word timestamps.
- Lines that look made up are flagged "check": true (a phrase repeated three or more times in a row, very low
  confidence, or likely silence). Listen to those before keeping them.
The output has an empty "en" and an empty "vocab" for every line: fill them in (see reference/lesson-format.md).
"""
import argparse
import json
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import words

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("transcripts", nargs="+")
ap.add_argument("--title", default=""); ap.add_argument("--source", default="")
ap.add_argument("--max-len", type=float, default=9.0)
a = ap.parse_args()


def split(seg):
    """Split a long segment at sentence-final punctuation."""
    if seg["end"] - seg["start"] <= a.max_len or not seg.get("words"):
        return [seg]
    out, cur = [], []
    for w in seg["words"]:
        cur.append(w)
        if re.search(r"[.?!…]$", w["w"].strip()) and cur[-1]["e"] - cur[0]["s"] >= 1.0:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    if len(out) < 2:
        return [seg]
    return [{**seg, "start": c[0]["s"], "end": c[-1]["e"], "text": "".join(x["w"] for x in c).strip(), "words": c} for c in out]


kept = []
for path in a.transcripts:
    new = []
    for seg in json.load(open(path, encoding="utf8")):
        for part in split(seg):
            overlap = any(min(part["end"], k["end"]) - max(part["start"], k["start"]) >=
                          0.5 * min(part["end"] - part["start"], k["end"] - k["start"]) for k in kept)
            if not overlap and part["text"]:
                new.append(part)
    kept += new
kept.sort(key=lambda s: s["start"])

lines, run = [], 0
for i, s in enumerate(kept):
    key = " ".join(words(s["text"]))
    run = run + 1 if i and key == " ".join(words(kept[i - 1]["text"])) else 1
    if run > 1:
        continue                                       # the same line again and again: keep the first
    flag = (run == 1 and i + 2 < len(kept) and all(" ".join(words(kept[i + k]["text"])) == key for k in (1, 2))) \
        or s.get("avg_logprob", 0) < -1.0 or s.get("no_speech_prob", 0) > 0.6
    line = {"start": round(s["start"], 2), "end": round(s["end"], 2), "es": s["text"], "en": "", "vocab": []}
    if flag:
        line["check"] = True
    lines.append(line)

json.dump({"title": a.title, "source": os.path.basename(a.source), "lines": lines},
          open(a.out, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(f"{len(lines)} lines, {sum(1 for l in lines if l.get('check'))} flagged to check -> {a.out}")
