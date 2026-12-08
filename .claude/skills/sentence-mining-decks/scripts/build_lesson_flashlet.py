"""Flashlet words deck from a lesson: each word with its own spoken audio, the line it came from as the hint.

    build_lesson_flashlet.py LESSON.json OUT.flashlet.zip CODE [--title "SB Words"] [--group "Spanish phrases"]
                             [--dialect mx|pr|us] [--answer-with term|definition]

- term = the Spanish word (audio is Edge TTS in the chosen dialect); definition = the English meaning.
- hint = the line the word came from with the word blanked; note = that line in English plus the lesson's examples.
- Typed answers: other English wordings are accepted (a/b, parentheses, "the"/"to" optional).
- answerWith defaults to "term": Learn and Test ask you to PRODUCE the Spanish. Switch in Learn's options, or pass definition.
"""
import argparse
import json
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import apply_known, load_known, VOICES, accepts_en, blank, clip_text, lesson_lines, make_audio, plain, slug, strip_article, write_expected

ap = argparse.ArgumentParser()
ap.add_argument("lesson"); ap.add_argument("out"); ap.add_argument("code")
ap.add_argument("--title", default=None); ap.add_argument("--group", default="Spanish phrases")
ap.add_argument("--dialect", default="mx", choices=sorted(VOICES)); ap.add_argument("--rate", default="-10%")
ap.add_argument("--answer-with", default="term", choices=["term", "definition"])
ap.add_argument("--known", help="known-words.txt: words the user already knows")
ap.add_argument("--skip-known", action="store_true", help="drop known words instead of stopping")
a = ap.parse_args()

lines = lesson_lines(json.load(open(a.lesson, encoding="utf8")))
if a.known:
    new_lines, dropped = apply_known(lines, load_known(a.known))
    if dropped and not a.skip_known:
        sys.exit(f"{len(dropped)} vocab words are already known: {', '.join(dropped)}.\n"
                 "Remove them from the lesson, or pass --skip-known to drop them.")
    if dropped:
        print(f"skipped {len(dropped)} known words: {', '.join(dropped)}")
    lines = new_lines
cards, seen = [], set()
for l in lines:
    for v in l.get("vocab", []):
        cid = slug(v["term"])
        if not cid or cid in seen:
            continue
        seen.add(cid)
        es, en = plain(l["es"]), plain(l.get("en", ""))
        note = f"{es} = {en}"
        for x in v.get("examples", []):
            add = x["note"] if "note" in x else f"{plain(x['es'])} = {plain(x['en'])}"
            if len(note) + len(add) + 3 <= 300:
                note += " · " + add
        card = {"id": cid, "term": v["term"], "definition": v["meaning"], "hint": clip_text(blank(v["term"], es) or es, 200),
                "note": clip_text(note, 300), "audio": f"audio/{cid}.mp3"}
        acc = accepts_en(v["meaning"])
        if acc:
            card["accept"] = acc
        cards.append(card)
if len(cards) < 2:
    sys.exit("Flashlet needs at least 2 cards in a deck.")
if len(cards) > 1000:
    sys.exit(f"{len(cards)} cards: a Flashlet deck holds at most 1000. Split the lesson.")

audio_dir = os.path.join(os.path.dirname(os.path.abspath(a.out)), f"{a.code}_term_audio")
made = make_audio([(c["term"], VOICES[a.dialect][0], a.rate, f"{c['id']}.mp3") for c in cards], audio_dir)
write_expected(audio_dir, {f"{c['id']}.mp3": c["term"] for c in cards})
big = [c["id"] for c in cards if os.path.getsize(os.path.join(audio_dir, c["id"] + ".mp3")) > 180 * 1024]
if big:
    sys.exit(f"Audio over Flashlet's 180 KB per clip limit: {big}")

deck = {"flashlet": 1, "id": slug(a.code) + "-words", "title": a.title or f"{a.code} Words", "group": a.group, "version": "1",
        "description": f"Words from {a.code}, each with the line it came from.",
        "languages": {"term": "es", "definition": "en"}, "answerWith": a.answer_with, "cards": cards}
if len(json.dumps(deck).encode()) > 200 * 1024:
    sys.exit("The deck JSON is over Flashlet's 200 KB limit. Split the lesson.")
with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(f"{slug(a.code)}-words.flashlet.json", json.dumps(deck, ensure_ascii=False, indent=1))
    for c in cards:
        z.write(os.path.join(audio_dir, c["id"] + ".mp3"), c["audio"], compress_type=zipfile.ZIP_STORED)
print(f"{a.out}: {len(cards)} cards ({made} new clips)")
