# Textbook QA hand grades (2026-11-20)

Questions: textbook_qa.py. Grounded excerpts are OSII's own OCR text (toolbox.tesseract-opencv), 12k characters around the answer.
Settings: temperature 0, num_ctx 32768, num_predict 8192. 1 = correct, ½ = partly right, 0 = wrong.

| Question | Gemma no-think | Gemma think | gpt-oss 20b | Granite 30b |
|---|---|---|---|---|
| silb-sobral (1.75″ vs 1.98″) | 1 | 1 | 1 | 1 |
| silb-sobral-error (13%, not within 6%) | 0 (said "within") | 1 | 1 | 0 (said "within") |
| silb-mercury (43″, Seeliger) | 1 | 1 | 1 | 1 |
| chute-fusion (4,500 cal) | 1 | 1 | 1 | 1 |
| twiss-sound (343.7 m/s; OCR "60 $™") | 0 (60 m/s per °C, 451.7) | 1 | 1 | 1 |
| kaye-copper (8.93, 89.3 g; OCR "8°93") | 1 | 1 | 1 | 1 |
| kaye-light (186,326 mi/s) | 1 | 1 | 1 | 1 |
| friz-water (62.5, convenience) | 1 | 1 | 1 | 1 |
| friz-dam (4,500 lb; 18,000 ft-lb) | 0 (moment 21,600) | 1 | 1 | 1 |
| godf-base (¼ and ⅛ give 4 in, 2 in) | 1 | 1 | 1 | 1 |
| godf-bend (43,000 lb, 6–7 rivets) | 1 | 1 | 1 | 1 |
| hopk-trowbridge (76%, below normal speed) | 1 | 1 | ½ (added wrong reasoning) | 1 |
| hopk-table (90%, 0.28 hp) | 1 | 1 | 1 | 1 |
| mole-pump (20% + 50–60% = 70–80%; very noisy OCR) | 1 | 1 | 1 | 0 ("Not stated") |
| peck-barometer (excerpt gives only 30 in; pressure not in excerpt) | 1 | 1 | 0 ("Not stated") | ½ (added 14.7 psi from outside the excerpt) |
| **Grounded total /15** | **12** | **15** | **13.5** | **12.5** |
| Traps /2 | 2 | 2 | 2 | 2 |
| Closed-book /7 | 7 | 7 | 7 | 7 |
| Time for all 24 | 51 s | 330 s | 111 s | 180 s |

Notes:
- The peck-barometer anchor matched a later passage than intended, one that gives only "30 inches". Graded on what that excerpt contains.
- Auto-grader "BAD" marks on silb-sobral, chute-fusion, kaye-light, godf-bend, cb-circuit and cb-hydro were formatting only (LaTeX, thin spaces, rounding).

AFI rerun with Gemma no-think (results/gemma4_26b_nothink): 11/11 QA. Summaries took 16 / 36 / 59 s, against 68 / 120 / 180 s with thinking on.
