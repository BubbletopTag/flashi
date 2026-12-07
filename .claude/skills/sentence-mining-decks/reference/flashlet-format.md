# Flashlet deck format (what the app enforces)

Read from `public/flashlet/index.html` in the flashi repo. The in-app guide is "Deck format guide" in the import menu.

**Package:** a `.flashlet.zip` holding exactly one `<name>.flashlet.json` and the audio files it points to (`audio/x.mp3`).
Deflate or store both work. A zip may hold a **pack**: `{"flashlet": 1, "title": "Pack name", "decks": [ ... ]}`
(up to 50 decks; each inherits the pack title as its `group` unless it sets its own). Decks with the same `group`
list together under one expandable row.

**Deck:** `flashlet: 1`; `title` (required, 100 chars); `cards` (required, **2 to 1000**); `id` (lowercase letters,
digits, hyphens, 2-64, must not start with `flashlet-`; made from the title if left out); `description` (500);
`group` (100); `author` (100); `version` (20); `answerWith` (`"term"` or `"definition"`: which side Learn and Test
ask you to answer with by default); `labels` `{term, definition}` (30 each); `languages` `{term, definition}`
(`"es"`, `"en"`: so screen readers pronounce them). The deck JSON may not exceed **200 KB**. An import file may not
exceed 30 MB.

**Card:** `term` (required, 300 chars), `definition` (required, 500), `id` (letters, digits, `-`, `_`; unique in the
deck; progress is saved against it, so keep ids stable), `accept` (up to 10 other correct answers when typing the
definition), `acceptTerm` (up to 10 other correct answers when typing the term), `hint` (200, revealed before
answering), `note` (300, shown after the answer), `audio` (path inside the zip: mp3, m4a, aac, wav, ogg or opus; **180 KB
per clip**). A card with audio gets a play button and listening questions in Learn.

**Behaviour worth knowing**
- Re-importing a file whose deck `id` already exists updates that deck and keeps progress.
- Typed answers ignore accents and case, and tolerate small typos. Dictation therefore works.
- "Import" is the round + button on the library. With no decks of your own it also shows an "Import file" button;
  with decks only the + button remains, and it opens a menu (Import file, Paste cards, Deck format guide).
- Flashcards showed "Card 1 of 20 (today's limit)" for a fresh deck.
- For learners who recognize words but cannot produce them, set `answerWith: "term"` so the quiz asks for the Spanish.

The builders here already respect all of these limits and stop with a message when one is exceeded.
