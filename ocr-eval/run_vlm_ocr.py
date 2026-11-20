"""OCR page images with vision models served by Ollama (host side, stdlib only).

python3 -I run_vlm_ocr.py NAME MODEL IMAGE_DIR [think]
Writes out/NAME/<page>.txt and .meta.json.
"""
import base64, json, sys, time, urllib.request
from pathlib import Path

OLLAMA = "http://127.0.0.1:11434"
PROMPT = ("Transcribe all of the text on this scanned book page exactly as printed, in reading order. "
          "Keep the original spelling, numbers and punctuation. Write equations as plain text and tables "
          "as rows with cells separated by ' | '. Output only the transcription, with no commentary.")
DOCLING_PROMPT = "Convert this page to docling."

name, model, src = sys.argv[1], sys.argv[2], Path(sys.argv[3])
think = (sys.argv[4] == "think") if len(sys.argv) > 4 else False
out = Path(__file__).resolve().parent / "out" / name
out.mkdir(parents=True, exist_ok=True)
prompt = DOCLING_PROMPT if "docling" in model else PROMPT
def images(src):
    """Page images, or page folders of strip images (joined in order)."""
    for item in sorted(src.iterdir()):
        if item.is_dir():
            yield item.name, sorted(item.glob("*.png"), key=lambda q: int(q.stem))
        elif item.suffix == ".png":
            yield item.stem, [item]


for stem, parts in images(src):
  texts, secs_total, errs, meta = [], 0.0, [], {}
  for img in parts:
      payload = {"model": model, "stream": False, "keep_alive": "10m",
                 "messages": [{"role": "user", "content": prompt, "images": [base64.b64encode(img.read_bytes()).decode()]}],
                 "options": {"temperature": 0, "num_ctx": 16384, "num_predict": 8192}}
      if "gemma" in model:
          payload["think"] = think
      t = time.time()
      try:
          req = urllib.request.Request(OLLAMA + "/api/chat", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
          with urllib.request.urlopen(req, timeout=1800) as r:
              resp = json.loads(r.read())
          text, err = (resp.get("message") or {}).get("content", ""), ""
          meta = {"eval_tokens": resp.get("eval_count"), "prompt_tokens": resp.get("prompt_eval_count")}
      except Exception as exc:
          text, err, meta = "", f"{type(exc).__name__}: {exc}", {}
      secs = round(time.time() - t, 1)
      texts.append(text); secs_total += secs; errs += [err] if err else []
  (out / f"{stem}.txt").write_text("\n".join(texts))
  (out / f"{stem}.meta.json").write_text(json.dumps({"seconds": round(secs_total, 1), "error": "; ".join(errs), "parts": len(parts)}))
  print(name, stem, round(secs_total, 1), "s", sum(map(len, texts)), "chars", "; ".join(errs)[:200], flush=True)
