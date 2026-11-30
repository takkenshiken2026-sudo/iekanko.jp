import sys, re, subprocess, html, csv, os, datetime
cand, out, amt_re, need = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
today = datetime.date.today().isoformat()
rows = []
exist = os.path.exists(out)
done = set()
if exist:
    done = {(r["pref_code"], r["municipality"]) for r in csv.DictReader(open(out, encoding="utf-8"))}
for line in open(cand, encoding="utf-8"):
    if not line.strip(): continue
    pc, mn, url = line.rstrip("\n").split("\t")
    if (pc, mn) in done: continue
    raw = subprocess.run(["curl","-sL","--max-time","25",url], capture_output=True).stdout
    t = None
    for enc in ("utf-8","cp932","euc-jp"):
        try: t = raw.decode(enc); break
        except Exception: pass
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t or ""); t = html.unescape(re.sub(r"<[^>]+>", " ", t)); t = re.sub(r"\s+", " ", t)
    # 必須語の近く（前後120字）にある金額を採る
    hits = []
    for m in re.finditer(need, t):
        seg = t[max(0, m.start()-120): m.end()+160]
        hits += re.findall(amt_re, seg)
    if not hits:
        print("NG", mn, url); continue
    amt = max(set(hits), key=hits.count)
    print("OK", mn, amt)
    rows.append({"pref_code": pc, "municipality": mn, "amount": amt, "official_url": url, "verified_date": today, "note": ""})
with open(out, "a", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["pref_code","municipality","amount","official_url","verified_date","note"])
    if not exist: w.writeheader()
    w.writerows(rows)
