# Nemotron Parse server for OSII (test setup)

OSII's Banyan module (`banyan.nemotron-parse`) sends each PDF page to an OpenAI-compatible Nemotron Parse server. This folder is that server: NVIDIA Nemotron Parse 2.0 running locally with Transformers. It makes no network calls.

## Start

```bash
./run.sh
```

- It listens on `172.17.0.1:8110`, the Docker bridge address. The `osii-test` container reaches it at `http://host.docker.internal:8110/v1`.
- It runs on the RTX 4070, which needs about 3 GB of GPU memory and leaves the 3090 to Ollama. Set `NEMOTRON_GPU=1` to move it to the 3090.
- Health check: `curl http://172.17.0.1:8110/health`.
- The log is wherever you redirect it. The test run used `server.log`.

## Using it in OSII

- Banyan is enabled in the container (`OSII_ENABLE_BANYAN=true`), and `osii-processor-modules/banyan/.env` points at this server. `BANYAN_PDF_DPI=300` is set in OSII's `.env`; at the default of 200 dpi, small pages misread numbers (43,000 became 48,000).
- **To make it the PDF extractor:** in Setup → Extractor routes, set the `.pdf` route's extractor to `banyan.nemotron-parse`. Keep `toolbox.tesseract-opencv` as its fallback.
- **To compare on one document:** use the document's extraction versions to re-extract it with `banyan.nemotron-parse` as a variant. Then make that variant primary if it is better.

## What the server changes in Nemotron's output

- **Coordinates:** block positions are mapped back from the model's padded 1664×2048 input to 0–1 page coordinates, which is what Banyan expects.
- **Text cleanup:** each block goes through NVIDIA's `postprocess_text`, so tables come out as markdown rows instead of LaTeX.
- **Inline markup:** `_r_<sub>0</sub>` becomes `r0`, `**x**` becomes `x`, and `<sup>5</sup>` becomes `^5`, so keyword search sees whole words. Headings and tables are kept.
- **Figures:** Chart and Picture blocks are returned with no text, because Nemotron turned a chart into an invented table in testing. Captions are kept. Set `NEMOTRON_KEEP_FIGURE_TEXT=1` to keep figure text.

## Air-gap needs (not added to the install documents)

- **Model:** `ocr-eval/models/nemotron-parse-2.0`, 3.4 GB, OpenMDW-1.1 license (use "without restriction").
- **Encoder code:** the Hugging Face cache entry `models--nvidia--C-RADIOv2-H` (264 KB, Apache 2.0). Copy `~/.cache/huggingface/hub/models--nvidia--C-RADIOv2-H` and `~/.cache/huggingface/modules/transformers_modules/nvidia` to the same places on the target machine.
- **Python environment:** Python 3.12 with torch 2.11 (CUDA 12.8 build), torchvision, transformers 5.6.1, accelerate 1.12.0, timm 1.0.22, open_clip_torch 3.2.0, einops 0.8.1, beautifulsoup4 and pillow, as in `ocr-eval/nemotron-venv`. The CUDA wheels are several GB.
- **Startup:** start `server.py` before OSII with `HF_HUB_OFFLINE=1`; `run.sh` does this. On the Quadro machine there is one GPU, so it shares the card with Ollama.
- **OSII changes** (in `osii-test-container/changed-files` and `osii-test-changes.patch`):
  - `remote.py` puts a blank line between segments.
  - Banyan imports OpenCV only when used. The Iron Bank image has no libxcb, so the import failed.
  - Banyan's PDF rendering is configurable (`BANYAN_PDF_DPI`) and renders one page at a time.
  - `extraction_variants.py` uses the same blank line when re-extracting a document as a variant.

## Test results (12 pages, see `../ocr-eval/RESULTS.md`)

| Path | Char error | Word error | Key facts (/79) | Questions (/15) | Time per page |
|---|---|---|---|---|---|
| Through OSII and Banyan at 300 dpi | 6.4% | 7.7% | 77 | 14 (one table row shifted) | ~7 s on the 4070 |
| OSII's previous `.pdf` extractor (`tesseract-opencv`) | 8.2% | 14.6% | 61 | 13 | ~2.6 s |

A full 154-page book (Silberstein) took 19.5 minutes.
