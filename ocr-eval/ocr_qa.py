"""Ask the textbook questions against each OCR method's text of the answer page.

python3 -I ocr_qa.py METHOD [METHOD ...]
The answering model is fixed (OSII's chat model, gemma4:26b with thinking off), so only the OCR differs.
"""
import json, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLLAMA = "http://127.0.0.1:11434"
MODEL = "gemma4:26b"

# (id, page, question, accepted patterns; tuple = all parts required)
QUESTIONS = [
    ("silb-sobral", "silb-115", "What deflection of starlight at the edge of the sun does Einstein's formula predict, and what value did the 1919 Sobral eclipse expedition measure?", [("1.75", "1.98")]),
    ("silb-sobral-date", "silb-115", "On what date was the Sobral eclipse expedition, and what probable error was given for its result?", [("may 29", "six"), ("may 29", "6")]),
    ("silb-mercury", "silb-112", "What advance of Mercury's perihelion per century does Einstein's formula give, and what rival explanation does the author mention?", [("43", "seeliger"), ("43", "zodiacal")]),
    ("chute-fusion", "chute-298", "What is the heat of fusion of ice, and in the book's example how many grams of ice are placed in how many grams of water at what temperature?", [("80", "200", "500", "60")]),
    ("twiss-sound", "twiss-362", "According to the summary, what is the velocity of sound in air at 0 degrees C?", ["331.7"]),
    ("kaye-copper", "laby-33", "What density does the table give for copper, and for gold?", [("8.93", "19.32")]),
    ("kaye-iron-lead", "laby-33", "What densities does the table give for pure iron and for lead?", [("7.86", "11.37")]),
    ("kaye-light", "laby-82", "What mean value for the velocity of light in vacuo do the tables give, in miles per second, and what did Fizeau measure and when?", [("186,326", "3.153", "1849"), ("186326", "3.153", "1849"), ("186 326", "3.153", "1849")]),
    ("friz-water", "friz-32", "What weight of a cubic foot of water does the author use for calculations, and what is the stated maximum?", [("62.5", "62.4")]),
    ("godf-base", "godf-63", "What rule does the author give for the minimum plate thickness of cast-iron bases and of steel bases, relative to the clear distance between webs?", [("one-fourth", "one-eighth"), ("1/4", "1/8"), ("one fourth", "one eighth"), ("quarter", "eighth")]),
    ("godf-unit", "godf-63", "What upward unit pressure and what units on steel and cast iron does the author assume when finding the plate thickness?", [("250", "12000", "3000"), ("250", "12,000", "3,000")]),
    ("godf-bend", "godf-75", "In Case 27, what force x results on the two angles, and how many rivets would that require?", [("43,000", "six or seven"), ("43000", "six or seven"), ("43,000", "6 or 7"), ("43,000", "6-7")]),
    ("hopk-table", "hopk-28", "What efficiency did the table show for the machine, and how much power was needed to drive it on open circuit at 720 revolutions?", [("90", "0.28")]),
    ("mole-pump", "mole-297", "For pumping engines, how much power beyond the theoretical does the pocket-book say to add for friction and for contingencies, and what total extra?", [("20", "70", "80")]),
    ("peck-barometer", "peck-119", "At sea level, how high is the barometer's mercury column in inches and in feet, and what atmospheric pressure per square inch does the book give?", [("30", "2½", "15"), ("30", "2.5", "15"), ("30", "2 1/2", "15"), ("30", "two and a half", "15")]),
]
PROMPT = ("Answer the question using only the page text below, which is OCR output from a scanned book page and "
          "may contain recognition errors. Answer in at most two sentences. If the text does not contain the answer, "
          "reply exactly: Not stated.\n\nQUESTION: {q}\n\nPAGE TEXT:\n{x}")


def ask(prompt):
    payload = {"model": MODEL, "stream": False, "keep_alive": "30m", "think": False,
               "messages": [{"role": "user", "content": prompt}],
               "options": {"num_ctx": 16384, "temperature": 0, "num_predict": 1024}}
    req = urllib.request.Request(OLLAMA + "/api/chat", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return (json.loads(r.read()).get("message") or {}).get("content", "").strip()


results = {}
path = ROOT / "ocr_qa.json"
if path.exists():
    results = json.loads(path.read_text())
for method in sys.argv[1:]:
    rows = []
    for qid, page, q, accept in QUESTIONS:
        f = ROOT / "out" / method / f"{page}.txt"
        text = f.read_text(errors="replace") if f.exists() else ""
        ans = ask(PROMPT.format(q=q, x=text)) if text.strip() else "Not stated. (no OCR text)"
        low = ans.lower().replace(" ", " ").replace(" ", " ")
        ok = any(all(p.lower() in low for p in (a if isinstance(a, tuple) else (a,))) for a in accept)
        rows.append({"id": qid, "page": page, "answer": ans, "auto_correct": ok})
        print(f"[{method}] {qid}: {'OK ' if ok else 'BAD'} {ans[:120]!r}", flush=True)
    results[method] = rows
    path.write_text(json.dumps(results, indent=1, ensure_ascii=False))
print("ALL-DONE")
