# Selecting Resources for the Air-Gapped OSII System: Tests and Tradeoffs

Nov 20, 2026 · @Russell Mauldin

## Summary

These tests were run to decide which models, OCR tools and supporting files to carry to the air-gapped OSII system. All candidates are American in origin, with licenses that don't exclude government use. They ran November 18–20, 2026, on OSII commit 3e8054b, in an Iron Bank container built from the air-gap bundle.

- **Chat and summary model:** every candidate answered 11 of 11 questions on the instruction documents, so the choice is speed against reasoning and size.
  - Gemma 4 26B (18.7 GB) with thinking off was fastest, and scored 12 of 15 on textbook reasoning.
  - With thinking on, the same model scored 15 of 15 at about 6 times the time.
  - gpt-oss 20B (13.8 GB) scored 13.5 of 15 and is smaller.
- **OCR for scanned documents:** NVIDIA Nemotron Parse 2.0 was the most accurate practical OCR on the scanned textbooks. It had 5.7% character error, against 8.2% for the Tesseract route OSII ships with.
  - It adds about 10 GB to carry: a 3.4 GB model plus a 6.8 GB Python/CUDA environment.
  - It runs about 2.6 times slower per book, and it made up text on about 11 of 621 pages.
- **Effect on answers:** on one book, more accurate OCR did not produce better chat answers. Chat scored 7 of 11 with Tesseract text and 5–6.5 with Nemotron text, and most misses were passages chat search didn't find.
- **Where OCR can run:** OCR can be done before documents reach OSII with no loss of accuracy. OSII then ingested 12 pages in 0.7 s. The OCR tool could live outside OSII on the air-gapped system.
- **Settings to carry:** making these resources work in the container took settings and small code changes in 11 files. They are in a patch that can travel with the bundle (see Settings and changes).
- **Storage:** OSII keeps every duplicate upload, so disk use on the air-gapped system grows with repeat uploads.

## Candidate resources and what each would add

Each row is a resource that could go in the air-gap bundle. Sizes are on disk; results come from the sections below.

| Resource | Role | Size to carry | Hardware | Strengths in testing | Costs in testing |
| --- | --- | --- | --- | --- | --- |
| `gemma4:26b` (Ollama) | Chat and summaries | 18.7 GB | One GPU, about 24 GB at 32k context | Fastest with thinking off (AFI summaries 16–59 s); 15 of 15 on textbook reasoning with thinking on | 12 of 15 with thinking off; about 6 times slower with thinking on |
| `gpt-oss:20b` (Ollama) | Chat and summaries | 13.8 GB | One GPU | 13.5 of 15 on textbook reasoning; summaries 24–91 s | Added a formula that wasn't in one source |
| `granite4.1:30b` (Ollama) | Chat and summaries | 17.5 GB | More than 24 GB at 32k context; would fit on the 48 GB target card | 12.5 of 15 on textbook reasoning | Slowest here (62–322 s summaries) because it was split across two GPUs |
| `granite4.1:8b` (Ollama) | Chat and summaries | 5.3 GB | Small GPU | Smallest; 11 of 11 on AFI questions | Lost the main subject of AFI 1-1; wordy |
| `nomic-embed-text:v1.5` (Ollama) | Search embeddings | 0.3 GB | Any | Used for all tests | — |
| Tesseract (OSII routes) | OCR | Already in the Iron Bank image; best English model adds 15 MB | CPU | About 2–2.6 s per page; no invented text | 7.0–8.2% character error; can't read sideways or dense tables |
| Nemotron Parse 2.0 with its server | OCR | About 10 GB: 3.4 GB model, 6.8 GB Python/CUDA environment, server script | GPU, about 3 GB | 5.7% character error; reads tables, equations and raised decimals | About 7 s per page; invented text on blank pages, runaway and early-stop pages |
| Gemma 4 vision on page strips | OCR | Nothing extra (same model as chat) | Shares the chat GPU | Most accurate: 2.5% character error | About 12 s per page; strips can split figures; loads the chat GPU |
| IBM Granite Docling, Granite Vision | OCR | 0.5 GB, 2.4 GB | GPU | Small | 18.6% and 74.8% character error; dropped tables, summarized pages |
| `osii-test-changes.patch` | Settings and fixes | Under 1 MB | — | Needed for LAN access, long documents and Gemma thinking control | Must be reapplied to each new OSII version |

