"""Sentence deck and word deck for Flashi / Anki (.apkg) from a lesson and the audio or video it came from.

    build_sentence_decks.py LESSON.json MEDIA OUT_DIR CODE [--parent Spanish] [--only sentences|words]
                            [--allow-missing-en]

Writes OUT_DIR/CODE_sentences.apkg and OUT_DIR/CODE_words.apkg (clips are cut from MEDIA into OUT_DIR/media).
- Sentence card: the audio clip and the Spanish line on the front; the English translation on the back.
- Word card: the word, the line it came from and its audio on the front; the meaning, the line in English,
  and the examples and notes on the back.
Notes get stable ids, so rebuilding and re-importing updates cards in place and keeps review history.
"""
import argparse
import html
import os
import re
import sys

import genanki

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import apply_known, load_known, cut_clip, hl, lesson_lines, plain, slug, stable_id, strip_article, words, write_expected

import json

ap = argparse.ArgumentParser()
ap.add_argument("lesson"); ap.add_argument("media"); ap.add_argument("out"); ap.add_argument("code")
ap.add_argument("--parent", default="Spanish"); ap.add_argument("--only", choices=["sentences", "words"])
ap.add_argument("--allow-missing-en", action="store_true")
ap.add_argument("--known", help="known-words.txt: words the user already knows")
ap.add_argument("--skip-known", action="store_true", help="drop known words (and their highlights) instead of stopping")
a = ap.parse_args()

L = json.load(open(a.lesson, encoding="utf8"))
lines = lesson_lines(L)
if a.known:
    new_lines, dropped = apply_known(lines, load_known(a.known))
    if dropped and not a.skip_known:
        sys.exit(f"{len(dropped)} vocab words are already known: {', '.join(dropped)}.\n"
                 "Remove them from the lesson, or pass --skip-known to drop them and their highlights.")
    if dropped:
        print(f"skipped {len(dropped)} known words: {', '.join(dropped)}")
    lines = new_lines
media_dir = os.path.join(a.out, "media"); os.makedirs(media_dir, exist_ok=True)

missing = [l for l in lines if not l.get("en", "").strip()]
if missing and not a.allow_missing_en:
    sys.exit(f"{len(missing)} lines have no English yet (first at {missing[0]['start']}s). Fill in \"en\" or pass --allow-missing-en.")
flagged = [l for l in lines if l.get("check")]
if flagged:
    print(f"warning: {len(flagged)} lines are still flagged \"check\" (first at {flagged[0]['start']}s). "
          "Listen to them, then fix the text and delete the flag.")

CSS = """
.card { font-family: -apple-system, system-ui, sans-serif; font-size: 22px; text-align: center;
        color: #1b1b1b; background: #fff; line-height: 1.4; padding: 8px; }
.nightMode .card, .card.nightMode { color: #eee; background: #1e1e1e; }
.es { font-size: 28px; font-weight: 700; }
.term { font-size: 40px; font-weight: 700; color: #3993fe; }
.hl { color: #ff9f2e; font-weight: 700; }
.en { font-size: 22px; font-style: italic; color: #555; }
.nightMode .en { color: #bbb; }
.meaning { font-size: 30px; font-weight: 700; }
.ex { font-size: 19px; margin-top: 14px; }
.ex .exen { font-style: italic; color: #777; }
.note { font-size: 17px; color: #777; margin-top: 12px; }
.src { font-size: 13px; color: #999; margin-top: 18px; }
hr#answer { margin: 16px 0; }
"""
sent_model = genanki.Model(
    stable_id("flashi-sentence-audio-v1"), "Episode Sentence (audio)",
    fields=[{"name": n} for n in ("Spanish", "English", "Audio", "Source")],
    templates=[{"name": "Listen + read", "qfmt": '{{Audio}}<div class="es">{{Spanish}}</div>',
                "afmt": '{{FrontSide}}<hr id="answer"><div class="en">{{English}}</div><div class="src">{{Source}}</div>'}],
    css=CSS)
