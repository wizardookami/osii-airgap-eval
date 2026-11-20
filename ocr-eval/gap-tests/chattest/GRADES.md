End-to-end chat test, Frizell (Water-Power, 1903, 621 pages), 2026-11-20 18:22-18:33 UTC
OSII /api/chat, scope = the Frizell object, gemma4:26b think=false, CHAT_MAX_RESULTS default 8 (and top_k 20). Re-embedded after each primary switch (10-35 s).
Hand grades (1 / ½ / 0); answers checked against page images.

| Question (PDF page, kind)                     | Tess 8 | Nemo 8 | Tess 20 | Nemo 20 |
| water-weight (32, earlier set)                | 0      | 0      | ½       | 0       |
| dam-pressure (32, earlier set)                | 1      | ½      | ½       | 1       |
| fifth-mile (26, Nemotron runaway page)        | 1      | 1      | 1       | 1       |
| table-24 (550, Nemotron dropped table)        | 0      | 0      | 0 ($73,440 wrong) | 0 |
| index-lowell (601, Tesseract empty page)      | 0      | 0 (369)| 0       | 0 (369) |
| weisbach (287, random)                        | ½      | 1      | ½       | 1       |
| holyoke-fall (386, random)                    | 1      | 1      | 1       | 1       |
| air-compress (432, random)                    | 1      | 0 (53,118 from Table 9) | 1 | 1 |
| air-powerhouse (485, random)                  | 1      | 1      | 1       | 1       |
| boston-pumping (534, random)                  | ½ (1.27) | ½    | ½ (1.3) | ½ (1.3) |
| trap-sarah (15, blank page Nemotron invented) | 1      | 0      | 1       | 0       |
| Total /11                                     | 7      | 5      | 7       | 6.5     |

Before the chat think fix: 5 of 11 Nemotron answers were [EMPTY_MODEL_OUTPUT] (osii/rag/generation.py calls Ollama directly without think=false; Gemma thinking used ~550 of the 900-token CHAT_MAX_TOKENS on a sample question).
Answer time after fix: 3-8 s per question (before: 5-45 s).
