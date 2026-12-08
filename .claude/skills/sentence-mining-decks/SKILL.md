---
name: sentence-mining-decks
description: Build Spanish sentence-mining and vocabulary flashcard decks with audio, as Flashi/Anki .apkg files and Flashlet .flashlet.zip packs. Use when the user wants a deck from a video, episode, clip, conversation or chat screenshot ("sentence mine this", "every sentence in this episode", "the words I don't know"), a themed word list (job terms, restaurant phrases, sub-shop words), or says Flashi deck, Flashlet deck, Anki deck or audio flashcards. Covers transcribing, drafting and filling in a lesson, cutting clips, Edge TTS in Mexican or Puerto Rican Spanish, building both decks, and checking them in the real apps.
---

# Sentence-mining decks

Turns something the user is learning from into decks they can grind on their phone:

| Source | What you build | Files |
|---|---|---|
| A video or audio the user owns (episode, clip, lesson) | A **sentence deck** (every line: audio + Spanish, English on the back), a **word deck** (each word in its line, with audio), and a **Flashlet words deck** | `CODE_sentences.apkg`, `CODE_words.apkg`, `CODE_words.flashlet.zip` |
| A chat, screenshot or the user's list of words | A **word-list deck**, both directions, audio on every word and its example | `NAME.apkg`, `NAME.flashlet.zip` |
| A theme ("job terms", "restaurant phrases") | The same word-list deck, with your own rows and examples | same |

Scripts are in `scripts/`; formats and hard-won details are in `reference/`. `$SK` below is this skill's folder
(`.claude/skills/sentence-mining-decks` in the flashi repo, or `~/.claude/skills/sentence-mining-decks`).

## Ground rules

- **Mexican Spanish by default** (the user is applying to Fiesta). Puerto Rican is the second dialect. Use one
  dialect per deck and rebuild the words, not just the voice: see `reference/voices-and-dialects.md`.
- **Copyright.** Media, transcripts and lessons of someone else's show stay in the scratchpad. Never commit them, and
  never put show dialogue in the flashi repo or in this skill. Decks are sent to the user as files. The example in
  `examples/mini/` is synthetic and safe.
- **Their words first.** If the user gives words they do not know, those are the vocab. Do not regenerate picks they
  already accepted. Offer extras as a separate "More" deck instead of padding.
- **Skip words they already know.** Keep the user's `known-words.txt` (their own data: out of the repo; ask for last
  time's file at the start, and send the updated one back with the decks). Do not pick or highlight those words, and
  let the builders enforce it with `--known`. Sentences containing known words still get cards. When the user lists
  the words they do not know, that list already does most of this; the file mainly guards the words you pick yourself.
  See `reference/known-words.md`.
- **Production, not just recognition.** Word-list decks have both directions, and Flashlet is set to quiz the Spanish
  (`answerWith: "term"`). The user can dictate Spanish answers with their phone's Spanish keyboard.
- **Say what was and was not checked.** The decks are checked in the real apps on a phone-sized browser and with
  Whisper, never on a real iPhone. Hedge usage notes about regional Spanish and name the ones to have a native check.
- **Keep files small.** The user has limited mobile data. Report file sizes. Uploads into Claude Code are limited to
  about 30 MB, so ask for audio-only or compressed files: `ffmpeg -i in.mp4 -vn -ac 1 -b:a 48k audio.mp3`.
- Session files vanish when the session ends: always send the finished decks with SendUserFile and say so.

## Set up (once per session)

```sh
uv venv -p 3.11 .venv-decks && uv pip install --python .venv-decks/bin/python faster-whisper genanki edge-tts num2words
# in the cloud sandbox, let edge-tts trust the proxy (otherwise CERTIFICATE_VERIFY_FAILED):
cat /root/.ccr/ca-bundle.crt >> "$(.venv-decks/bin/python -c 'import certifi; print(certifi.where())')"
```
ffmpeg is needed. The first Whisper run downloads `large-v3-turbo` (a couple of minutes). Run everything as
`.venv-decks/bin/python $SK/scripts/<script>.py`. Work in a scratch folder, not in the repo.

## A. From a video or audio file

1. **Transcribe, twice.** Music and sound effects make Whisper skip quiet speech, and the second pass finds it.
   ```sh
   transcribe.py MEDIA pass1.json --prompt "Names Whisper misspells"        # voice filter on: clean
   transcribe.py MEDIA pass2.json --no-vad                                  # catches lines under music, can invent text
   ```
   Add `--multilingual` for a teacher who switches between English and Spanish. About 7 s of CPU per 25 s of audio.
