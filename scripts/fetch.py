# Usage: python fetch.py <scripts_dir> <data_dir>
# Fetches every atomic query (up to MAXREC records), saves raw JSON, appends to search_log.csv.
import sys, os, csv, json, datetime, time
sys.path.insert(0, sys.argv[1]); data = sys.argv[2]
from queries import Q, FILTER, FIELD
from net import get_json
MAXREC = 600
SEL = "id,doi,title,publication_year,type,primary_location,authorships,cited_by_count,abstract_inverted_index"
log = os.path.join(data, "search_log.csv")
new = not os.path.exists(log)
fh = open(log, "a", newline="", encoding="utf-8"); w = csv.writer(fh)
if new: w.writerow(["timestamp","database","group","query","filters","action","hits"])
done = {l.strip() for l in open(os.path.join(data,"_done.txt"))} if os.path.exists(os.path.join(data,"_done.txt")) else set()
for i,(g,q) in enumerate(Q):
    key = f"Q{i:02d}"
    if key in done: continue
    recs, page, total = [], 1, None
    while len(recs) < MAXREC:
        j = get_json("https://api.openalex.org/works", {"filter": FILTER+","+FIELD.get(i,"title_and_abstract.search")+":"+q, "per-page":200, "page":page, "select":SEL})
        if "meta" not in j: print(key, "ERROR", str(j)[:200]); sys.exit(1)
        total = j["meta"]["count"]; recs += j["results"]; page += 1
        if not j["results"] or len(recs) >= total: break
        time.sleep(1)
    json.dump({"key":key,"group":g,"query":q,"total":total,"results":recs}, open(os.path.join(data,"raw",key+".json"),"w",encoding="utf-8"))
    w.writerow([datetime.datetime.now().isoformat(timespec="seconds"),"OpenAlex",g,FIELD.get(i,"title_and_abstract.search")+": "+q,FILTER,f"fetch {key} ({len(recs)} retrieved)",total]); fh.flush()
    open(os.path.join(data,"_done.txt"),"a").write(key+"\n")
    print(key, g, total, "retrieved", len(recs), "|", q[:70])
