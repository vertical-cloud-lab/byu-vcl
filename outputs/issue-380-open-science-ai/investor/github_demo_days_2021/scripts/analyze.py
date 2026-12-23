"""Theme coverage, chapter table and transcript cross-check for GitHub's Demo Days video 3WKcYYatWO4.

Inputs are files on the runner that are not committed (see ../README.md):
  whisper JSONL from transcribe.py, YouTube's automatic captions as segments (json3_to_segments.py).
Outputs (committed): data/themes_by_minute.csv, data/themes_summary.csv, data/chapters.csv,
  data/transcript_check.json.

Usage: python analyze.py WHISPER.jsonl YT_SEGMENTS.json METADATA.json OUT_DIR
"""
import csv, json, re, sys
import jiwer

whisper_path, yt_path, meta_path, out = sys.argv[1:5]
segs = [json.loads(l) for l in open(whisper_path) if l.strip()]
yt = json.load(open(yt_path))
meta = json.load(open(meta_path))

# Speech runs from the host's hello (124 s) to the end card (4411 s); see FINDINGS.md.
T0, T1 = 124, 4411

# Word lists, matched on Whisper's text. Kept narrow on purpose: "pay attention" is not money,
# "sell the idea to my boss" is persuasion, a bare "job" is mostly "do an awesome job".
THEMES = [
    ("community", "Community and collaboration", r"\bcommunit|\bcollaborat|\bwelcom|\binclusiv|\bmentor"),
    ("quality", "Code quality and review", r"\bquality\b|\breview|\bpull requests?\b|\btests?\b|\btesting\b"),
    ("hiring", "Hiring and careers", r"\bhir(e|ed|es|ing)\b|\brecruit|\bcareer|\binterview|\bcv\b|\breferences?\b|\bemployers?\b|\bget a job|\ba job (at|there)"),
    ("money", "Money (paid, cost, sold, sponsor, monetize)", r"\bmoney\b|\bmonetiz|\brevenue|\bprofit|\bpaid\b|\bpay(ing|s)?\b|\bsponsor|\bfunding\b|\bfunded\b|\binvest|\bsold\b|\bcosts?\b|\bbudget|\bpric(e|es|ing)\b|\bbillions?\b|\bmillions?\b|\bbusiness model|\blicen[cs]e fees?"),
    ("security", "Security", r"\bsecur|\bvulnerab|\btokens?\b|\bpasswords?\b|\bprivate keys?\b|\bsecrets?\b"),
    ("licence", "Licenses", r"\blicen[cs]"),
    ("burnout", "Burnout and work-life balance", r"\bburn(ed)?[- ]?out|\bmental health|\bwork[- ]life balance"),
    ("data", "Data", r"\bdata\b"),
    ("science", "Science and research", r"\bscien(ce|tific|tists?)\b|\bresearch|\bacadem|\buniversit"),
]
AI = r"\bAI\b|\bA\.I\.|[Aa]rtificial intelligence|[Mm]achine learning|\bCopilot\b|\bGPT|\bLLM|[Nn]eural"
NOT_MONEY = re.compile(r"\bpay(ing|s)?\b(\s+\w+){0,4}?\s+attention", re.I)

def hits(text, key, pattern):
    if key == "money":
        text = NOT_MONEY.sub(" ", text)
    return len(re.findall(pattern, text, flags=re.I))

minutes = []
for m0 in range(T0, T1, 60):
    text = " ".join(s["text"] for s in segs if m0 <= s["start"] < min(m0 + 60, T1))
    row = {"minute_start_s": m0, "words": len(text.split())}
    for key, _, pat in THEMES:
        row[key] = hits(text, key, pat)
    row["ai"] = len(re.findall(AI, text))
    minutes.append(row)
keys = [k for k, _, _ in THEMES] + ["ai"]
with open(f"{out}/themes_by_minute.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["minute_start_s", "words"] + keys); w.writeheader(); w.writerows(minutes)

names = {k: n for k, n, _ in THEMES} | {"ai": "Artificial intelligence (AI, machine learning, Copilot, GPT)"}
summary = []
for k in keys:
    summary.append({"theme": names[k], "key": k, "minutes_with_mention": sum(1 for r in minutes if r[k] > 0),
                    "of_minutes": len(minutes), "mentions": sum(r[k] for r in minutes)})
with open(f"{out}/themes_summary.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)

# Chapters (the uploader's own), with words spoken and the money minutes inside each.
ch = meta["chapters"]
rows = []
for c in ch:
    s, e = c["start_time"], c["end_time"]
    text = " ".join(x["text"] for x in segs if s <= x["start"] < e)
    mm = sum(1 for r in minutes if s <= r["minute_start_s"] < e and r["money"] > 0)
    rows.append({"start_s": int(s), "end_s": int(e), "minutes": round((e - s) / 60, 1), "title": c["title"],
                 "words_whisper": len(text.split()), "money_minutes": mm})
with open(f"{out}/chapters.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# Cross-check: how far Whisper and YouTube's own automatic captions agree, word by word.
def norm(t):
    t = re.sub(r"\[[^\]]*\]", " ", t.lower())
    t = re.sub(r"[^a-z0-9' ]+", " ", t.replace("-", " "))
    return " ".join(t.split())
ref = norm(" ".join(x["text"] for x in yt if T0 <= x["start"] < T1))
hyp = norm(" ".join(x["text"] for x in segs if T0 <= x["start"] < T1))
o = jiwer.process_words(ref, hyp)
check = {"reference": "YouTube automatic captions (en-orig)", "hypothesis": "faster-whisper small.en",
         "window_s": [T0, T1], "words_reference": len(ref.split()), "words_hypothesis": len(hyp.split()),
         "word_disagreement_rate": round(o.wer, 4), "substitutions": o.substitutions, "deletions": o.deletions,
         "insertions": o.insertions,
         "note": "Neither transcript is ground truth. Most differences are fillers (um, uh) that Whisper drops, "
                 "contractions and names (Jaoude, EddieHub)."}
json.dump(check, open(f"{out}/transcript_check.json", "w"), indent=1)
print(json.dumps(check, indent=1))
for r in summary: print(r)
for r in rows: print(r)
