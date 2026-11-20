"""Build a searchable PDF outside OSII: OCR each page with the Nemotron server, then add the text as an
invisible layer over the original page image (what a separate OCR service would hand to OSII).

python -I make_preocr.py PAGES_DIR PAGE_LIST OUT_PDF DIRECT_DIR
PAGE_LIST: tsv of page names in order. DIRECT_DIR gets the server text per page (control for scoring).
"""
import base64, json, re, sys, time, urllib.request
from pathlib import Path

import pymupdf

ENDPOINT = "http://host.docker.internal:8110/v1/chat/completions"
PROMPT = "</s><s><predict_bbox><predict_classes><output_markdown><predict_no_text_in_pic>"
BLOCK = re.compile(r"<x_([\d.]+)><y_([\d.]+)>(.*?)<x_([\d.]+)><y_([\d.]+)><class_([^>]+)>", re.S)

pages_dir, page_list, out_pdf, direct_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
direct_dir.mkdir(parents=True, exist_ok=True)
names = [line.split("\t")[0] for line in page_list.read_text().splitlines() if line.strip()]
out = pymupdf.open()
timings = {}
for name in names:
    started = time.time()
    with pymupdf.open(pages_dir / f"{name}.pdf") as src:
        png = src[0].get_pixmap(dpi=300).tobytes("png")  # same 300 dpi as Banyan in the test container
        body = {"model": "nvidia/NVIDIA-Nemotron-Parse-2.0", "messages": [{"role": "user", "content": [
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(png).decode()}},
            {"type": "text", "text": PROMPT}]}]}
        request = urllib.request.Request(ENDPOINT, json.dumps(body).encode(), {"Content-Type": "application/json"})
        content = json.loads(urllib.request.urlopen(request, timeout=600).read())["choices"][0]["message"]["content"]
        blocks = [(float(a), float(b), text.strip(), float(c), float(d), cls) for a, b, text, c, d, cls in BLOCK.findall(content)]
        blocks = [b for b in blocks if b[2]]
        (direct_dir / f"{name}.txt").write_text("\n\n".join(b[2] for b in blocks))
        out.insert_pdf(src)
    page = out[-1]
    width, height = page.rect.width, page.rect.height
    for x1, y1, text, x2, y2, _cls in blocks:
        rect = pymupdf.Rect(x1 * width, y1 * height, max(x2 * width, x1 * width + 20), max(y2 * height, y1 * height + 8))
        size = 11.0
        while size >= 1.0:  # shrink until the block's text fits its box; render_mode 3 = invisible text
            if page.insert_textbox(rect, text, fontsize=size, fontname="dejavu", fontfile="/tmp/preocr/DejaVuSans.ttf", render_mode=3) >= 0:
                break
            size *= 0.8
        else:
            page.insert_textbox(pymupdf.Rect(rect.x0, rect.y0, rect.x1, height), text, fontsize=1.0, fontname="dejavu", fontfile="/tmp/preocr/DejaVuSans.ttf", render_mode=3)
    timings[name] = round(time.time() - started, 1)
    print(name, len(blocks), "blocks", timings[name], "s", flush=True)
out.save(out_pdf, garbage=3, deflate=True)
print(json.dumps({"pages": len(names), "seconds": timings, "total_seconds": round(sum(timings.values()), 1)}))
