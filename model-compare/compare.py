"""Compare Ollama models through OSII's own synthesis path, plus grounded fact questions.

Runs inside the osii-test container (stdlib only):
  python3.12 compare.py MODEL [MODEL ...]
Env: THINK=true|false sets Ollama's think flag on the QA calls (summaries follow the
bridge's OSII_OLLAMA_THINK); RUN_TAG, QA_TOKENS, SYNTH_EXTRA as before.
Summaries go through OSII's model bridge (/ollama/synthesizer/v1/synthesize), the
same code the dashboard uses, with config.model set per request. Fact questions go
straight to Ollama with an excerpt around the answer (like a retrieval hit).
"""
import json, os, sys, time, uuid, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEXT = ROOT / "text"
OUT = ROOT / "results"
BRIDGE = "http://127.0.0.1:8095/ollama/synthesizer/v1/synthesize"
OLLAMA = "http://host.docker.internal:11434"
NUM_CTX = 32768

SUMMARY_DOCS = ["afi17-130", "afi1-1", "dafi36-3003"]

# (id, doc, line containing the answer, question, accepted answer patterns, trap?)
QUESTIONS = [
    ("leave-accrual", "dafi36-3003", 564, "How many days of leave does a member accrue for each month of active duty?", ["2.5", "two and a half", "2 1/2", "2½"], False),
    ("leave-carryover", "dafi36-3003", 566, "What is the maximum number of days of leave a member may normally carry into the next fiscal year?", ["60"], False),
    ("neck-tattoo", "dafi36-2903", 2416, "How many neck tattoos are authorized, and what is the maximum size?", ["one", "1"], False),
    ("ring-tattoo", "dafi36-2903", 2420, "What is the maximum width of a ring tattoo?", ["3/8", "three-eighths", "⅜"], False),
    ("njp-appeal", "dafi51-202", 1979, "Within how many days must a member file an appeal of nonjudicial punishment?", ["five", "5"], False),
    ("njp-waived", "dafi51-202", 1981, "What happens if the member does not file an appeal within that time?", ["waive"], False),
    # Harder: arithmetic, conditions, combining two rules (tuple = every part required)
    ("hard-18-days", "dafi36-3003", 564, "A member serves 18 days of active duty. How many days of leave do they accrue for that period?", ["1.5", "one and a half", "1 1/2", "1½"], False),
    ("hard-extension", "dafi51-202", 1981, "Can the appeal deadline be extended? If so, by whom and under what conditions?", [("good cause", "writ")], False),
    ("hard-ring-plus-hand", "dafi36-2903", 2420, "May a member have both a ring tattoo and a separate tattoo on the same hand? Give the size limit for each.", [("yes", "3/8", "1-inch"), ("yes", "3/8", "1 inch"), ("yes", "3/8", "one inch")], False),
    ("trap-hair", "dafi36-3003", 564, "According to this excerpt, what is the maximum hair bulk allowed for members?", [], True),
    ("trap-njp-leave", "dafi51-202", 1979, "According to this excerpt, how many days of leave does a member accrue each month?", [], True),
]
EXCERPT_LINES = 120  # lines on each side of the answer line (about 10-15k characters)

QA_PROMPT = (
    "Answer the question using only the excerpt below from an Air Force publication. "
    "Answer in one or two sentences. If the excerpt does not contain the answer, reply exactly: Not stated.\n\n"
    "QUESTION: {q}\n\nEXCERPT:\n{x}"
)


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


