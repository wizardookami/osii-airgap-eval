"""OCR page images with NVIDIA Nemotron Parse 2.0 (transformers, run from nemotron-venv).

nemotron-venv/bin/python run_nemotron.py IMAGE_DIR [OUT_NAME]
Follows the model card's example: full-page markdown with boxes/classes, markdown tables.
"""
import json, sys, time
from pathlib import Path

import torch
from PIL import Image

MODEL = Path(__file__).resolve().parent / "models" / "nemotron-parse-2.0"
sys.path.insert(0, str(MODEL))
from postprocessing import extract_classes_bboxes, postprocess_text  # noqa: E402
from transformers import AutoModel, AutoProcessor, GenerationConfig  # noqa: E402

src = Path(sys.argv[1])
out = Path(__file__).resolve().parent / "out" / (sys.argv[2] if len(sys.argv) > 2 else "nemotron-parse-2.0")
out.mkdir(parents=True, exist_ok=True)
device = "cuda:0"
model = AutoModel.from_pretrained(MODEL, trust_remote_code=True, torch_dtype=torch.bfloat16).to(device).eval()
processor = AutoProcessor.from_pretrained(MODEL, trust_remote_code=True)
gen = GenerationConfig.from_pretrained(MODEL, trust_remote_code=True)
prompt = "</s><s><predict_bbox><predict_classes><output_markdown><predict_no_text_in_pic>"

for img_path in sorted(src.glob("*.png")):
    image = Image.open(img_path).convert("RGB")
    t = time.time()
    inputs = processor(images=[image], text=prompt, return_tensors="pt", add_special_tokens=False).to(device)
    with torch.no_grad():
        outputs = model.generate(**inputs, generation_config=gen)
    raw = processor.batch_decode(outputs, skip_special_tokens=True)[0]
    classes, bboxes, texts = extract_classes_bboxes(raw)
    parts = [postprocess_text(tx, cls=c, table_format="markdown", text_format="markdown", blank_text_in_figures=False)
             for c, tx in zip(classes, texts)]
    secs = round(time.time() - t, 1)
    (out / f"{img_path.stem}.txt").write_text("\n".join(p for p in parts if p))
    (out / f"{img_path.stem}.raw.txt").write_text(raw)
    (out / f"{img_path.stem}.meta.json").write_text(json.dumps({"seconds": secs, "classes": classes}))
    print(img_path.stem, secs, "s", len(parts), "blocks", flush=True)
