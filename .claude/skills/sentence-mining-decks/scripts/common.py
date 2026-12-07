"""Shared helpers for the sentence-mining scripts: text, ids, Edge TTS audio, clip cutting."""
import asyncio
import hashlib
import html
import json
import os
import re
import subprocess
import unicodedata

# (term voice, example voice). Mexican first; Puerto Rican and US Spanish are the other Edge voices.
VOICES = {
    "mx": ("es-MX-DaliaNeural", "es-MX-JorgeNeural"),
    "pr": ("es-PR-KarinaNeural", "es-PR-VictorNeural"),
    "us": ("es-US-PalomaNeural", "es-US-AlonsoNeural"),
}


def strip_accents(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def slug(s, n=60):
    return re.sub(r"[^a-z0-9]+", "-", strip_accents(s.lower())).strip("-")[:n]


def words(s):
    return re.findall(r"[a-z0-9]+", strip_accents(s.lower()))


def stable_id(seed):
    """Deck / note-type ids that stay the same on every build, so re-importing updates instead of duplicating."""
    return int(hashlib.md5(seed.encode()).hexdigest()[:8], 16) | (1 << 30)


def plain(text):
    """Lesson text without the {orange} highlight braces."""
    return text.replace("{", "").replace("}", "").strip()


def hl(text):
    """{word} -> highlighted span; everything else escaped."""
    parts = re.split(r"(\{[^}]*\})", text)
    return "".join(f'<span class="hl">{html.escape(p[1:-1])}</span>' if p.startswith("{") else html.escape(p) for p in parts)


def strip_article(term):
    return re.sub(r"^(el|la|los|las|un|una)\s+", "", term.strip("¿?¡!"), flags=re.I)


def blank(term, example):
    """The example with the term replaced by ___ (None when the term is not in it as written)."""
    core = strip_article(term)
    m = re.search(re.escape(core), example, flags=re.I)
    return (example[:m.start()] + "___" + example[m.end():]) if m else None


def accepts_en(meaning):
    """Other English answers a typed answer may use: 'it's time to/for' -> both, parentheses optional,
    'out, get out, or outside' -> each part, and a leading 'the' / 'to' is optional."""
    base = re.sub(r"\s*\([^)]*\)", "", meaning).strip()
    alts = set()
    for part in re.split(r",\s*(?:or\s+)?|\s+or\s+|\s+/\s+", base):
        part = part.strip()
        if not part:
            continue
        m = re.search(r"(\S+/\S+)", part)
        if m:
            for w in m.group(1).split("/"):
                alts.add(part.replace(m.group(1), w))
        else:
            alts.add(part)
    for a in list(alts) + [base]:
        m = re.match(r"(the|to|a|an) (.+)", a)
        if m:
            alts.add(m.group(2))
    alts.discard(meaning.strip())
    return sorted(a for a in alts if a)[:10]


def clip_text(s, n):
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def make_audio(jobs, outdir, limit=3):
    """Edge TTS. jobs: (text, voice, rate, filename). Existing files are kept: delete one to remake it.
    Output is mono, 24 kHz, loudness-normalised mp3. Returns how many were made."""
    import edge_tts
    os.makedirs(outdir, exist_ok=True)
    todo = [j for j in jobs if not os.path.exists(os.path.join(outdir, j[3]))]

    async def run():
        sem = asyncio.Semaphore(limit)           # the sandbox proxy refuses too many connections at once

        async def one(text, voice, rate, name):
            async with sem:
                raw = os.path.join(outdir, name + ".raw.mp3")
                for attempt in range(4):
                    try:
                        await edge_tts.Communicate(text, voice, rate=rate).save(raw)
                        break
                    except Exception:
                        if attempt == 3:
                            raise
                        await asyncio.sleep(2 * (attempt + 1))
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                                "-ac", "1", "-ar", "24000", "-b:a", "56k", os.path.join(outdir, name)], check=True)
                os.remove(raw)
        await asyncio.gather(*(one(*j) for j in todo))
    asyncio.run(run())
    return len(todo)


def cut_clip(src, start, end, out):
    """Cut [start, end] seconds of audio from a video or audio file as a small mono mp3."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", src, "-vn",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d=0.03", "-ac", "1", "-ar", "44100", "-b:a", "96k", out],
                   check=True)


def write_expected(outdir, mapping):
    """expected.json maps each audio file (relative to outdir) to the text it should say; check_audio.py reads it."""
    path = os.path.join(outdir, "expected.json")
    cur = json.load(open(path, encoding="utf8")) if os.path.exists(path) else {}
    cur.update(mapping)
    json.dump(cur, open(path, "w", encoding="utf8"), ensure_ascii=False, indent=1)


def lesson_lines(lesson):
    """All lines of a lesson in time order. A lesson has either `lines` or `scenes[].lines`."""
    lines = list(lesson.get("lines", [])) + [l for s in lesson.get("scenes", []) for l in s.get("lines", [])]
    return sorted(lines, key=lambda l: l["start"])
