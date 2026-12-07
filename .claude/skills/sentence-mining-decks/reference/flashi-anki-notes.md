# Flashi / Anki deck notes

Flashi imports Anki `.apkg` files, including audio (`[sound:file.mp3]` becomes a play button). The builders use
`genanki` (pip) and write one `.apkg` per deck type.

**Note types** (each has a fixed id seed, so rebuilding keeps the same note type):
- *Episode Sentence (audio)*: front = audio + the Spanish line (taught words in orange); back = English + a time stamp.
- *Episode Word (audio)*: front = the word, the line it came from and that line's audio; back = meaning, the line in
  English, examples and notes. Highlights show only the tested word.
- *Word List (audio, both ways)*: two cards per term. Spanish -> English (term + its audio), and English -> Spanish
  with a "say it in Spanish" prompt. The back has an example sentence with its own audio and a note.

**Stable ids matter.** Deck ids, note-type ids and note GUIDs come from fixed seeds (`stable_id`, `genanki.guid_for`).
Rebuilding and re-importing updates cards in place and keeps review history. Changing a seed, a deck name or a term
creates duplicates. If a word list is rebuilt, keep its `GUID_NS`, `MODEL_SEED` and `DECK_ID_FMT`.

**Deck names** use `::` for nesting: `Spanish::Jobs (Mexico)::Core`. Parent decks appear automatically.

**Defaults to mention to the user:** Flashi shows 20 new cards a day per deck; raise "new cards/day" in the deck
options to grind a whole sentence deck. Sentence-deck clips are 96 kbps mono, about 12 KB per second, so a deck covering 5 minutes of speech is about 4 MB.

**Importing in Flashi for testing:** the page has a file input `#import-file`. `scripts/smoke_import.cjs` uses it.