## Scope and test environment

All tests ran on one workstation in a container built from the air-gap bundle, not on the target Quadro RTX 8000.

| Item | What was used |
| --- | --- |
| OSII | sandialabs/OSII commit 3e8054b, installed offline with the air-gap bundle (Python 3.12.16, uv, Node 22, Tika 3.3.3) |
| Container | Iron Bank `tesseract-ocr/tesseract:5.5.4` (UBI 9) base, container `osii-test`, dashboard published on port 5173 |
| GPUs | NVIDIA RTX 3090 24 GB (Ollama models) and RTX 4070 Laptop 8 GB (Nemotron Parse) |
| Models | Ollama: `gemma4:26b`, `gpt-oss:20b`, `granite4.1:30b`, `granite4.1:8b`; embeddings `nomic-embed-text:v1.5` |
| OCR | OSII's Tesseract routes, Tika, NVIDIA Nemotron Parse 2.0 through OSII's Banyan module, Gemma 4 vision, IBM Granite Docling and Granite Vision |

**Model and license rule:** each model had to be American in origin, with a license that doesn't exclude government or military use.

| Model | Origin | License |
| --- | --- | --- |
| Gemma 4 | Google | Apache 2.0 |
| gpt-oss | OpenAI | Apache 2.0, plus a one-line use policy (comply with the law) |
| Granite 4.1, Granite Docling, Granite Vision | IBM | Apache 2.0 |
| Nemotron Parse 2.0 | NVIDIA | OpenMDW-1.1 (use without restriction); its C-RADIO encoder is Apache 2.0 |
| Tesseract and tessdata | Google lineage | Apache 2.0 |

Excluded without testing:

- **Use limits that exclude military use:** Llama.
- **Not American:** Qwen, DeepSeek, GLM, PaddleOCR-VL, dots.mocr, Ovis and olmOCR (built on Qwen) are Chinese. Mistral is French.
- **License limits:** Surya/Marker, and Nougat (non-commercial only).

The changes that let the dashboard be reached from the LAN are for testing only. They are not in the air-gap install documents.

## Test documents and why they were chosen

There were two document sets, both public and free to share. One matches the target instructional documents. The other matches the target scientific documents that have never been OCR'd.

| Set | Documents | Why chosen |
| --- | --- | --- |
| USAF instructions | 20 AFIs and DAFIs plus AFH 10-644, from the public e-Publishing site. Examples: AFI 1-1, AFI 17-130, DAFI 36-3003, DAFI 36-2110, DAFI 90-302. | Match the target instructional documents: numbered paragraphs, roles and responsibilities, acronyms. They are born-digital with a text layer, so they test summaries and question answering without OCR. AFI 17-130, AFI 1-1 and DAFI 36-3003 (short, medium, long) were used for the timed model comparison. |
| Other government documents | NIST Cybersecurity Framework 2.0, NIST AI Risk Management Framework 1.0, NIST SP 800-61r3, the US Constitution, and a scanned Bill of Rights | A wider mix of structured government text. The scanned Bill of Rights was a small first OCR check. |
| Scanned science and engineering textbooks | 10 books from 1870–1922 on the Internet Archive (Google Books scans), 154–758 pages each, about 4,600 pages in all | Match the target scientific documents that have no OCR text. Each page is an image only; the only text layer is Google's notice on page 1. They are in the public domain. Between them they cover equations, dense number tables, old typefaces, figures and low-resolution scans. |
| OCR evaluation pages | 12 pages taken from the 10 books | Small enough to check by hand. They include plain prose, old type, two dense tables, equations, small dense print, and one low-resolution color page (630 × 944 pixels). |

The 10 textbooks:

