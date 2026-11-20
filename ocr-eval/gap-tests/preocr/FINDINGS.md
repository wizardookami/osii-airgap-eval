OCR-before-ingest test, 2026-11-20 18:19 UTC
- Built outside OSII: the 12 evaluation pages, each OCR'd by the Nemotron server at 300 dpi; the text was placed as an invisible layer (DejaVu Sans) over the original page image with PyMuPDF. 84.8 s for 12 pages (~7 s/page, same as inside OSII). File textbook-sample-preocr.pdf, 1.5 MB.
- Uploaded through /api/uploads and ingested with a per-run override {".pdf": "local.native-text"} (saved routes untouched). OSII extraction: 0.72 s for 12 pages, one segment per page, made primary, embedded.
- Scores (score.py vs hand-checked refs): native text from the layer CER 6.5%, WER 7.8%, word recall 96.5%, facts 77/79; identical to the Nemotron text it was built from (only silb-115 0.020 -> 0.023).
- First attempt with the built-in Helvetica font turned curly apostrophes into "?" (sun's -> sun?s); an OCR service must embed a Unicode font.
- Routing note: OSII picks extractors by file extension only. With .pdf routed to banyan.nemotron-parse, a PDF that already has text is OCR'd again; the default route (local.native-text -> tika fallback) is what lets text PDFs skip OCR.