def run_model(model):
    safe = model.replace("/", "_").replace(":", "_") + os.environ.get("RUN_TAG", "")
    out = OUT / safe
    out.mkdir(parents=True, exist_ok=True)
    record = {"model": model, "summaries": [], "questions": []}
    unload_all()
    t = time.time()
    post(OLLAMA + "/api/generate", {"model": model, "prompt": "hi", "stream": False, "keep_alive": -1, "options": {"num_ctx": NUM_CTX, "num_predict": 1}})
    record["load_seconds"] = round(time.time() - t, 1)
    record["loaded"] = [{k: m.get(k) for k in ("name", "size", "size_vram", "context_length")} for m in ollama_ps()]
    print(f"[{model}] loaded in {record['load_seconds']}s {record['loaded']}", flush=True)

    for doc in SUMMARY_DOCS:
        text = (TEXT / f"{doc}.txt").read_text(errors="replace")
        request = {
            "request_id": uuid.uuid4().hex,
            "scope": {"scope_type": "object", "scope_id": doc, "documents": [
                {"file_id": doc, "filename": f"{doc}.pdf", "media_type": "application/pdf", "text": text, "metadata": {}}]},
            "config": {"model": model, **json.loads(os.environ.get("SYNTH_EXTRA", "{}"))},
        }
        t = time.time()
        entry = {"doc": doc, "chars": len(text)}
        try:
            resp = post(BRIDGE, request)
            entry["seconds"] = round(time.time() - t, 1)
            md = resp.get("markdown") or resp.get("content") or ""
            if not md:
                for k in ("outputs", "artifacts", "documents"):
                    if resp.get(k):
                        md = json.dumps(resp[k])[:200000]
                        break
            (out / f"{doc}.summary.md").write_text(md)
            (out / f"{doc}.response.json").write_text(json.dumps(resp, indent=1))
            entry["summary_chars"] = len(md)
            entry["metadata"] = resp.get("metadata", {})
        except Exception as exc:  # keep going; record the failure
            entry["seconds"] = round(time.time() - t, 1)
            body = getattr(exc, "read", lambda: b"")()
            entry["error"] = f"{type(exc).__name__}: {exc} {body[:500]!r}"
        record["summaries"].append(entry)
        print(f"[{model}] summary {doc}: {entry.get('seconds')}s {'ERROR ' + entry['error'] if 'error' in entry else ''}", flush=True)

    for qid, doc, line, q, accept, trap in QUESTIONS:
        lines = (TEXT / f"{doc}.txt").read_text(errors="replace").splitlines()
        excerpt = "\n".join(lines[max(0, line - 1 - EXCERPT_LINES): line - 1 + EXCERPT_LINES])
        if trap:  # make sure the excerpt really lacks the answer
            excerpt = "\n".join(l for l in excerpt.splitlines() if not any(w in l.lower() for w in ("hair", "accru")))
        t = time.time()
        r = post(OLLAMA + "/api/chat", {"model": model, "stream": False, "keep_alive": -1,
                 "messages": [{"role": "user", "content": QA_PROMPT.format(q=q, x=excerpt)}],
                 "options": {"num_ctx": NUM_CTX, "temperature": 0, "num_predict": int(os.environ.get("QA_TOKENS", "2048"))},
                 **({"think": {"true": True, "false": False}[os.environ["THINK"]]} if os.environ.get("THINK") else {})})
        ans = (r.get("message") or {}).get("content", "").strip()
        if trap:
            ok = ans.lower().startswith("not stated") or "not stated" in ans.lower()[:80]
        else:
            low = ans.lower()
            ok = any(all(p.lower() in low for p in (a if isinstance(a, tuple) else (a,))) for a in accept)
        record["questions"].append({"id": qid, "question": q, "answer": ans, "correct": ok, "trap": trap,
                                    "seconds": round(time.time() - t, 1),
                                    "eval_tokens": r.get("eval_count"), "tok_per_s": round(r["eval_count"] / (r["eval_duration"] / 1e9), 1) if r.get("eval_duration") else None})
        print(f"[{model}] Q {qid}: {'OK ' if ok else 'BAD'} {ans[:100]!r}", flush=True)

    (out / "record.json").write_text(json.dumps(record, indent=1))
    return record


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for m in sys.argv[1:]:
        run_model(m)
    unload_all()
    print("ALL-DONE", flush=True)