| Book | Year | Pages | What it tests |
| --- | --- | --- | --- |
| Silberstein, *The Theory of General Relativity and Gravitation* | 1922 | 154 | Equations, raised decimal points |
| Kaye & Laby, *Tables of Physical and Chemical Constants* | 1911 | 173 | Dense number tables |
| Gage, *Physical Laboratory Manual* | 1891 | 265 | Procedures, small tables |
| Hopkinson, *Original Papers on Dynamo Machinery* | 1893 | 268 | Low-resolution color scan, figures |
| Carhart & Chute, *Physics for High School Students* | 1907 | 466 | Textbook prose, figures |
| Mann & Twiss, *Physics* | 1910 | 489 | Textbook prose, worked examples |
| Ganot/Peck, *Introductory Course of Natural Philosophy* | 1870 | 517 | Old type, engravings, long book |
| Godfrey, *Structural Engineering* | 1907 | 517 | Engineering rules and numbers |
| Frizell, *Water-Power* | 1903 | 621 | Long book, calculations, sideways tables, blank pages |
| Molesworth, *Pocket-book of Useful Formulae* | 1886 | 758 | Very small dense print, longest book |

## Parameters tested and test methods

There were seven tests. Each one varied one thing and held the rest fixed. Answers were graded by hand against the source text or the page image: 1 = correct, ½ = partly right, 0 = wrong.

| Test | Parameters varied | Held fixed | Method and measures |
| --- | --- | --- | --- |
| 1. Model comparison on AFIs | Model: granite4.1:8b, gpt-oss:20b, granite4.1:30b, gemma4:26b with thinking on (4,000-token budget), gemma4:26b with thinking off | Temperature 0, context 32,768 tokens, same text | Summaries of 3 AFIs through OSII's model bridge, timed. 11 questions with answers in the text, including 2 trap questions whose answers aren't in the document. |
| 2. Model comparison on textbooks | Gemma no-think, Gemma think, gpt-oss:20b, granite4.1:30b | Temperature 0, context 32,768, output up to 8,192 tokens | 15 questions answered from a 12,000-character excerpt of OSII's OCR text, 2 trap questions, and 7 questions with no document (general knowledge). Hand-graded and timed. |
| 3. OCR comparison | OCR method (10 methods); page resolution (200 dpi, 300 dpi, native scan resolution); whole page vs page cut into 3 strips | The 12 evaluation pages | Scored against hand-checked reference text: character error rate, word error rate, share of reference words found, and 79 key facts (numbers, names, table values). 15 questions answered by one fixed model (Gemma no-think) from each method's text. Time per page. |
| 4. Full-book OCR in OSII | Extractor: `toolbox.tesseract-opencv` vs Banyan with Nemotron Parse at 300 dpi | Same books and summary model | OSII run times per book. A page-by-page check of Frizell's 621 pages against Tesseract, with suspect pages checked against the scan. |
| 5. OCR before upload | Text supplied in the PDF vs OCR inside OSII | The 12 evaluation pages, Nemotron OCR | Nemotron OCR'd each page outside OSII, and the text was added as an invisible layer over the page image. OSII then ingested the PDF with its plain-text extractor. Time and accuracy scores as in test 3. |
| 6. Duplicate upload | Same file uploaded 3 times | Scanned Bill of Rights PDF | Files saved to disk, whether OCR ran again, what the catalog stores, and what the file list shows. |
| 7. End-to-end chat | Frizell's main text (Tesseract or Nemotron); passages per answer (OSII default 8, or 20) | gemma4:26b with thinking off, chat limited to the Frizell document | 11 questions through OSII's own chat, re-embedding after each text switch. Includes questions on pages where one OCR method failed, and 1 trap about text Nemotron invented. |

## Results: model comparison

Any of the tested language models would handle the instruction documents. Every one got the AFI questions right. They differ on speed, summary quality, reasoning over textbook material, and how much GPU memory they need. That decides which one, or which pair, is worth carrying.

**AFI summaries and questions (test 1):**

