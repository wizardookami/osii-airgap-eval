"""Run OSII's own extractors on single-page PDFs (inside the osii-test container, stdlib only).

python3.12 -I run_osii_ocr.py PAGES_DIR OUT_DIR
Writes OUT_DIR/<method>/<page>.txt as OSII would store it (segments run together, no separator)
and OUT_DIR/<method>-nl/<page>.txt with a newline between segments.
"""
import base64, json, sys, time, urllib.request, uuid
from pathlib import Path

METHODS = {
    "osii-opencv": ("http://127.0.0.1:8081", {}),
    "osii-pageocr-200dpi": ("http://127.0.0.1:8080", {}),
    "osii-pageocr-300dpi": ("http://127.0.0.1:8080", {"dpi": 300}),
    "osii-tika": ("http://127.0.0.1:8102", {}),
    "osii-banyan-nemotron": ("http://127.0.0.1:8101", {}),
}

pages, out = Path(sys.argv[1]), Path(sys.argv[2])
only = sys.argv[3:] or list(METHODS)
for method in only:
    base, config = METHODS[method]
    for pdf in sorted(pages.glob("*.pdf")):
        body = {"api_version": "v1", "request_id": uuid.uuid4().hex, "config": config,
                "document": {"file_id": pdf.stem, "filename": pdf.name, "media_type": "application/pdf",
                             "content_base64": base64.b64encode(pdf.read_bytes()).decode()}}
        req = urllib.request.Request(base + "/v1/extract", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        t = time.time()
        try:
            with urllib.request.urlopen(req, timeout=1800) as r:
                resp = json.loads(r.read())
            segs = [s.get("text") or "" for s in resp.get("segments", [])]
            err = ""
        except Exception as exc:
            segs, err = [], f"{type(exc).__name__}: {getattr(exc, 'read', lambda: b'')()[:300]!r} {exc}"
        secs = round(time.time() - t, 1)
        for name, sep in ((method, ""), (method + "-nl", "\n")):
            d = out / name
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{pdf.stem}.txt").write_text(sep.join(segs))
            (d / f"{pdf.stem}.meta.json").write_text(json.dumps({"seconds": secs, "segments": len(segs), "error": err}))
        print(method, pdf.stem, secs, "s", len(segs), "segments", err[:200], flush=True)
