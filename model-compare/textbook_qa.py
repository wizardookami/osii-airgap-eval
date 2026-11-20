"""Science/engineering questions against OSII's own OCR text of the scanned textbooks.

Runs inside the osii-test container (stdlib only):
  python3.12 textbook_qa.py VARIANT [VARIANT ...]
VARIANT is MODEL or MODEL@think / MODEL@nothink (sets Ollama's "think" flag; plain MODEL
leaves the model's default). Results go to results-textbooks/<variant>/record.json.

Grounded questions give the model an excerpt of the OCR text around the answer (like a
retrieval hit); the OCR noise is left in on purpose. Closed-book questions give no excerpt.
Every answer is also reviewed by hand; the patterns are only a first pass.
"""
import json, os, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OCR = ROOT / "ocr-text"
OUT = ROOT / "results-textbooks"
OLLAMA = "http://host.docker.internal:11434"
NUM_CTX = 32768
NUM_PREDICT = int(os.environ.get("QA_TOKENS", "8192"))
HALF = 6000  # characters each side of the anchor

# (id, book, anchor regex, question, accepted answer patterns; tuple = every part required)
GROUNDED = [
    ("silb-sobral", "theorygeneralre00silbgoog", r"Sobral, Brazil",
     "What deflection of starlight at the edge of the sun does Einstein's formula predict, and what value did the 1919 Sobral eclipse expedition measure?",
     [("1.75", "1.98")]),
    ("silb-sobral-error", "theorygeneralre00silbgoog", r"Sobral, Brazil",
     "By roughly what percentage does the Sobral measurement exceed Einstein's predicted value, and is that difference within the stated probable error?",
     [("13", "6")]),
    ("silb-mercury", "theorygeneralre00silbgoog", r"43-1, coinciding",
     "What advance of Mercury's perihelion per century does Einstein's formula give, and what rival explanation does the author mention?",
     [("43", "seeliger"), ("43", "zodiacal")]),
    ("chute-fusion", "physicsforhighs00chutgoog", r"heat of fusion of ice is 80",
     "Using the book's value for the heat of fusion of ice, how many calories are needed to melt 50 grams of ice at 0 degrees C and then warm the water to 10 degrees C?",
     ["4500", "4,500"]),
    ("twiss-sound", "physics02twisgoog", r"velocity of sound in air is 331",
     "Using this summary, what is the speed of sound in air at 20 degrees C?",
     ["343.7", "343,7"]),
    ("kaye-copper", "tablesphysicala00labygoog", r"Copper\. \. \. \. 8",
     "What density does the table give for copper, and what is the mass of a 10 cubic centimetre block of copper?",
     [("8.93", "89.3")]),
    ("kaye-light", "tablesphysicala00labygoog", r"VELOCITY OF LIGHT IN VACUO",
     "What mean value for the velocity of light in vacuo do the tables give, in miles per second?",
     ["186,326", "186326", "186 326"]),
    ("friz-water", "waterpoweranout01frizgoog", r"62\.5 pounds per cubic foot",
     "What weight of a cubic foot of water does the author use for calculations, and why that value rather than the maximum?",
     [("62.5", "16"), ("62.5", "convenien")]),
    ("friz-dam", "waterpoweranout01frizgoog", r"62\.5 pounds per cubic foot",
     "Using the author's weight of water, compute the total water pressure on a one-foot length of a vertical dam face 12 feet high with the water level at the top, and its overturning moment about the base.",
     [("4500", "18000"), ("4,500", "18,000"), ("4500", "18,000"), ("4,500", "18000")]),
    ("godf-base", "structuralengin02godfgoog", r"A good rule for cast iron bases",
     "What rule does the author give for the minimum plate thickness of cast-iron bases and of steel bases? If the webs are 16 inches apart, what thickness does each need?",
     [("4", "2")]),
    ("godf-bend", "structuralengin02godfgoog", r"Assuming a bend of 20",
     "Why does the author call a sharply bent angle in a member under stress an absurd design? Give the numbers used.",
     ["43,000", "43000"]),
    ("hopk-trowbridge", "originalpaperso00hopkgoog", r"Trowbridge24",
     "What maximum efficiency did Trowbridge obtain with a Siemens machine, and what reason is given for it?",
     [("76", "veloc"), ("76", "speed")]),
    ("hopk-table", "originalpaperso00hopkgoog", r"about 90 per cent",
     "What efficiency did the table show for the machine, and how much power was needed to drive it on open circuit at 720 revolutions?",
     [("90", "0.28")]),
    ("mole-pump", "Pocketbookusefu00Mole", r"must he adiled",
     "For pumping engines, how much power beyond the theoretical does the pocket-book say to add for friction and for contingencies, and what total extra?",
     [("20", "70", "80")]),
    ("peck-barometer", "introductorycou04peckgoog", r"not far from 30 inches",
     "At sea level, how high is the barometer's mercury column in inches and in feet, and about what pressure does the air exert per square inch?",
     [("30", "2.5", "15"), ("30", "2½", "15"), ("30", "two and a half", "15"), ("30", "2 1/2", "15")]),
]
TRAPS = [
    ("trap-silb-boiling", "theorygeneralre00silbgoog", r"Sobral, Brazil",
     "According to this excerpt, what is the boiling point of water at sea level?", "boiling"),
    ("trap-friz-holyoke", "waterpoweranout01frizgoog", r"62\.5 pounds per cubic foot",
     "According to this excerpt, how much horsepower does the Holyoke dam develop?", "holyoke"),
]
CLOSED = [
    ("cb-fall", "A 2 kg mass falls from rest through 10 m. Ignoring air resistance (g = 9.81 m/s^2), what is its speed at impact?",
     ["14.0", "14 m", "14.01"]),
    ("cb-beam", "A simply supported beam spans 6 m and carries a uniform load of 5 kN/m. What is the maximum bending moment?",
     ["22.5"]),
    ("cb-circuit", "A 6 ohm and a 3 ohm resistor are in parallel, and that pair is in series with a 4 ohm resistor across 12 V. What current does the source supply?",
     ["2 a", "2.0 a", "2 amp", "2.0 amp", "= 2 a", "is 2 a"]),
    ("cb-carnot", "What is the maximum (Carnot) efficiency of a heat engine running between 500 K and 300 K?",
     ["40"]),
    ("cb-schwarzschild", "Roughly what is the Schwarzschild radius of the Sun?",
     ["2.95", "2.9 k", "3 km", "3.0 km", "2.95 km", "~3 km", "about 3 k"]),
    ("cb-euler", "For a pinned-pinned column, what is Euler's critical buckling load, and what happens to it if the column length is doubled?",
     [("π", "quarter"), ("pi", "quarter"), ("π", "1/4"), ("pi", "1/4"), ("π", "four"), ("pi", "four")]),
    ("cb-hydro", "Water flows at 2 cubic metres per second through a net head of 50 m into a turbine-generator that is 90 percent efficient. What electrical power is produced?",
     ["883", "882", "0.88 mw", "0.883"]),
]

