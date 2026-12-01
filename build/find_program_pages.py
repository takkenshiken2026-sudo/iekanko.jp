"""自治体の掲載済みページ(seed)から1〜2段リンクをたどり、制度名の語を含むページを探す。
出力: TSV key pref muni url title snippet"""
import sys, re, sqlite3, html, hashlib, os, subprocess, urllib.parse, concurrent.futures as cf, json
S=os.path.dirname(os.path.abspath(__file__)); CACHE=os.environ.get('CRAWL_CACHE','/tmp/crawl_cache'); os.makedirs(CACHE, exist_ok=True)
DB=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'gov_life_support.sqlite3')
KEY={
 'sosai':  (r'葬祭費', r'国民健康保険|国保|葬祭|給付|おくやみ|死亡'),
 'shugaku':(r'就学援助|就学奨励|就学費', r'就学|学校|教育|入学|学用品|奨学'),
 'ninken': (r'妊婦健康診査|妊婦健診|妊婦一般健康診査', r'妊婦|妊娠|母子|健診|健康診査|出産|子育て'),
 'jukyo':  (r'住居確保給付金', r'住居確保|生活困窮|自立相談|生活支援|家賃|くらし|福祉'),
}
def get(url):
    fn=os.path.join(CACHE,hashlib.md5(url.encode()).hexdigest())
    if os.path.exists(fn): return open(fn,encoding='utf-8').read()
    raw=subprocess.run(["curl","-sL","--max-time","20","-A","Mozilla/5.0",url],capture_output=True).stdout
    t=""
    for enc in ("utf-8","cp932","euc-jp"):
        try: t=raw.decode(enc); break
        except Exception: pass
    open(fn,'w',encoding='utf-8').write(t); return t
def text(h):
    h=re.sub(r"(?is)<(script|style|nav|header|footer).*?</\1>","",h)
    return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",h)))
def title(h):
    m=re.search(r"(?is)<title>(.*?)</title>",h); return re.sub(r"\s+"," ",html.unescape(m.group(1))).strip() if m else ""
def links(h,base,host):
    out=[]
    for m in re.finditer(r'(?is)<a\s[^>]*href="([^"#]+)"[^>]*>(.*?)</a>',h):
        u=urllib.parse.urljoin(base,html.unescape(m.group(1))); a=re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",m.group(2)))).strip()
        if urllib.parse.urlparse(u).hostname==host and not re.search(r'\.(pdf|docx?|xlsx?|jpg|png|zip)$',u,re.I): out.append((u,a))
    return out
NAV=r'くらし|暮らし|手続|健康|医療|福祉|保険|年金|子育て|子ども|教育|学校|妊娠|出産|生活|困った|相談|おくやみ|死亡|ライフ'
def run(key,pc,mn,host,budget=80):
    strong,weak=KEY[key]
    c=sqlite3.connect(DB)
    seeds=[r[0] for r in c.execute("""select distinct p.official_url from programs p join program_municipalities pm on pm.program_id=p.id
        join municipalities m on m.id=pm.municipality_id where m.municipality_name=? and m.prefecture_code=?""",(mn,pc)) if r[0] and host in r[0]]
    import heapq
    pq=[]; cnt=0
    def push(pri,u,d):
        nonlocal cnt; cnt+=1; heapq.heappush(pq,(pri,cnt,u,d))
    push(5,f"https://{host}/",0)
    for u in seeds[:30]: push(6,u,1)
    seen=set(); hits={}; n=0
    while pq and n<budget and len(hits)<3:
        pri,_,u,d=heapq.heappop(pq)
        if u in seen: continue
        seen.add(u); n+=1; h=get(u); t=title(h)
        if re.search(strong,t): hits[u]=t; continue
        if d>=4: continue
        for v,a in links(h,u,host):
            if v in seen: continue
            if re.search(strong,a): push(0,v,d+1)
            elif re.search(weak,a): push(2+d,v,d+1)
            elif re.search(NAV,a) and d<2: push(4+d,v,d+1)
    return [(key,pc,mn,u,t) for u,t in hits.items()] or [(key,pc,mn,"NONE","")]
if __name__=='__main__':
    work=[l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l.strip()]
    keyf=sys.argv[2]
    work=[w for w in work if w[0]==keyf]
    with cf.ThreadPoolExecutor(8) as ex:
        for res in ex.map(lambda w: run(*w), work):
            for r in res: print("\t".join(r),flush=True)
