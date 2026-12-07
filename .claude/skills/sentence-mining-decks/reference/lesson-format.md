# Lesson format

A lesson is one JSON file: the lines of a video, audio file or conversation with their times, translations and the
words being taught. `draft_lesson.py` writes the skeleton; the sentence and Flashlet builders read it.
A working example is `examples/mini/mini-lesson.json`.

```json
{
  "title": "Taquería (practice)",
  "source": "mini.mp3",
  "lines": [
    {
      "start": 0.6, "end": 5.3,
      "es": "Buenas tardes, {quisiera} dos tacos de pastor, por favor.",
      "en": "Good afternoon, {I'd like} two al pastor tacos, please.",
      "vocab": [
        {
          "term": "quisiera",
          "meaning": "I would like",
          "examples": [
            { "es": "{Quisiera} un café, por favor.", "en": "{I'd like} a coffee, please." },
            { "note": "More polite than \"quiero\" (I want)." }
          ]
        }
      ]
    }
  ]
}
```

A lesson may use `"lines": [...]` or `"scenes": [{"start", "end", "lines": [...]}]` (the video walkthrough
pipeline uses scenes). Builders read both. `check: true` on a line means "not listened to yet": remove it once you have.

## Fields

- `start`, `end`: seconds in the media. Whisper's `end` is often a little early, and the builders add 0.25 s before and
  0.35 s after (never into a neighbouring line). If a clip's last word is cut, raise `end` here.
- `es`: exactly what is said, with correct spelling and punctuation. Fix Whisper's mishearings (names especially).
- `en`: a natural translation, not word for word. Required for the sentence and word decks.
- `{braces}` mark the words being taught, in both `es` and `en`. They show orange on the cards. Highlight the
  words that carry the lesson, not every word.
- `vocab[]`: one entry per word or phrase worth a card.
  - `term`: as you would look it up or say it: with the article for nouns (`la mañana`), the infinitive for a verb
    form only if the line's form is a plain conjugation of it; keep a phrase together (`es hora de`).
  - `meaning`: short. Alternatives go with `/` or `or` ("it's time to/for", "wow / well / hey"). Anything in
    parentheses is optional when typing in Flashlet ("cover (command, plural)").
  - `examples[]`: at most two. `{es, en}` is a new example sentence (write your own, never reuse a line from the
    show). `{note}` is a grammar or usage note (one sentence). Notes about regional usage must be hedged unless you
    are sure.

## Authoring rules

- The user's own list of unknown words comes first. Then add words needed to follow the plot, preferring ones
  that will be used again. Do not quietly pad the deck: extra words go in a separate "More" deck or are offered.
- A word that appears in several lines gets one card (the first line it appears in).
- Never include copyrighted dialogue in anything that gets committed. A lesson of a show is working material in the
  scratchpad, and the finished decks are sent to the user as files.