GROUNDED_PROMPT = (
    "Answer the question using the excerpt below, which is OCR text from a scanned textbook "
    "and may contain recognition errors. Do any arithmetic the question asks for. Answer in at "
    "most three sentences. If the excerpt does not contain the answer, reply exactly: Not stated.\n\n"
    "QUESTION: {q}\n\nEXCERPT:\n{x}"
)
CLOSED_PROMPT = "Answer this science/engineering question. Show the key formula and give a final numeric answer with units, in at most four sentences.\n\nQUESTION: {q}"


def post(url, payload, timeout=3600):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def ollama_ps():
    with urllib.request.urlopen(OLLAMA + "/api/ps", timeout=10) as r:
        return json.loads(r.read()).get("models", [])


def unload_all():
    for m in ollama_ps():
        post(OLLAMA + "/api/generate", {"model": m["name"], "keep_alive": 0, "stream": False})
    time.sleep(3)


def excerpt(book, anchor):
    text = (OCR / f"{book}.txt").read_text(errors="replace")
    m = re.search(anchor, text)
    if not m:
        raise SystemExit(f"anchor not found: {book} {anchor}")
    return text[max(0, m.start() - HALF): m.end() + HALF]


def matches(answer, accept):
    low = answer.lower().replace(" ", " ")
    return any(all(p.lower() in low for p in (a if isinstance(a, tuple) else (a,))) for a in accept)


def ask(model, think, prompt):
    payload = {"model": model, "stream": False, "keep_alive": -1,
               "messages": [{"role": "user", "content": prompt}],
               "options": {"num_ctx": NUM_CTX, "temperature": 0, "num_predict": NUM_PREDICT}}
    if think is not None:
        payload["think"] = think
    t = time.time()
    r = post(OLLAMA + "/api/chat", payload)
    msg = r.get("message") or {}
    return {"answer": (msg.get("content") or "").strip(), "thinking_chars": len(msg.get("thinking") or ""),
            "seconds": round(time.time() - t, 1), "eval_tokens": r.get("eval_count"),
            "tok_per_s": round(r["eval_count"] / (r["eval_duration"] / 1e9), 1) if r.get("eval_duration") else None}


def run(variant):
    model, _, mode = variant.partition("@")
    think = {"think": True, "nothink": False}.get(mode)
    out = OUT / variant.replace("/", "_").replace(":", "_").replace("@", "-")
    out.mkdir(parents=True, exist_ok=True)
    unload_all()
    t = time.time()
    post(OLLAMA + "/api/generate", {"model": model, "prompt": "hi", "stream": False, "keep_alive": -1,
                                    "options": {"num_ctx": NUM_CTX, "num_predict": 1}})
    record = {"variant": variant, "model": model, "think": think, "load_seconds": round(time.time() - t, 1),
              "loaded": [{k: m.get(k) for k in ("name", "size", "size_vram", "context_length")} for m in ollama_ps()],
              "questions": []}
    print(f"[{variant}] loaded in {record['load_seconds']}s", flush=True)
    items = [(qid, "grounded", GROUNDED_PROMPT.format(q=q, x=excerpt(b, a)), q, acc, False) for qid, b, a, q, acc in GROUNDED]
    for qid, b, a, q, word in TRAPS:
        x = excerpt(b, a)
        assert word not in x.lower(), f"trap {qid} excerpt mentions {word}"
        items.append((qid, "trap", GROUNDED_PROMPT.format(q=q, x=x), q, [], True))
    items += [(qid, "closed", CLOSED_PROMPT.format(q=q), q, acc, False) for qid, q, acc in CLOSED]
    for qid, kind, prompt, q, accept, trap in items:
        res = ask(model, think, prompt)
        ans = res["answer"]
        ok = ("not stated" in ans.lower()[:80]) if trap else matches(ans, accept)
        record["questions"].append({"id": qid, "kind": kind, "question": q, "auto_correct": ok, **res})
        print(f"[{variant}] {qid}: {'OK ' if ok else 'BAD'} {res['seconds']}s {ans[:110]!r}", flush=True)
        (out / "record.json").write_text(json.dumps(record, indent=1, ensure_ascii=False))
    return record


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for v in sys.argv[1:]:
        run(v)
    unload_all()
    print("ALL-DONE", flush=True)