2. **Draft the lesson.** `draft_lesson.py draft.json pass1.json pass2.json --title "..." --source MEDIA` keeps pass 1,
   adds only the lines pass 2 found, splits long segments, and flags lines that look invented with `"check": true`.
3. **Fill it in. This is the real work.** Open the draft and, line by line: fix Whisper's mishearings (names
   especially; listen to flagged lines by cutting them out with `ffmpeg -ss S -to E -i MEDIA -vn x.mp3`), add a natural
   `en`, mark the taught words with `{braces}`, and add `vocab` with meanings, one or two examples (your own
   sentences) and notes. Remove each `check` flag once the line is confirmed. Format: `reference/lesson-format.md`.
   If the user has not said which words they do not know, ask for them or pick the words needed to follow the story.
   When done, `known_words.py check KNOWN.txt LESSON.json` lists vocab and highlights they already know.
4. **Build the Flashi decks.**
   `build_sentence_decks.py LESSON.json MEDIA OUT CODE [--parent Spanish] [--known KNOWN.txt]` makes
   `CODE_sentences.apkg` and `CODE_words.apkg`. It refuses a lesson with empty English, and one that teaches known words
   unless you add `--skip-known`.
5. **Build the Flashlet words deck.**
   `build_lesson_flashlet.py LESSON.json OUT/CODE_words.flashlet.zip CODE --title "..." [--dialect mx|pr|us] [--known KNOWN.txt]`.
6. **Verify** (below), then **deliver**.

## B. From a word list (chat, screenshot, theme)

1. Copy `examples/wordlist_jobs_mx.py`, set `NAME`, `TITLE`, `PARENT`, `DIALECT` and write the rows. Each row is a
   term, its meaning, other English answers that count, a **new** example sentence with its English, a short note, and
   optionally other Spanish answers that count. For a chat, use the user's own line as the example and blank the word
   in the hint. Put the terms the user asked for in one deck and any extras in a second "More" deck.
2. `build_wordlist_decks.py WORDLIST.py OUT` makes `NAME.apkg` (two cards per term) and `NAME.flashlet.zip`.
3. Verify, then deliver. For a dialect variant, copy the list and change `DIALECT` and the words that differ.
   Words the user asked for are never dropped silently: run `known_words.py check KNOWN.txt WORDLIST.py` and mention
   any that were already known.

## Verify before sending

1. `check_audio.py OUT [OUT/CODE_term_audio ...]` has Whisper listen to every clip against `expected.json`. Exact
   matches are the norm. Read low scores with care: a short shout ("¡Calamardo!"), a loanword ("sub" heard as
   "soup") or a number written as digits scores low on a good clip. A clip that starts or ends mid-word is a real
   fault: fix `start` or `end` in the lesson and rebuild.
2. Import into the real apps and look at the result. Serve them from the flashi repo root, then run the smoke test:
   ```sh
   npm run build && python3 -m http.server 4177 --directory . &         # Flashi at /dist-pwa/
   python3 -m http.server 4174 --directory public/flashlet &            # Flashlet at /
   node $SK/scripts/smoke_import.cjs --apkg A.apkg --zip B.flashlet.zip --shots OUT
   ```
   It prints the decks and card counts that arrived and exits 1 on an import error. Open the screenshots; for a first
   deck of a new kind, also study one card in each app.
3. Skim the notes you wrote for claims you cannot back up. Remove or hedge them.

## Deliver

Record what was taught (`known_words.py add KNOWN.txt --from LESSON.json`), then SendUserFile the `.apkg`, the
`.flashlet.zip` and the updated `known-words.txt` (not the media folder). Then tell the user, briefly: what each file
contains (counts), how the cards work (front/back, both directions, audio), anything added beyond what they asked for,
what you checked and what you could not, the notes to have a native speaker confirm, and file sizes. Mention that
Flashi shows 20 new cards a day (Deck options, "New cards/day") when the deck is large.

## Gotchas

- `make_audio` keeps existing mp3s: delete a clip (or the folder) to remake it after changing a voice or word.
- Re-importing: Flashi matches notes by GUID and Flashlet by deck `id` and card `id`. Rebuild with the same code and
  ids to update in place; change them and the user gets duplicates.
- Flashlet needs 2 to 1000 cards per deck, deck JSON under 200 KB, clips under 180 KB. The builders stop with a
  message. In Flashlet the + button opens the import menu; the "Import file" button only shows on an empty library.
- Whisper without the voice filter can repeat a phrase many times over music; `draft_lesson.py` keeps one and flags it.
- Whisper's segment ends are often early; clips get 0.35 s of padding. A chopped last word means the lesson `end` is short.
- For a lesson that also needs a video walkthrough with narration, the separate walkthrough pipeline is a different tool;
  these decks only need the lesson file.
