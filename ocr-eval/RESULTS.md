# OCR comparison on the scanned textbooks (2026-11-20)

12 test pages from 10 books: prose, old type, two dense tables, equations, small dense print, and a low-resolution color page.
- References were hand-checked against the page images. They started from Tesseract drafts, so any bias favors Tesseract.
- Scores: `score.py`. Questions: `ocr_qa.py`. Raw outputs: `out/<method>/`.

| Method | Char error | Word error | Words found | Key facts (/79) | Questions (/15, hand-graded) | Time per page | New download |
|---|---|---|---|---|---|---|---|
| Gemma 4 26B vision, page cut into 3 strips | **2.5%** | **4.0%** | **98.4%** | **76** | **15** | ~12 s (3090) | none (already installed) |
| NVIDIA Nemotron Parse 2.0 | 5.7% | 7.7% | 96.8% | 75 | 14 (one table row shifted) | ~7 s | 3.4 GB model + PyTorch |
| Tesseract best, native scan resolution | 7.0% | 12.1% | 90.8% | 64 | 14 (1″·98 read as 1°98) | ~2 s CPU | 15 MB |
| Tesseract fast, native scan resolution | 7.0% | 11.5% | 91.2% | 63 | not run | ~2 s CPU | none |
| **OSII toolbox.tesseract-opencv (current route)** | 8.2% | 14.6% | 89.0% | 61 | 13 (3000 read as 8000; "2½ ft" read as "24 ft") | ~2.6 s | none |
| Gemma 4 26B vision, whole page | 9.0% | 12.4% | 94.0% | 60 | 11 (fluent wrong text on dense pages) | ~54 s | none |
| Tesseract best, 300 dpi render | 12.8% | 18.4% | 87.1% | 56 | not run | ~2 s | 15 MB |
| IBM Granite Docling 258M (Ollama) | 18.6% | 20.9% | 80.5% | 51 | not run (drops table contents) | ~4 s | 0.5 GB |
| OSII local.tesseract-page-ocr, 200 dpi | 19.9% | 23.9% | 81.3% | 57 | 11 (blank on Hopkinson) | ~1.8 s | none |
| OSII Tika | 24.4% | 29.1% | 77.7% | 46 | 11 (blank on Hopkinson, Molesworth) | ~3.3 s | none |
| IBM Granite Vision 3.2 2B (Ollama) | 74.8% | 79.7% | 56.0% | 34 | not run (summarizes instead of transcribing) | ~20 s | 2.4 GB |

Notes:
- **Gemma on whole pages invents plausible text on dense pages.** Examples: "one-eighth" became "one-fourth", "250 lbs ... 12000" became "20 pounds per square inch ... 1200", and "planed" became "placed". Cutting the page into strips fixes most of this. On strips its remaining errors are numbers: dropped raised decimals ("265" for 2·65, "5.34" for ·534), 2.963 read as 2.663, and 10⁵ read as 10⁶.
- **Nemotron** keeps raised decimals and page layout, and returns bounding boxes. On one table it shifted a row (Fizeau got Römer's value).
- **OSII's page-OCR renders at 200 dpi.** That is too low for the small or low-resolution scans, and it returned nothing for Hopkinson's 630×944 color page.
- **OSII stores multi-segment extractions with no separator between segments.** This cost little on these pages, about 0.3% character error.
- **Licenses:**
  - Gemma 4 (Google): Apache 2.0.
  - Nemotron Parse 2.0 (NVIDIA): OpenMDW-1.1, which grants use "without restriction". Its C-RADIO encoder code is Apache 2.0.
  - Tesseract and tessdata_best (Google lineage): Apache 2.0.
  - Granite (IBM): Apache 2.0.
- **Excluded, not tested:**
  - Chinese origin: PaddleOCR-VL, dots.mocr, Ovis, DeepSeek-OCR, and olmOCR, which is built on Qwen2.5-VL.
  - Restricted licenses: Surya/Marker (license limits), Nougat (non-commercial), and Llama-based models (AUP excludes military use).
  - OCRmyPDF: a Tesseract wrapper; its main author appears to be Canadian (not verified).
  - Florence-2 (Microsoft, MIT): its short output limit doesn't fit full pages.
