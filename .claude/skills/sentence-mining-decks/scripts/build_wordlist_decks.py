"""Word-list decks with audio, from one Python file: Flashi (.apkg, both directions) and Flashlet (.flashlet.zip).

    build_wordlist_decks.py WORDLIST.py OUT_DIR

WORDLIST.py (see ../examples/wordlist_jobs_mx.py) defines:
    NAME      file name stem, e.g. "Job_Spanish_MX"
    TITLE     the Flashlet pack title, e.g. "Job Spanish (Mexico)"
    PARENT    Flashi parent deck, e.g. "Spanish::Jobs (Mexico)"
    DIALECT   "mx" | "pr" | "us"        (or VOICE_TERM and VOICE_EX to name two Edge voices)
    GROUPS    [(key, "Deck title", ROWS[, "Flashlet description"]), ...]   e.g. a Core deck and a More deck
  ROWS are tuples:
    (term, meaning, other_English_answers, example, example_in_English, note, hint_override[, other_Spanish_answers])
  hint_override "" means: the example with the term blanked out. other_Spanish_answers are extra Spanish answers
  that count in Flashlet (the term without its el/la is always accepted).
Optional, to keep an earlier build's ids so re-importing updates the same cards:
    FILE_PREFIX, GUID_NS (tuple), MODEL_SEED, MODEL_NAME, DECK_ID_FMT ("x-{key}"), FLASHLET_ID_FMT ("x-{key}")

Flashi gets two cards per term (Spanish -> English, and English -> Spanish "say it"); Flashlet quizzes you on
producing the Spanish by default. Audio: the term (first voice) and the example (second voice), via Edge TTS.
"""
import html
import importlib.util
import json
import os
import re
import sys
import zipfile

import genanki

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import VOICES, blank, clip_text, make_audio, slug, stable_id, strip_article, write_expected

spec = importlib.util.spec_from_file_location("wordlist", sys.argv[1])
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
out = sys.argv[2]
media = os.path.join(out, "media"); os.makedirs(media, exist_ok=True)

NAME, TITLE, PARENT = W.NAME, W.TITLE, W.PARENT
voice_term = getattr(W, "VOICE_TERM", None) or VOICES[W.DIALECT][0]
voice_ex = getattr(W, "VOICE_EX", None) or VOICES[W.DIALECT][1]
prefix = getattr(W, "FILE_PREFIX", slug(NAME))
guid_ns = tuple(getattr(W, "GUID_NS", (NAME,)))
deck_id_fmt = getattr(W, "DECK_ID_FMT", NAME + "-{key}")
flashlet_id_fmt = getattr(W, "FLASHLET_ID_FMT", slug(NAME) + "-{key}")

ROWS = []
for group in W.GROUPS:
    key, title, rows = group[0], group[1], group[2]
    for row in rows:
        term, en, accept, ex, exen, note, hint, *more = row
        alts = list(dict.fromkeys([strip_article(term)] + (more[0] if more else [])))
        ROWS.append(dict(group=key, id=slug(term), term=term, en=en, accept=accept, alts=[x for x in alts if x.lower() != term.lower()],
                         ex=ex, exen=exen, note=note, hint=hint or blank(term, ex) or ex))
ids = [r["id"] for r in ROWS]
assert len(set(ids)) == len(ids), "duplicate terms: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1}))

# ------------------------------------------------------------------ audio
jobs = []
for r in ROWS:
    jobs += [(r["term"], voice_term, "-10%", f"{prefix}-{r['id']}.mp3"), (r["ex"], voice_ex, "-5%", f"{prefix}-{r['id']}-ex.mp3")]
made = make_audio(jobs, media)
write_expected(out, {"media/" + j[3]: j[0] for j in jobs})
print(f"{len(ROWS)} cards, {len(jobs)} audio clips ({made} new)")

