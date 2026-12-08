# Known words

A plain text file, `known-words.txt`, of words the user already knows or that already have a card. Used so new decks
do not give vocab cards or orange highlights to words they do not need.

**What it does and does not change.** A sentence containing known words still gets a sentence card: sentence mining
wants mostly familiar words with one or two new ones. Only the *vocab* (word cards, Flashlet cards) and the
*highlights* are filtered.

**Format.** One word or phrase per line. `#` starts a comment.

    domingo
    es hora de        # a phrase counts as one entry
    quisiera  # taquería.json

**Matching** ignores case, accents, punctuation, a leading *el/la/los/las/un/una*, and a plural *-s*, so
`Los domingos` matches `domingo`. It does **not** match conjugations (`llego` is not `llegar`) or irregular plurals
(`luces` is not `luz`). Put the forms the user knows in the file. Whole phrases only: `hora` does not match `es hora de`.

**Where the list comes from.** It is the user's own data, so it is kept out of the repo.
1. Ask for it at the start. If they have the file from last time, they upload it.
2. They can say words are known ("I know domingo, sin, and the days of the week"): `known_words.py add KNOWN.txt WORD ...`.
3. After every build, `known_words.py add KNOWN.txt --from LESSON.json` (or a word list `.py`) records what was just
   taught, so the next deck does not repeat it. Send the updated file back with the decks.
4. Not built yet: reading which words are learned out of a Flashi export (`.apkg`). It would need the user to
   export from Flashi, and the mature-card test has not been written. Offer it if the user wants it.

**Using it.**
- While picking vocab: `known_words.py check KNOWN.txt lesson.json` lists vocab and highlights already known (exit 1 if any).
- Building: add `--known KNOWN.txt` to `build_sentence_decks.py` or `build_lesson_flashlet.py`. They stop and list the
  known words. With `--skip-known` they drop those cards and unhighlight those words instead.
- A word list the user explicitly asked for is never dropped silently. Run `check` and tell the user which of their
  terms were already known; keep them unless they say to remove them.
