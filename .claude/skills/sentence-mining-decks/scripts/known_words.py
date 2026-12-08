"""Keep a list of words the user already knows, and use it to avoid teaching them again.

    known_words.py check KNOWN.txt SOURCE        # list what in SOURCE is already known
    known_words.py add KNOWN.txt [WORD ...] [--from SOURCE]
    known_words.py show KNOWN.txt

SOURCE is a lesson (.json) or a word list (.py). KNOWN.txt is plain text, one word or phrase per line, '#' for
comments. Words match ignoring case, accents, a leading el/la/los/las and a plural -s ("los domingos" = domingo).
Conjugated forms are not matched to their infinitive: put the forms the user knows in the file.
`add` skips words already listed. See reference/known-words.md.
"""
import importlib.util
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import lesson_lines, load_known, term_key, words


def source_terms(path):
    """(vocab terms, highlighted words that are not vocab) of a lesson or word list."""
    if path.endswith(".py"):
        spec = importlib.util.spec_from_file_location("wordlist", path)
        W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
        return [row[0] for g in W.GROUPS for row in g[2]], []
    lines = lesson_lines(json.load(open(path, encoding="utf8")))
    vocab = [v["term"] for l in lines for v in l.get("vocab", [])]
    marked = [h for l in lines for h in re.findall(r"\{([^}]*)\}", l["es"])]
    return vocab, [h for h in marked if not any(set(words(h)) & set(words(t)) for t in vocab)]


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("check", "add", "show"):
        sys.exit(__doc__)
    cmd, path = sys.argv[1], sys.argv[2]
    if cmd == "show":
        print(open(path, encoding="utf8").read() if os.path.exists(path) else "(no file yet)")
    elif cmd == "check":
        known = load_known(path) if os.path.exists(path) else set()
        vocab, other = source_terms(sys.argv[3])
        hit = [t for t in vocab if term_key(t) in known]
        hl = [h for h in other if term_key(h) in known]
        print(f"{len(known)} known words. Of {len(vocab)} vocab terms, {len(hit)} are already known" + (": " + ", ".join(hit) if hit else "."))
        if hl:
            print(f"Highlighted but not vocab, and already known: {', '.join(hl)}")
        sys.exit(1 if hit or hl else 0)
    else:
        args = sys.argv[3:]
        new, src = [], ""
        if "--from" in args:
            i = args.index("--from"); src = args[i + 1]; args = args[:i] + args[i + 2:]
            new += source_terms(src)[0]
        new += args
        have = load_known(path) if os.path.exists(path) else set()
        add = []
        for t in new:
            if term_key(t) and term_key(t) not in have:
                have.add(term_key(t)); add.append(t)
        if not os.path.exists(path):
            open(path, "w", encoding="utf8").write("# Words already known or already in a deck. One per line; # starts a comment.\n")
        with open(path, "a", encoding="utf8") as f:
            for t in add:
                f.write(t + (f"  # {os.path.basename(src)}" if src else "") + "\n")
        print(f"added {len(add)} new words to {path} ({len(new) - len(add)} were already there)")


main()
