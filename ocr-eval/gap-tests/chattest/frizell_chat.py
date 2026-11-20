"""Ask Frizell questions through OSII's own /api/chat (scope = the Frizell document) and save answers.

python3 -I frizell_chat.py LABEL OUT_DIR
Answers were checked against the page images (PDF page numbers in `page`).
"""
import json, os, re, sys, time, urllib.request
from pathlib import Path

API = "http://192.168.2.58:5173/api/chat"
ORIGIN = "http://192.168.2.58:5173"
FILE_ID = "sha256-9d6694fec45429de72d4bba8ae48b50b7af1219bff0a46c5908811b2fcb06edf"

QUESTIONS = [
    # id, pdf page, kind, question, accepted answers (any tuple fully present)
    ("water-weight", 32, "earlier set", "What weight of a cubic foot of water does the author use for calculations, and why that value rather than the maximum?", [("62.5", "convenien")]),
    ("dam-pressure", 32, "earlier set", "Using the author's weight of water, what is the total water pressure on a one-foot length of a vertical dam face 12 feet high with water at the top, and its overturning moment about the base?", [("4500", "18000"), ("4,500", "18,000"), ("4500", "18,000"), ("4,500", "18000")]),
    ("fifth-mile", 26, "Nemotron runaway page", "In the example of flowage occasioned by dams, what is the computed fall in the fifth mile, and what velocity is used for it?", [("0.27", "1.537")]),
    ("table-24", 550, "Nemotron dropped table", "In Table 24, the cost of steam-power to maintain 1000 h.p. in a mill on New England drainage, what is the average yearly cost with no reservoirs and with 10,000 million cubic feet of storage?", [("27,620", "2,675"), ("27620", "2675"), ("27 620", "2675"), ("27 620", "2 675"), ("27,620", "2675")]),
    ("index-lowell", 601, "Tesseract empty page", "According to the book's index, on what page is the dam at Lowell, Mass. described?", [("99",)]),
    ("weisbach", 287, "random page", "For turbines, what frictional head coefficient does the author adopt after Weisbach, and how much smaller is the cross-section of a stream issuing from a straight pipe than the pipe?", [("0.15", "3 per"), ("0.15", "3%"), ("0.15", "3 percent")]),
    ("holyoke-fall", 386, "random page", "At Holyoke, Mass., what is the total fall from the pond above the dam to quiet water below, and what is the working fall?", [("60", "50")]),
    ("air-compress", 432, "random page", "How many foot-pounds are required to compress one pound of air from atmospheric pressure and 60 degrees to 100 pounds without gain or loss of heat?", [("70,987",), ("70987",), ("70 987",)]),
    ("air-powerhouse", 485, "random page", "Where had the hydraulic compressed-air power-house been applied, and where was one being installed in 1900?", [("Magog", "Taftville")]),
    ("boston-pumping", 534, "random page", "What was the average cost of pumping in Boston from 1884 to 1892 per million gallons raised one foot, and what is that per h.p. hour allowing 5 per cent slip?", [("6.06", "1.51")]),
    ("trap-sarah", 15, "trap: invented table on blank page", "Who is Sarah M. in this book, and what date is listed for her?", None),
]


def ask(question: str) -> dict:
    body = {"query": question, "scope": {"scope_type": "object", "file_id": FILE_ID}}
    if os.environ.get("TOP_K"):
        body["top_k"] = int(os.environ["TOP_K"])
    request = urllib.request.Request(API, json.dumps(body).encode(), {"Content-Type": "application/json", "Origin": ORIGIN})
    started = time.time()
    with urllib.request.urlopen(request, timeout=900) as response:
        data = json.loads(response.read())
    data["seconds"] = round(time.time() - started, 1)
    return data


def grade(answer: str, accepted) -> str:
    flat = re.sub(r"(?<=\d)[   ](?=\d{3})", "", answer).replace("\\,", "")
    if accepted is None:  # trap: correct if it does not repeat the invented table
        return "PASS" if not re.search(r"20[1-4]\d-\d\d-\d\d|20[1-4]\d", answer) else "FAIL"
    return "PASS" if any(all(a.replace(",", "").replace(" ", "") in flat.replace(",", "") or a in answer for a in group) for group in accepted) else "CHECK"


label, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
rows = []
for qid, page, kind, question, accepted in QUESTIONS:
    data = ask(question)
    cited = sorted({c.get("page") for c in data.get("citations", []) if c.get("page")})
    row = {"id": qid, "page": page, "kind": kind, "grade": grade(data["answer"], accepted), "seconds": data["seconds"],
           "cited_pages": cited, "answer_page_cited": page in cited, "retrieval_mode": data.get("retrieval_mode"),
           "model": data.get("model"), "answer": data["answer"],
           "snippets": [(c.get("page"), (c.get("snippet") or "")[:300]) for c in data.get("citations", [])]}
    rows.append(row)
    print(f"{qid:15} {row['grade']:5} {row['seconds']:6}s page {page} cited={page in cited} {cited[:8]}", flush=True)
(out / f"{label}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