| Model | Summary time, s (AFI 17-130 / AFI 1-1 / DAFI 36-3003) | Questions /11 | Notes |
| --- | --- | --- | --- |
| gemma4:26b, thinking off | 16 / 36 / 59 | 11 | Fastest; weakest on multi-step textbook reasoning (test 2) |
| granite4.1:8b | 21 / 49 / 91 | 11 | Lost AFI 1-1's main subject and title; wrote "OSINT" for OSI; wordy |
| gpt-oss:20b | 24 / 68 / 91 | 11 | One fraction graded by hand; one added formula not in the text |
| gemma4:26b, thinking on | 68 / 120 / 180 | 11 | Best summaries. With OSII's default 1,200-token budget, thinking used it all and returned empty summaries; needed 4,000. |
| granite4.1:30b | 62 / 192 / 322 | 11 | Too large for one 24 GB card at 32k context; split across both GPUs at about 20 tokens/s |

**Textbook reasoning (test 2):**

| Model | From the excerpt /15 | Traps /2 | General knowledge /7 | Time for all 24 | Misses |
| --- | --- | --- | --- | --- | --- |
| Gemma, thinking on | 15 | 2 | 7 | 330 s | none |
| gpt-oss:20b | 13.5 | 2 | 7 | 111 s | Said "not stated" for a barometer answer; added wrong reasoning to one |
| granite4.1:30b | 12.5 | 2 | 7 | 180 s | Wrong on Sobral error; "not stated" on Molesworth; added an outside fact |
| Gemma, thinking off | 12 | 2 | 7 | 51 s | Said 13% error was "within" 6%; carried a garbled OCR number into the speed of sound; dam moment 21,600 instead of 18,000 |

- **What the misses were:** most no-think misses were multi-step arithmetic, or reasoning over OCR errors ("8°93" for 8·93, "60 $™" for a garbled unit). Thinking fixed all three, at about 6 times the time.
- **OCR in the excerpts:** the excerpts were OSII's own OCR text. This is what led to the OCR tests below.
- **What OSII chat reads:** chat searches only the extracted text, in chunks. It never reads the summaries (synthesis), so summary quality doesn't affect chat answers.

## Results: OCR, ingestion and chat

These tests compare the OCR options that could be carried, and where OCR could run on the air-gapped system. Nemotron Parse read pages most accurately among the practical options. On one book, that accuracy did not lead to better chat answers, because chat search missed passages and Nemotron's invented text was indexed.

### OCR comparison on 12 pages (test 3)

