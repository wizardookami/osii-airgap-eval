"""Minimal OpenAI-compatible server for NVIDIA Nemotron Parse 2.0 (local transformers, no network).

Serves POST /v1/chat/completions in the shape OSII's Banyan module sends (an image_url data URL plus the
Nemotron task prompt) and GET /v1/models and /health. Each detected block is returned in Nemotron's own
tagged format, <x_..><y_..>TEXT<x_..><y_..><class_..>, with three changes so Banyan/OSII get usable text:
  * coordinates are mapped from the model's padded 1664x2048 input back to 0-1 page coordinates
    (Banyan multiplies them by the page width/height);
  * each block's text goes through NVIDIA's postprocess_text (tables as markdown, text as markdown);
  * Chart and Picture blocks are returned with empty text, because Nemotron turns charts into invented
    tables; captions are kept. Set NEMOTRON_KEEP_FIGURE_TEXT=1 to keep it.

Environment:
  NEMOTRON_MODEL_DIR   local model folder (default: ../ocr-eval/models/nemotron-parse-2.0)
  NEMOTRON_HOST/PORT   bind address (default 127.0.0.1:8110)
  NEMOTRON_DEVICE      torch device (default cuda:0; pick the GPU with CUDA_VISIBLE_DEVICES)
Run with HF_HUB_OFFLINE=1 once the C-RADIO code is in the Hugging Face cache.
"""
import base64, io, json, os, re, sys, threading, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import torch
from PIL import Image

MODEL_DIR = Path(os.environ.get("NEMOTRON_MODEL_DIR", Path(__file__).resolve().parent.parent / "ocr-eval" / "models" / "nemotron-parse-2.0"))
sys.path.insert(0, str(MODEL_DIR))
from postprocessing import extract_classes_bboxes, postprocess_text, transform_bbox_to_original  # noqa: E402
from transformers import AutoModel, AutoProcessor, GenerationConfig  # noqa: E402

HOST = os.environ.get("NEMOTRON_HOST", "127.0.0.1")
PORT = int(os.environ.get("NEMOTRON_PORT", "8110"))
DEVICE = os.environ.get("NEMOTRON_DEVICE", "cuda:0")
KEEP_FIGURE_TEXT = os.environ.get("NEMOTRON_KEEP_FIGURE_TEXT", "") == "1"
MODEL_NAME = "nvidia/NVIDIA-Nemotron-Parse-2.0"
DEFAULT_PROMPT = "</s><s><predict_bbox><predict_classes><output_markdown><predict_no_text_in_pic>"
FIGURE_CLASSES = {"Picture", "Chart"}

model = AutoModel.from_pretrained(MODEL_DIR, trust_remote_code=True, torch_dtype=torch.bfloat16).to(DEVICE).eval()
processor = AutoProcessor.from_pretrained(MODEL_DIR, trust_remote_code=True)
generation = GenerationConfig.from_pretrained(MODEL_DIR, trust_remote_code=True)
lock = threading.Lock()  # one page on the GPU at a time


def simplify_inline(text: str) -> str:
    """Drop inline markup that splits words for keyword search (_r_<sub>0</sub> -> r0); keep headings/tables."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"(?<![\w\\])_(?=\S)([^_\n]+?)(?<=\S)_(?!\w)", r"\1", text)
    text = re.sub(r"<sub>(.*?)</sub>", r"\1", text)
    return re.sub(r"<sup>(.*?)</sup>", r"^\1", text)


def parse_page(image: Image.Image, prompt: str) -> str:
    inputs = processor(images=[image], text=prompt, return_tensors="pt", add_special_tokens=False).to(DEVICE)
    with lock, torch.no_grad():
        outputs = model.generate(**inputs, generation_config=generation)
    raw = processor.batch_decode(outputs, skip_special_tokens=True)[0]
    classes, bboxes, texts = extract_classes_bboxes(raw)
    w, h = image.size
    blocks = []
    for cls, bbox, text in zip(classes, bboxes, texts):
        left, top, right, bottom = transform_bbox_to_original(bbox, w, h)
        x1, y1 = max(0.0, min(1.0, left / w)), max(0.0, min(1.0, top / h))
        x2, y2 = max(0.0, min(1.0, right / w)), max(0.0, min(1.0, bottom / h))
        if cls in FIGURE_CLASSES and not KEEP_FIGURE_TEXT:
            text = ""
        else:
            text = postprocess_text(text, cls=cls, table_format="markdown", text_format="markdown", blank_text_in_figures=False)
        text = simplify_inline(text)
        text = text.replace("<x_", "< x_").replace("<class_", "< class_")  # never confuse the tag parser
        blocks.append(f"<x_{x1:.4f}><y_{y1:.4f}>{text}<x_{x2:.4f}><y_{y2:.4f}><class_{cls}>")
    return "\n\n".join(blocks)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        sys.stderr.write("[nemotron-parse] " + (fmt % args) + "\n")

    def do_GET(self):
        if self.path in ("/health", "/v1/health"):
            return self._send(200, {"status": "ok", "model": MODEL_NAME, "device": DEVICE})
        if self.path == "/v1/models":
            return self._send(200, {"object": "list", "data": [{"id": MODEL_NAME, "object": "model", "owned_by": "nvidia"}]})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            return self._send(404, {"error": "not found"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            prompt, image = DEFAULT_PROMPT, None
            for message in body.get("messages", []):
                content = message.get("content")
                for part in content if isinstance(content, list) else []:
                    if part.get("type") == "text" and part.get("text", "").startswith("</s><s>"):
                        prompt = part["text"]
                    elif part.get("type") == "image_url":
                        url = (part.get("image_url") or {}).get("url", "")
                        image = Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[-1]))).convert("RGB")
            if image is None:
                return self._send(400, {"error": {"message": "No image_url content found."}})
            started = time.time()
            text = parse_page(image, prompt)
            sys.stderr.write(f"[nemotron-parse] page {image.size[0]}x{image.size[1]} in {time.time() - started:.1f}s\n")
            self._send(200, {"id": "chatcmpl-" + uuid.uuid4().hex, "object": "chat.completion", "created": int(time.time()),
                             "model": body.get("model") or MODEL_NAME,
                             "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": text}}],
                             "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}})
        except Exception as exc:  # report to the client instead of dropping the connection
            self._send(500, {"error": {"message": f"{type(exc).__name__}: {exc}"}})


if __name__ == "__main__":
    print(f"[nemotron-parse] {MODEL_NAME} on {DEVICE} ({torch.cuda.get_device_name(DEVICE) if DEVICE.startswith('cuda') else 'cpu'}), listening on {HOST}:{PORT}", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