word_model = genanki.Model(
    stable_id("flashi-episode-word-v1"), "Episode Word (audio)",
    fields=[{"name": n} for n in ("Term", "Meaning", "Sentence", "SentenceEnglish", "Audio", "Examples", "Source")],
    templates=[{"name": "Word in context",
                "qfmt": '<div class="term">{{Term}}</div><br>{{Audio}}<div class="es">{{Sentence}}</div>',
                "afmt": '{{FrontSide}}<hr id="answer"><div class="meaning">{{Meaning}}</div>'
                        '<div class="en">{{SentenceEnglish}}</div>{{Examples}}<div class="src">{{Source}}</div>'}],
    css=CSS)


def clip(i, l):
    """The audio for line i: a little before and after, never into a neighbouring line."""
    prev_end = lines[i - 1]["end"] if i else 0
    nxt = lines[i + 1]["start"] if i + 1 < len(lines) else l["end"] + 1
    s = max(l["start"] - 0.25, min(prev_end + 0.05, l["start"]), 0)
    e = min(l["end"] + 0.35, max(l["end"], nxt - 0.05))
    name = f"{a.code.lower()}_{l['start']:07.2f}".replace(".", "_") + ".mp3"
    path = os.path.join(media_dir, name)
    if not os.path.exists(path):
        cut_clip(a.media, s, e, path)
    return name, path


def hl_only(text, term):
    """Keep only the {highlights} that belong to this term, so a word card tests one word."""
    stop = {"el", "la", "los", "las", "que", "de", "a", "se", "lo", "un", "una"}
    tw = set(words(term)) - stop
    segs = re.findall(r"\{([^}]*)\}", text)
    keep = [g for g in segs if set(words(g)) & tw or " ".join(words(g)) in " ".join(words(term))]
    if not keep:
        return hl(text)
    return hl(re.sub(r"\{([^}]*)\}", lambda m: m.group(0) if m.group(1) in keep else m.group(1), text))


sent_deck = genanki.Deck(stable_id(f"{a.code}-sentences"), f"{a.parent}::{a.code}::Sentences")
word_deck = genanki.Deck(stable_id(f"{a.code}-words"), f"{a.parent}::{a.code}::Words")
used, sent_media, word_media, seen_lines, seen_terms, expected = [], [], [], set(), set(), {}

for i, l in enumerate(lines):
    name, path = clip(i, l)
    expected["media/" + name] = plain(l["es"])
    sent_media.append(path)
    stamp = f"{a.code} · {int(l['start'] // 60)}:{int(l['start'] % 60):02d}"
    key = " ".join(words(l["es"]))
    if a.only != "words" and key not in seen_lines:           # skip exact repeats like "¡No!"
        seen_lines.add(key)
        sent_deck.add_note(genanki.Note(model=sent_model, guid=genanki.guid_for(a.code, "sent", l["start"]),
                                        fields=[hl(l["es"]), hl(l.get("en", "")), f"[sound:{name}]", stamp], tags=[a.code, "sentence"]))
    for v in l.get("vocab", []):
        tid = slug(v["term"])
        if a.only == "sentences" or tid in seen_terms:
            continue
        seen_terms.add(tid)
        exs = ""
        for x in v.get("examples", []):
            if "note" in x:
                exs += f'<div class="note">{html.escape(x["note"])}</div>'
            else:
                exs += f'<div class="ex">{hl(x["es"])}<br><span class="exen">{hl(x["en"])}</span></div>'
        word_media.append(path)
        word_deck.add_note(genanki.Note(model=word_model, guid=genanki.guid_for(a.code, "word", v["term"]),
                                        fields=[html.escape(v["term"]), html.escape(v["meaning"]), hl_only(l["es"], v["term"]),
                                                hl(l.get("en", "")), f"[sound:{name}]", exs, stamp], tags=[a.code, "word"]))

write_expected(a.out, expected)
for deck, kind, files in ((sent_deck, "sentences", sent_media), (word_deck, "words", word_media)):
    if a.only and a.only != kind:
        continue
    pkg = genanki.Package(deck); pkg.media_files = list(dict.fromkeys(files))
    path = os.path.join(a.out, f"{a.code}_{kind}.apkg")
    pkg.write_to_file(path)
    print(path, len(deck.notes), "notes")