| Method | Char error | Word error | Words found | Key facts /79 | Questions /15 | Time per page |
| --- | --- | --- | --- | --- | --- | --- |
| Gemma 4 26B vision, page cut into 3 strips | 2.5% | 4.0% | 98.4% | 76 | 15 | \~12 s |
| Nemotron Parse 2.0, direct | 5.7% | 7.7% | 96.8% | 75 | 14 | \~7 s |
| Nemotron Parse through OSII's Banyan at 300 dpi | 6.4% | 7.7% | — | 77 | 14 | \~7 s |
| Tesseract best model, native scan resolution | 7.0% | 12.1% | 90.8% | 64 | 14 | \~2 s |
| OSII `toolbox.tesseract-opencv` (OSII's PDF route before testing) | 8.2% | 14.6% | 89.0% | 61 | 13 | \~2.6 s |
| Gemma 4 26B vision, whole page | 9.0% | 12.4% | 94.0% | 60 | 11 | \~54 s |
| Tesseract best model, 300 dpi | 12.8% | 18.4% | 87.1% | 56 | not run | \~2 s |
| IBM Granite Docling 258M | 18.6% | 20.9% | 80.5% | 51 | not run | \~4 s |
| OSII `local.tesseract-page-ocr`, 200 dpi | 19.9% | 23.9% | 81.3% | 57 | 11 | \~1.8 s |
| OSII Tika | 24.4% | 29.1% | 77.7% | 46 | 11 | \~3.3 s |
| IBM Granite Vision 3.2 2B | 74.8% | 79.7% | 56.0% | 34 | not run | \~20 s |

- **Gemma strips:** most accurate, but cuts can split figures and table headers. On whole pages Gemma invented fluent text on dense pages ("one-eighth" became "one-fourth"). It also takes about twice as long per page as Nemotron.
- **Nemotron:** keeps raised decimal points and layout, returns block positions, and outputs tables as rows. On one table it shifted a row (Fizeau got Römer's value).
- **Granite models:** Granite Docling dropped table contents. Granite Vision summarized instead of transcribing.
- **Resolution:** OSII's page OCR renders at 200 dpi, which is too low for small print. It returned nothing for the low-resolution Hopkinson page.

### Full books in OSII (test 4)

| Book | Pages | `tesseract-opencv` | Banyan + Nemotron |
| --- | --- | --- | --- |
| Silberstein | 154 | 537 s (9 min) | 1,163 s (19 min) |
| Frizell | 621 | 2,306 s (38 min) | 5,951 s (99 min) |

Times include OSII's summary step. Before the timeout fix, the 517-page Peck book failed on every extractor ("timed out" at 120 s); after it, Peck took 1,547 s with Tesseract. The other eight books were not re-run with Nemotron; the run was cancelled to save time.

Frizell page-by-page check, Nemotron against Tesseract:

- **Coverage:** 617 of 621 pages have text, and 85 tables came out as rows. The 4 empty pages are front matter, such as the library bookplate.
- **Tables Tesseract couldn't read:** Nemotron read the sideways monthly tables on pages 538–547. Tesseract returned about 25 characters per page there. Some repeated values on page 544 need checking against the scan.
- **Blank pages:** on pages 15, 93 and 605, Nemotron invented whole tables ("Sarah M.", dates 2018–2045).
- **Runaway output on page 26:** midway down a page of calculations, Nemotron invented a 13,500-character figure caption that repeats in a loop. The real lines below it are lost.
- **Pages that stop early:** on pages 36, 85, 120, 199, 204, 474 and 550, the text ends about a quarter of the way down. Table 24 on page 550 is missing. A slightly different render of page 550 came back complete, so retrying a page would likely recover these.

### OCR before upload (test 5)

- **Building the file:** Nemotron OCR'd the 12 pages outside OSII in 85 s, and the text went in as an invisible layer under each page image.
- **Ingestion:** OSII ingested the file with its plain-text extractor in 0.7 s, with no OCR inside OSII.
- **Accuracy:** 6.5% character error and 77 of 79 key facts, the same as the Nemotron text the layer was built from. Nothing was lost in the handoff.
- **Font:** the first build used the PDF's built-in Helvetica, which turned curly apostrophes into "?". The text layer needs a Unicode font.
- **Routing caveat:** OSII picks an extractor by file extension only. Once `.pdf` is routed to OCR, a PDF that already has text is OCR'd again. This test used a one-run extractor override.

### Duplicate upload and disk use (test 6)

- **Storage:** all 3 uploads were accepted with no warning and saved as separate files: `4e5b33f2c9ed-`, `a58fc2e320ab-` and `824ec5218e14-scanned-bill-of-rights.pdf`.
- **Processing:** OSII skipped OCR on the copies ("a primary extraction already exists") because the catalog keys documents by content hash.
- **Disk use:** the uploads folder holds 50 files for 38 documents. The 10 textbooks are stored as 22 copies, 335 MB.
- **Names in the file list:** Browse shows one entry per document under the stored name, including the random prefix. "Name (A–Z)" sorts by that prefix, not the title.
- **Which copy the catalog points to:** it depends on which copy was processed last. For Peck, the catalog shows one copy while the latest run used another.

### End-to-end chat on Frizell (test 7)

| Question (PDF page, kind) | Tesseract, 8 passages | Nemotron, 8 | Tesseract, 20 | Nemotron, 20 |
| --- | --- | --- | --- | --- |
| Weight of water and why (32) | 0 | 0 | ½ | 0 |
| Dam pressure and moment (32) | 1 | ½ | ½ | 1 |
| Fall in fifth mile (26, Nemotron runaway page) | 1 | 1 | 1 | 1 |
| Table 24 averages (550, Nemotron dropped table) | 0 | 0 | 0 | 0 |
| Index page for Lowell dam (601, Tesseract empty page) | 0 | 0 | 0 | 0 |
| Weisbach friction coefficient (287) | ½ | 1 | ½ | 1 |
| Holyoke total and working fall (386) | 1 | 1 | 1 | 1 |
| Air compression foot-pounds (432) | 1 | 0 | 1 | 1 |
| Compressed-air power-houses (485) | 1 | 1 | 1 | 1 |
| Boston pumping cost (534) | ½ | ½ | ½ | ½ |
| Trap: "Sarah M." (15, blank page) | 1 | 0 | 1 | 0 |
| **Total /11** | **7** | **5** | **7** | **6.5** |

- **Chat search:** on 3 questions, both texts failed at both passage counts. The answer page was never among the passages, even with 20.
- **Invented text:** with Nemotron text, chat presented the invented "Sarah M." table as fact.
- **Table mix-up:** with Nemotron at 8 passages, chat took a value from the wrong table on page 431.
- **Setting needed for chat:** before the thinking setting reached chat, 5 of 11 chat answers came back empty (`[EMPTY_MODEL_OUTPUT]`; see Settings and changes, item 7). Once it did, answers took 3–8 s.
- **Sample size:** this is one book and 11 questions.

## Settings and changes needed to run these resources

Getting the candidate resources to work together in the container took the 20 items below.

- **The patch:** 12 are settings or small code changes. They are in `osii-test-changes.patch`, which covers 11 files and can be carried in the bundle. Most add an environment variable whose default keeps OSII's standard behavior.
- **The rest:** the other items are notes on behavior to expect, or requests to raise with the OSII developers.

| # | What came up | Effect on testing | How it was handled in testing | For the air-gapped system, or to raise with developers |
| --- | --- | --- | --- | --- |
| 1 | Services bind only to 127.0.0.1 | Dashboard and API couldn't be reached from outside the container, even with Docker port publishing | Changed to 0.0.0.0 (test only) | Add an `OSII_BIND_HOST` setting, default 127.0.0.1, used for every `--host` in `scripts/dev_stack.py` (6 places plus `MCP_HOST`) and in `tika_adapter/runtime.py` |
| 2 | Dashboard dev server rejects host names other than localhost | 403 when opened by machine name | `allowedHosts: true` in `vite.config.ts` | Read the allowed host list from a setting, for example `OSII_DASHBOARD_ALLOWED_HOSTS` |
| 3 | API accepts requests only from a localhost origin | "Only the local dashboard may access this API" on Start Background Scan | Added `OSII_ALLOWED_ORIGIN_HOSTS`, a comma list, in `osii/volume/api.py` | Keep the setting; localhost stays allowed by default |
| 4 | Fixed timeouts on model calls: 120 s in the processor client, 180 s per bridge call to Ollama | Summaries of long documents fell back to an extractive preview ("ollama.synthesizer: timed out") | `OSII_SYNTHESIS_TIMEOUT_SECONDS` (1800) in `osii/processors/remote.py`; `OSII_MODEL_CALL_TIMEOUT_SECONDS` (900) for all 7 calls in `model-provider-bridge/app/main.py` | Keep both settings, documented. A larger model on the target GPU will need them. |
| 5 | Fixed 120 s timeout on extraction | The 517-page Peck book failed on every extractor | `OSII_EXTRACTION_TIMEOUT_SECONDS` (7200) in `remote.py` | Keep the setting; long-term, report progress per page instead of one blocking call |
| 6 | Thinking models spend the output budget on thinking (summaries) | Gemma 4 returned empty summaries at the default 1,200 tokens | `OSII_OLLAMA_THINK=false` sent as Ollama's `think` flag in the bridge's 3 Ollama payloads | Keep the setting, per model if possible |
| 7 | Chat calls Ollama directly and ignores the thinking setting | 5 of 11 chat answers came back as `[EMPTY_MODEL_OUTPUT]`; Gemma used about 550 of the 900-token chat budget thinking | Same `OSII_OLLAMA_THINK` read in `osii/rag/generation.py` | Send chat through the bridge, or share one Ollama client. This file also has its own fixed 120 s timeout. |
| 8 | OCR text blocks are joined with no separator | Words at block edges ran together; about 0.3% extra character error on the 12 pages | `\n\n` between segments in `remote.py` and `text_separator` in `extraction_variants.py` | Make the separator part of the extraction commit, outside segment spans |
| 9 | Banyan module fails to start in the Iron Bank image | OpenCV needs `libxcb.so.1`, which the image lacks. Switching to headless OpenCV broke the offline `uv sync` at `make dev`. | Load the OpenCV-dependent code only when used, in `nemoparse_processor.py` | Depend on `opencv-python-headless` in the module lock, or keep the lazy imports |
| 10 | Banyan renders PDF pages at a fixed 200 dpi | Small print misread (43,000 read as 48,000) and Molesworth facts lost | `BANYAN_PDF_DPI` setting, 300 in testing (`pdf_to_image.py`) | Keep the setting; default 300 for scans |
| 11 | Banyan renders every page into memory before OCR | A 758-page book would need about 19 GB of RAM | Pages rendered and sent one at a time (generator) | Keep the streaming version |
| 12 | Banyan has no Nemotron server for an offline site | NVIDIA's hosted API isn't usable offline. NIM needs an NGC registry pull and possibly an NVIDIA AI Enterprise license. OSII's adapter had only been tested with mocked output. | Wrote `nemotron-parse-server`, about 120 lines, running the model with Transformers. It maps coordinates from the model's 1664 × 2048 input space to 0–1 page coordinates, outputs tables as markdown, and blanks chart text. | Ship or document a self-hosted endpoint, and test the adapter against real model output |
| 13 | Nemotron invents text on blank pages, runs away, and stops early | Frizell: 3 invented tables, 1 runaway block of 13,500 characters, 7 pages cut short. Chat repeated the invented table. | Not handled; noted for page checks | Skip near-blank pages before OCR, cap repeated output, retry a page whose text ends high on the page, fall back to Tesseract |
| 14 | "Next segments" in Grounded text jumps back | With a segment selected, paging returned to the selected segment's page | Jump only when the selection changes (`GroundedSegmentEditor.tsx`) | Apply the patch |
| 15 | Every duplicate upload is stored | 22 copies of 10 books (335 MB); the catalog points at whichever copy was processed last | None | Plan disk space for repeats; hash on upload (Options, item 4) |
| 16 | Random 12-character prefix shown as the file name | File list sorted by prefix, and names hard to read | None | Original-name table (Options, item 3) |
| 17 | Extractors chosen by file extension only | Routing `.pdf` to OCR re-OCRs PDFs that already have text, or skips OCR on scans | One-run override in the test | Route by content: plain text first, OCR only pages with no text layer |
| 18 | Cancelling a run skips embedding for files already done | Frizell finished OCR but wasn't searchable in chat until re-run | Re-ran the file with embeddings | Embed completed items when a run is cancelled |
| 19 | Saving extractor routes warns about extractors that exist | Route save showed "not present in the extractor registry" for valid extractors, because it checks the old `config/extractors.toml` | Ignored (warnings are harmless) | Validate routes against the live registry |
| 20 | Models chosen in Setup silently override `.env` | `osii-data/config/models.toml` wins over the `OLLAMA_*` settings in `.env`, which confused model switching | None needed once understood | Show the active source of each model setting in Setup |

Also noted, no change needed:

- **"Semantic index is incompatible" message:** this appears on a new library before its first index exists. It cleared once the index was built.
- **Restarting OSII in the container:** the image has no `ps` or `pkill`, so restarting OSII uses the process group from `/proc`.

## Options for the move and requests for developers

These options would reduce what has to be patched, carried and maintained on the air-gapped system. Items 1–4 are changes to request from the OSII developers, and the tests above support each one. Items 5–7 are options that came out of the testing.

1. **Make deployment settings configurable.** Issues 1–7 and 10 were all values written into the code: bind address, allowed hosts and origins, four separate timeouts, the thinking flag, and render resolution.
   - Give each one an environment variable or config entry whose default keeps today's behavior.
   - List them all in one documented settings file.
   - Use one setting per concern rather than one per call site. Today the chat path has its own timeout and thinking behavior, separate from the bridge's.
2. **Move OCR out of OSII into separate OCR services.** OCR is by far the slowest step (99 of Frizell's minutes), and it needs its own GPU and its own failure handling.
   - Test 5 showed the handoff is lossless. A service can return a PDF with a text layer, or OSII's segment format with page and position. OSII then ingests in under a second.
   - Services can be swapped or run side by side: Tesseract on CPU for clean scans, Nemotron on a GPU for tables and equations.
   - Each service can run its own page checks (blank pages, runaway output, early stops) before text reaches the index.
   - OSII needs content-based routing for this (issue 17): use the existing text layer when present, and OCR only pages without one.
3. **Keep original file names in a table instead of the UUID-style prefix.**
   - Store each upload under an internal ID or its content hash.
   - Record the original file name, upload time and size in a table, together with the stored path and hash.
   - Show and sort by the original name in the dashboard, citations and chat.
   - When two different files share a name, show both with their dates, not a prefix.
4. **Hash each file on upload and check it against existing files.**
   - OSII already identifies documents by SHA-256, but only after storing a new copy.
   - Compute the hash while the upload streams in. If it matches, don't store a second copy. Tell the user the file is already in the library under its original name and link to it.
   - Optionally, add the new name as an alias or add the file to the chosen collection.
5. **Check OCR quality per page before indexing** (issue 13). Skip blank pages, cut off repeated output, retry pages that end early, and fall back to a second engine. Mark low-confidence pages so chat can note them.
6. **Improve chat search before investing more in OCR accuracy.** In test 7, 3 of 11 answers were missed with either OCR text because the right passage was never found.
   - Index pages and tables need chunking that keeps rows and headings together.
   - Search should be tested on questions about numbers in tables.
7. **Small fixes:**
   - Embed finished files when a run is cancelled (issue 18).
   - Validate routes against the live registry (issue 19).
   - Show which model settings are active (issue 20).
   - Auto-start and health-check any external OCR server with `make dev`.

## Limitations and data not collected

The results are directional: sample sizes are small, and none of the tests ran on the target hardware.

- **Hardware:** all timings come from an RTX 3090 and an RTX 4070 Laptop GPU, not the target Quadro RTX 8000 (48 GB). There, Granite 30B would fit on one card, and Nemotron would share the card with Ollama.
- **Sample sizes:** 12 OCR pages, 11 AFI questions, 15 textbook questions, and 11 chat questions on one book. Differences of 1–2 points are within noise.
- **Grading:** one reviewer graded by hand. The OCR reference text started from Tesseract drafts and was corrected against the page images, so any bias favors Tesseract.
- **Full books:** only Frizell and Silberstein were run with Nemotron. The other 8 books still have Tesseract text.
- **Not tested:**
  - many users at once
  - Podman
  - the full install inside `/srv/osii` on the air-gapped machine

## Appendix: where the files are

Paths are relative to the root of this repository.

| What | Path |
| --- | --- |
| Settings and code changes to carry with the bundle (patch) | `test-container/osii-test-changes.patch` |
| Changed files, ready to copy | `test-container/changed-files/` |
| Test container build and settings | `test-container/setup.sh` |
| Nemotron Parse server, run script and notes | `nemotron-parse-server/` (`server.py`, `run.sh`, `README.md`) |
| OCR comparison: pages, reference text, outputs, scoring | `ocr-eval/` (`RESULTS.md`, `score.py`, `ocr_qa.py`, `ref/`, `out/`) |
| Model comparison scripts and results | `model-compare/` (`compare.py`, `textbook_qa.py`, `results/`, `results-textbooks/GRADES.md`) |
| AFI download links | `test-docs/afi/afi-urls.txt` and `test-docs/SOURCES.md` |
| Scanned textbooks (download links) | `test-docs/SOURCES.md` |
| NIST documents and Constitution (download links) | `test-docs/SOURCES.md` |
| Air-gap download and install plan | `airgap-install/OSII-AIRGAP-PLAN.txt` and `airgap-install/premade/` |

Tests 5–7 (OCR before upload, duplicate upload, end-to-end chat), with scripts, raw answers and grades, are in `ocr-eval/gap-tests/`. The same folder holds the Frizell page-by-page comparison.
