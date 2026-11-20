"""Score OCR outputs in out/<method>/<page>.txt against ref/<page>.txt.

Metrics (after the same normalization for both sides):
  CER   character error rate (edit distance / reference length), lower is better
  WER   word error rate, lower is better
  WREC  word recall: share of reference words present anywhere in the output (order-free; what search sees)
  FACTS share of key facts (answer strings and table name->value pairs) found
"""
import json, re, sys, unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"<[^>]{1,40}>", " ", s)                      # doctags / html tags
    s = re.sub(r"\\(frac|sqrt|text|mathrm|left|right|cdot|times|quad)", " ", s)
    s = s.replace("⁄", "/")
    for a, b in {"’": "'", "‘": "'", "`": "'", "“": '"', "”": '"', "„": '"', "—": "-", "–": "-", "‒": "-", "−": "-",
                 "·": ".", "×": "x", "″": '"', "′": "'", "ſ": "s", "æ": "ae", "Æ": "AE"}.items():
        s = s.replace(a, b)
    s = re.sub(r"(?<=\d)['°](?=\d)", ".", s)                 # raised decimal point (2·65 printed/read as 2'65, 2°65)
    s = re.sub(r"-\s*\n\s*(?=[a-z])", "", s)                  # join hyphenated line breaks
    s = re.sub(r"[|*#$_{}\\^]", " ", s)                      # table bars, markdown, latex
    s = re.sub(r"(?:\.\s?){3,}", " ", s)                     # dot leaders
    s = re.sub(r"-{3,}", " ", s)
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def levenshtein(a, b) -> int:
    """Myers/Hyyro bit-parallel edit distance; works for str or list of tokens."""
    if not a:
        return len(b)
    if not b:
        return len(a)
    peq = {}
    for i, c in enumerate(a):
        peq[c] = peq.get(c, 0) | (1 << i)
    m = len(a)
    mask, last = (1 << m) - 1, 1 << (m - 1)
    pv, mv, score = mask, 0, m
    for c in b:
        eq = peq.get(c, 0)
        xv = eq | mv
        xh = (((eq & pv) + pv) ^ pv) | eq
        ph = mv | (~(xh | pv) & mask)
        mh = pv & xh
        if ph & last:
            score += 1
        elif mh & last:
            score -= 1
        ph = ((ph << 1) | 1) & mask
        mh = (mh << 1) & mask
        pv = mh | (~(xv | ph) & mask)
        mv = ph & xv
    return score


def words(s):
    return re.findall(r"[a-z0-9]+(?:[.,/'][a-z0-9]+)*", s)


# Key facts per page: plain strings, or (name, value) pairs that must appear with the value
# within 40 characters after the name.
FACTS = {
    "silb-115": ["1.98", "1.75", "sobral", "may 29", "six per cent", "principe"],
    "silb-112": ["43", "seeliger", "jeffreys", "venus", "de sitter"],
    "chute-298": ["80 calories", "200 gm", "500 gm", "60° c", "20° c", "caloric"],
    "twiss-362": ["331.7", "sounding board", "longitudinal", "square of the amplitude"],
    "laby-33": [("copper", "8.93"), ("gold", "19.32"), ("iron (pure)", "7.86"), ("lead", "11.37"), ("silver", "10.5"),
                ("aluminium", "2.65"), ("mercury", "13.56"), ("platinum", "21.50"), ("tin", "7.29"), ("nickel", "8.9"),
                ("zinc", "7.1"), ("tungsten", "17"), ("steel", "7.7"), ("ebony", "1.1")],
    "laby-82": ["186,326", "2.9986", ("michelson, 1879", None), ("fizeau", "1849"), ("foucault", "1862"),
                ("water", "1.330"), ("blondlot", None), ("rowland", "1889")],
    "friz-32": ["62.4", "62.5", "16 cubic feet", "1000 pounds", "overturn"],
    "godf-63": ["one-fourth", "one-eighth", "250 lbs", "12000", "3000", "ten times", "five times"],
    "godf-75": ["43,000", "16,000", "20°", "one-third", "six or seven rivets", "absurdity"],
    "hopk-28": ["0.21", "0.28", "720", "90 per cent", "experiments 14, 15, and 16", "commutator"],
    "mole-297": ["20 per cent", "50 or 60", "70 or 80", "4752000", "762088", ".00545", ".034"],
    "peck-119": ["30 inches", "15 lbs", "fig. 75", "torricelli", "atmosphere"],
}


def fact_hits(page, text):
    hits = []
    for f in FACTS.get(page, []):
        if isinstance(f, tuple):
            name, value = f
            if value is None:
                ok = name in text
            else:
                ok = any(value in text[m.end(): m.end() + 40] for m in re.finditer(re.escape(name), text))
        else:
            ok = norm(f) in text
        hits.append(ok)
    return hits


def score_method(method):
    rows = {}
    for ref_file in sorted((ROOT / "ref").glob("*.txt")):
        page = ref_file.stem
        out_file = ROOT / "out" / method / f"{page}.txt"
        r = norm(ref_file.read_text())
        h = norm(out_file.read_text(errors="replace")) if out_file.exists() else ""
        rw, hw = words(r), words(h)
        hc = Counter(hw)
        rec = sum(min(c, hc[w]) for w, c in Counter(rw).items()) / max(1, len(rw))
        facts = fact_hits(page, h)
        meta = {}
        mf = ROOT / "out" / method / f"{page}.meta.json"
        if mf.exists():
            try:
                meta = json.loads(mf.read_text())
            except ValueError:
                pass
        rows[page] = {"cer": levenshtein(r, h) / len(r), "wer": levenshtein(rw, hw) / max(1, len(rw)),
                      "wrec": rec, "facts": sum(facts), "facts_n": len(facts), "seconds": meta.get("seconds"),
                      "empty": not h}
    return rows


if __name__ == "__main__":
    methods = sys.argv[1:] or sorted(p.name for p in (ROOT / "out").iterdir() if p.is_dir())
    results = {m: score_method(m) for m in methods}
    (ROOT / "scores.json").write_text(json.dumps(results, indent=1))
    pages = sorted(next(iter(results.values())))
    print(f"{'method':28} {'CER':>6} {'WER':>6} {'WREC':>6} {'FACTS':>7} {'secs':>6}  empty")
    for m, rows in sorted(results.items(), key=lambda kv: sum(r["cer"] for r in kv[1].values())):
        n = len(rows)
        cer = sum(min(1, r["cer"]) for r in rows.values()) / n
        wer = sum(min(1, r["wer"]) for r in rows.values()) / n
        wrec = sum(r["wrec"] for r in rows.values()) / n
        fh, fn = sum(r["facts"] for r in rows.values()), sum(r["facts_n"] for r in rows.values())
        secs = [r["seconds"] for r in rows.values() if r["seconds"] is not None]
        empty = [p for p, r in rows.items() if r["empty"]]
        print(f"{m:28} {cer:6.3f} {wer:6.3f} {wrec:6.3f} {fh:3}/{fn:<3} {(sum(secs) if secs else 0):6.0f}  {','.join(empty)}")
    print()
    print("CER per page (capped at 1.0):")
    print(f"{'method':28} " + " ".join(f"{p[:9]:>9}" for p in pages))
    for m, rows in sorted(results.items(), key=lambda kv: sum(r["cer"] for r in kv[1].values())):
        print(f"{m:28} " + " ".join(f"{min(1, rows[p]['cer']):9.3f}" for p in pages))
