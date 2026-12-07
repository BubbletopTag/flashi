# Voices, dialects and audio

**Default dialect: Mexican Spanish** (the user is applying to Fiesta). Puerto Rican is the second dialect (the user has asked for it too).
Ask only when it is unclear. Never mix dialects inside one deck.

| Dialect | `--dialect` / `DIALECT` | Edge voices (term, example) |
|---|---|---|
| Mexico | `mx` | `es-MX-DaliaNeural`, `es-MX-JorgeNeural` |
| Puerto Rico | `pr` | `es-PR-KarinaNeural`, `es-PR-VictorNeural` |
| US Spanish | `us` | `es-US-PalomaNeural`, `es-US-AlonsoNeural` |

Edge lists only these Spanish voices for those three countries. Terms are read at `-10%` speed, example sentences at `-5%`.
Clips are normalised to -16 LUFS, mono, 24 kHz, 56 kbps mp3 (about 5 KB per second).

**Vocabulary differs by dialect, so rebuild the list rather than only changing the voice.** Examples already worked out:

| English | Mexico | Puerto Rico |
|---|---|---|
| part-time | *medio tiempo* (also *tiempo parcial*) | *tiempo parcial* |
| dishwasher (person) | *el lavaplatos*, also *lavatrastes* | *el lavaplatos* |
| the dishes | *los trastes* | *los platos* |
| shift (morning / afternoon / night) | *turno matutino / vespertino / nocturno* | *turno de la mañana / tarde / noche* |
| job application | *la solicitud (de empleo)* | *la solicitud*, often *la aplicación* |
| waiter, bagger | *mesero*, *empacador* | |

Usage notes in cards come from general knowledge, not a native speaker. Hedge anything regional ("often", "also") and
tell the user which notes to have a Spanish speaker confirm.

**Edge TTS in the cloud sandbox.** The HTTPS proxy re-signs traffic, so `edge-tts` fails with
`CERTIFICATE_VERIFY_FAILED` until the proxy's CA is added to the bundle its Python uses. Once per virtual environment:

```sh
cat /root/.ccr/ca-bundle.crt >> "$(.venv-decks/bin/python -c 'import certifi; print(certifi.where())')"
```

Run at most 3 downloads at once (`make_audio` does); more are refused. `make_audio` keeps existing files, so to change
a voice or a word, delete that mp3 (or the whole media folder) and rebuild.

**Whisper reading spoken audio back** (used by `check_audio.py`): it writes numbers as digits (handled with `num2words`),
reads loanwords its own way ("sub" as "soup", "hummus" as "un mus"), and scores short shouts badly even when the
clip is fine. Judge those by listening or by transcribing a wider window around the clip, not by the score alone.

**Chatterbox** (a more natural voice, slow on CPU) was used for long video narration, not for these decks. If it is
ever used for words, trim its trailing breath after the last word and have Whisper check each take.
