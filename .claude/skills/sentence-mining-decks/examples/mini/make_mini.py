"""Make the synthetic practice lesson: six original sentences spoken by Edge TTS, one after another, with the
exact timings written into mini-lesson.json. Run it from the skill folder:  python examples/mini/make_mini.py
(mini.mp3 and mini-lesson.json are already here; this only shows how they were made.)"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
from common import VOICES, make_audio

LINES = [
    ("Buenas tardes, {quisiera} dos tacos de pastor, por favor.", "Good afternoon, I'd like two al pastor tacos, please.",
     [{"term": "quisiera", "meaning": "I would like", "examples": [{"es": "{Quisiera} un café, por favor.", "en": "{I'd like} a coffee, please."},
                                                                    {"note": "More polite than \"quiero\" (I want)."}]}]),
    ("¿Los quiere {con todo}?", "Do you want them with everything?",
     [{"term": "con todo", "meaning": "with everything", "examples": [{"note": "At a taquería it means with all the toppings."}]}]),
    ("Sí, con cebolla y cilantro, pero {sin} piña.", "Yes, with onion and cilantro, but no pineapple.",
     [{"term": "sin", "meaning": "without", "examples": [{"es": "Un café {sin} azúcar.", "en": "A coffee {without} sugar."}]}]),
    ("¿{Algo de tomar}?", "Anything to drink?",
     [{"term": "algo de tomar", "meaning": "something to drink", "examples": [{"es": "¿Quieres {algo de tomar}?", "en": "Do you want {something to drink}?"}]}]),
    ("Una {horchata} grande, por favor.", "A large horchata, please.",
     [{"term": "la horchata", "meaning": "horchata (a sweet rice drink)", "examples": [{"note": "Served cold, with cinnamon."}]}]),
    ("Son noventa y cinco pesos.", "That's ninety-five pesos.", []),
]
here = os.path.dirname(os.path.abspath(__file__))
work = os.path.join(here, "_work"); os.makedirs(work, exist_ok=True)
make_audio([(t.replace("{", "").replace("}", ""), VOICES["mx"][i % 2], "+0%", f"l{i}.mp3") for i, (t, _, _) in enumerate(LINES)], work)
dur = lambda p: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
t, lesson, parts = 0.6, [], []
for i, (es, en, vocab) in enumerate(LINES):
    d = dur(os.path.join(work, f"l{i}.mp3"))
    lesson.append({"start": round(t, 2), "end": round(t + d, 2), "es": es, "en": en, "vocab": vocab})
    t += d + 0.9
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(work, f"l{i}.mp3"), "-ar", "24000", "-ac", "1", os.path.join(work, f"l{i}.wav")], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.9", os.path.join(work, "gap.wav")], check=True)
with open(os.path.join(work, "list.txt"), "w") as f:
    f.write(f"file '{os.path.join(work, 'gap.wav')}'\n")
    for i in range(len(LINES)):
        f.write(f"file '{os.path.join(work, f'l{i}.wav')}'\nfile '{os.path.join(work, 'gap.wav')}'\n")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "list.txt"), "-b:a", "64k", os.path.join(here, "mini.mp3")], check=True)
json.dump({"title": "Taquería (practice)", "source": "mini.mp3", "lines": lesson}, open(os.path.join(here, "mini-lesson.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("wrote mini.mp3 and mini-lesson.json,", round(t, 1), "s")
