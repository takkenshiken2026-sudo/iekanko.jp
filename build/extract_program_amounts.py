"""found_<key>.tsv から自治体ごとに1ページを選び、本文から金額を抜き出す。
出力: cand_<key>.tsv  pref muni url amount | snippet（目視確認用）"""
import sys, re, collections
import find_program_pages as crawl
key=sys.argv[1]
BAD={'sosai':r'後期高齢','jukyo':r'転居|延長|再支給|求職','shugaku':r'特別支援|奨学金|高校','ninken':r'多胎|産婦|新生児|里帰り|超過|交通'}
NEED={'sosai':r'葬祭費','jukyo':r'住居確保給付金','shugaku':r'就学援助|就学奨励|就学費','ninken':r'妊婦健康診査|妊婦健診|妊婦一般健康診査'}
YEN=r'([0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+|[0-9０-９]+(?:\.[0-9]+)?万)\s*円'
def z(s): return s.translate(str.maketrans('０１２３４５６７８９，','0123456789,'))
def yen(s):
    s=z(s); return int(float(s[:-1])*10000) if s.endswith('万') else int(s.replace(',',''))
by=collections.defaultdict(list)
for l in open(f'found_{key}.tsv',encoding='utf-8'):
    k,pc,mn,u,t=(l.rstrip('\n').split('\t')+[''])[:5]
    by[(pc,mn)].append((u,t))
out=open(f'cand_{key}.tsv','w',encoding='utf-8')
for (pc,mn),L in by.items():
    L=[x for x in L if x[0]!='NONE']
    if not L: print('NONE',mn); continue
    L.sort(key=lambda x:(bool(re.search(BAD[key],x[1])), len(x[1])))
    u,t=L[0]; tx=crawl.text(crawl.get(u))
    ms=[m for m in re.finditer(NEED[key],tx)]
    if not ms: print('NOKW',mn,u); continue
    amt=''; snip=''
    if key=='sosai':
        vals=[]
        for m in ms:
            seg=tx[m.start():m.end()+200]; vals+= [yen(v) for v in re.findall(YEN,seg)]
        vals=[v for v in vals if 30000<=v<=100000]
        if vals:
            v=collections.Counter(vals).most_common(1)[0][0]; amt=f"{v//10000}万円" if v%10000==0 else f"{v:,}円"
    elif key=='jukyo':
        parts=[]
        for lab,pat in (('単身世帯',r'(?:単身|1人|１人)'),('2人世帯',r'(?:2人|２人)'),('3人世帯',r'(?:3人|３人|3～5人|3〜5人|3人以上)')):
            m=re.search(pat+r'[^0-9０-９円]{0,12}'+YEN,tx)
            if m:
                v=yen(m.group(1))
                if 30000<=v<=120000: parts.append(f"{lab}{v:,}円")
        if len(parts)>=2: amt="月額上限 "+"・".join(parts)
    elif key=='shugaku':
        m=re.search(r'新入学[^。]{0,80}?(?:小学校|小学生)[^0-9０-９。]{0,20}'+YEN+r'[^。]{0,60}?(?:中学校|中学生)[^0-9０-９。]{0,20}'+YEN,tx)
        if m:
            a,b=yen(m.group(1)),yen(m.group(2))
            if 30000<=a<=120000 and 30000<=b<=120000: amt=f"新入学学用品費 小学校{a:,}円・中学校{b:,}円"
    elif key=='ninken':
        m=re.search(r'(1[0-9]|１[０-９])\s*回',tx[ms[0].start():ms[0].start()+1500])
        if m: amt=f"受診票{z(m.group(1))}回分"
    i=ms[0].start(); snip=tx[i:i+140]
    out.write("\t".join([pc,mn,u,amt])+"\n")
    print(f"{mn}\t{amt or '-'}\t{t[:30]}")