# ------------------------------------------------------------------ Flashi / Anki
CSS = """
.card { font-family: -apple-system, system-ui, sans-serif; text-align: center; font-size: 22px; color: #1b1b1b; background: #fff; padding: 10px; line-height: 1.4; }
.nightMode .card, .card.nightMode { color: #eee; background: #1e1e1e; }
.es { font-size: 36px; font-weight: 700; margin-top: 8px; }
.en { font-size: 30px; font-weight: 700; margin-top: 8px; }
.big { font-size: 38px; }
.say { font-size: 14px; color: #888; margin-top: 10px; text-transform: uppercase; letter-spacing: .08em; }
.ex { font-size: 20px; margin-top: 16px; }
.exen { font-style: italic; color: #777; font-size: 18px; }
.note { font-size: 16px; color: #777; margin-top: 12px; }
hr#answer { margin: 16px 0; }
"""
BACK = '<div class="ex">{{Example}}{{ExampleAudio}}<br><span class="exen">{{ExampleEnglish}}</span></div><div class="note">{{Note}}</div>'
model = genanki.Model(
    stable_id(getattr(W, "MODEL_SEED", "flashi-wordlist-v1")), getattr(W, "MODEL_NAME", "Word List (audio, both ways)"),
    fields=[{"name": n} for n in ("Spanish", "English", "Audio", "Example", "ExampleEnglish", "ExampleAudio", "Note")],
    templates=[
        {"name": "Spanish → English", "qfmt": '<div class="es">{{Spanish}}</div>{{Audio}}',
         "afmt": '{{FrontSide}}<hr id="answer"><div class="en">{{English}}</div>' + BACK},
        {"name": "English → Spanish", "qfmt": '<div class="en big">{{English}}</div><div class="say">Say it in Spanish</div>',
         "afmt": '<div class="en">{{English}}</div><hr id="answer"><div class="es">{{Spanish}}</div>{{Audio}}' + BACK},
    ], css=CSS)
decks = {g[0]: genanki.Deck(stable_id(deck_id_fmt.format(key=g[0])), f"{PARENT}::{g[1]}") for g in W.GROUPS}
files = []
for r in ROWS:
    a, e = f"{prefix}-{r['id']}.mp3", f"{prefix}-{r['id']}-ex.mp3"
    files += [os.path.join(media, a), os.path.join(media, e)]
    decks[r["group"]].add_note(genanki.Note(
        model=model, guid=genanki.guid_for(*guid_ns, r["id"]),
        fields=[html.escape(r["term"]), html.escape(r["en"]), f"[sound:{a}]", html.escape(r["ex"]), html.escape(r["exen"]),
                f"[sound:{e}]", html.escape(r["note"])], tags=[slug(NAME), r["group"]]))
pkg = genanki.Package(list(decks.values())); pkg.media_files = files
pkg.write_to_file(os.path.join(out, NAME + ".apkg"))
print("Flashi:", {k: len(d.notes) for k, d in decks.items()}, "notes (2 cards each) ->", NAME + ".apkg")

# ------------------------------------------------------------------ Flashlet
fl_decks = []
for group in W.GROUPS:
    key, title = group[0], group[1]
    cards = []
    for r in (x for x in ROWS if x["group"] == key):
        note = f"{r['ex']} = {r['exen']}" + (f" · {r['note']}" if r["note"] else "")
        cards.append({"id": r["id"], "term": r["term"], "definition": r["en"], "accept": r["accept"][:10], "acceptTerm": r["alts"][:10],
                      "hint": clip_text(r["hint"], 200), "note": clip_text(note, 300), "audio": f"audio/{r['id']}.mp3"})
    if len(cards) < 2:
        sys.exit(f"Flashlet needs at least 2 cards per deck; {title!r} has {len(cards)}.")
    fl_decks.append({"id": flashlet_id_fmt.format(key=key), "title": title, "description": group[3] if len(group) > 3 else title,
                     "languages": {"term": "es", "definition": "en"}, "answerWith": "term", "cards": cards})
pack = {"flashlet": 1, "title": TITLE, "decks": fl_decks}
if len(json.dumps(pack).encode()) > 200 * 1024 * len(fl_decks):
    sys.exit("Deck JSON too large for Flashlet.")
with zipfile.ZipFile(os.path.join(out, NAME + ".flashlet.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(f"{slug(NAME)}.flashlet.json", json.dumps(pack, ensure_ascii=False, indent=1))
    for r in ROWS:
        z.write(os.path.join(media, f"{prefix}-{r['id']}.mp3"), f"audio/{r['id']}.mp3", compress_type=zipfile.ZIP_STORED)
print("Flashlet:", [len(d["cards"]) for d in fl_decks], "cards ->", NAME + ".flashlet.zip")
