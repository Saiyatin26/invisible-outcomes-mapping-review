# Full-text validation sample (v3): draw a reproducible random sample of empirical coded studies, locate an
# open full text on arXiv via OpenAlex, download the PDF to a separate untrusted-data folder, extract text, and
# print short keyword snippets relevant to the eligibility, mechanism, assumption and evaluation codes.
# Usage: python fulltext_sample.py <n_target> <out_dir> [mechanism_filter] [extraction_file] [output_json]
import csv, json, os, sys, re, random, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from net import get_json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "review_data")
n_target = int(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
d2 = {r["sid"]: r for r in json.load(open(os.path.join(D, "deduplicated_v2.json"), encoding="utf-8"))}
MF = sys.argv[3] if len(sys.argv) > 3 else ""
EXT = sys.argv[4] if len(sys.argv) > 4 else "extraction_v3.csv"
OUTJ = sys.argv[5] if len(sys.argv) > 5 else "fulltext_sample_v3.json"
rows = [r for r in csv.DictReader(open(os.path.join(D, EXT), encoding="utf-8"))
        if r["contribution_type"] in ("Meth", "Eval", "App") and not r["evaluation"].startswith("not") and r["mechanism"].startswith(MF)]
random.seed(20261210); random.shuffle(rows)
KW = r"(estimand|positivity|overlap|logged propensit|propensit\w* (are|is) (known|logged)|we assume|assumption \d|bound|sensitivity|external validation|real-world|reject|accepted applicants|selective label|randomi[sz]ed|uniform(ly)? random|A/B test|online experiment|Open Bandit|KuaiRand|KuaiRec|Yahoo!? ?R3|\bCoat\b|semi-synthetic|simulat\w*|synthetic|supervised-to-bandit|multi-?label|unobserved confound\w*|ignorab\w*|unconfounded\w*|no unmeasured|sensitivity analys\w*|partial identification|bounds? on|propensit\w* (are|is) (known|logged)|logging propensit\w*|missing at random|missing not at random)"
picked, log = [], []
for r in rows:
    if len(picked) >= n_target:
        break
    W = d2[int(r["sid"])]["id"].split("/")[-1]
    try:
        w = get_json(f"https://api.openalex.org/works/{W}", {"select": "locations,ids"})
    except Exception:
        continue
    aid = None
    for l in w.get("locations", []):
        u = (l.get("landing_page_url") or "") + " " + (l.get("pdf_url") or "")
        m = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", u)
        if m:
            aid = m.group(1); break
    if not aid:
        log.append((r["sid"], "no arXiv full text")); continue
    pdf = os.path.join(out, f"{r['sid']}.pdf"); txt = os.path.join(out, f"{r['sid']}.txt")
    if not os.path.exists(txt):
        subprocess.run(["curl", "-sL", "--max-time", "90", "-o", pdf, f"https://arxiv.org/pdf/{aid}"])
        subprocess.run(["pdftotext", "-q", pdf, txt])
    if not os.path.exists(txt) or os.path.getsize(txt) < 5000:
        log.append((r["sid"], "download failed")); continue
    t = re.sub(r"\s+", " ", open(txt, encoding="utf-8", errors="ignore").read())
    t = t.split(" References ")[0] if " References " in t else t
    snips, seen = [], set()
    for m in re.finditer(KW, t, re.I):
        k = m.group(0).lower()[:12]
        if k in seen:
            continue
        seen.add(k)
        snips.append(t[max(0, m.start() - 110): m.end() + 90])
        if len(snips) >= 6:
            break
    picked.append({"sid": r["sid"], "arxiv": aid, "title": r["title"], "codes": [r["mechanism"][:2], r["method_primary"].split()[0], r["assumption"][:2], r["contribution_type"], r["evaluation"][:18]], "snips": snips})
json.dump({"picked": picked, "skipped": log}, open(os.path.join(D, OUTJ), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sampled with full text:", len(picked), "| skipped (no arXiv / failed):", len(log))
for p in picked:
    print(f"\n## {p['sid']} [{p['arxiv']}] {p['title'][:90]}\n   CODES {p['codes']}")
    for s in p["snips"]:
        print("   -", s[:230])
