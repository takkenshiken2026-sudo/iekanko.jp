#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全国一律の国の制度（6制度）を、未掲載の市区町村に「全国共通の制度」として追加する。

対象（金額・要件が国で決まっているもの）:
  児童手当 / 児童扶養手当 / 妊婦のための支援給付 / 出産育児一時金（国民健康保険）/
  国民年金保険料の免除・納付猶予 / 高額療養費（国民健康保険）

方針:
- 内容は国の公表情報（こども家庭庁・厚生労働省・日本年金機構）で確認した範囲だけを書く。
  申請窓口の課名・必要書類など自治体ごとに違う事項は書かず「◯◯の担当窓口で確認」とする。
- 出典（evidence_url）は国の制度ページ。公式ページ欄（official_url）も国の制度ページで、
  UNIQUE(title, official_url) を満たすため末尾に自治体ごとの #<県>-<自治体> を付ける（表示上は同じページ）。
- reliability=needs_review（confidence 60）→ 検索エンジンには出さない（noindex）。
  一覧・もらえるお金診断・近くの自治体の比較には表示される。
- 既に同種制度（カテゴリ判定 or 制度名）がある自治体には追加しない（冪等: 再実行しても重複しない）。

  python3 build/add_national_programs.py           # 追加して data/enrichment/additions_national_<日付>.csv に記録
  python3 build/add_national_programs.py --dry-run # 件数だけ表示
その後: PYTHONHASHSEED=0 python3 build/build_site.py → bash build/verify.sh（EXP_* を更新）
"""
import os, sys, csv, sqlite3, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.environ.get("SEIDO_DB", os.path.join(ROOT, "gov_life_support.sqlite3"))
sys.path.insert(0, os.path.join(ROOT, "build"))
from pref_registry import SLUGS_BY_PREF, PREFECTURES  # noqa: E402

VERIFIED = "2026-11-30"   # 国の公表情報を確認した日

U_JIDOTEATE = "https://www.cfa.go.jp/policies/kokoseido/jidouteate/mottoouen"
U_FUYOU = "https://www.cfa.go.jp/policies/hitori-oya/fuyou-teate"
U_NINPU = "https://www.cfa.go.jp/policies/shussan-kosodate"
U_IKUJI = "https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/iryouhoken/shussan/index.html"
U_NENKIN = "https://www.nenkin.go.jp/service/kokunen/menjo/20150428.html"
U_KOGAKU = "https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/iryouhoken/juuyou/kougakuiryou/index.html"

# key, 既存判定(カテゴリid or 制度名の語), 制度名, 種別, 生活場面, 出典, 要約, facts[(type, text)]
PROGRAMS = [
 ("jidoteate", ("cat", "child_teate"), "児童手当", "allowance", "childcare", U_JIDOTEATE,
  "0歳から高校生年代までの子どもを育てる方に支給される国の手当です（全国共通の制度）。",
  [("target", "{mn}に住民登録があり、0歳から高校生年代（18歳到達後最初の3月31日まで）の子どもを養育している方"),
   ("amount", "3歳未満は月15,000円、3歳〜高校生年代は月10,000円、第3子以降は月30,000円（国の制度で全国共通額）"),
   ("condition", "2024年10月の制度改正により、以前は所得上限限度額を超えて受給していなかった方も、申請により受給できるようになりました。「第3子以降」は、子どもとその兄姉等（22歳年度末までで親等に経済的負担のある子）のうち年齢が上の子から数えて3人目以降の子です。"),
   ("application", "{mn}の児童手当の担当窓口に認定請求書を提出します。出生や転入のときは早めの申請が必要です。窓口・必要書類・電子申請の可否は{mn}の担当窓口でご確認ください。"),
   ("payment", "毎年2月・4月・6月・8月・10月・12月（偶数月）に、それぞれ前月分までの2か月分を支給")]),
 ("fuyou", ("cat", "child_fuyou"), "児童扶養手当", "allowance", "childcare", U_FUYOU,
  "ひとり親家庭などで子どもを育てる方に支給される国の手当です（全国共通の制度）。",
  [("target", "{mn}に住み、18歳に達する日以後の最初の3月31日までの子ども（障害がある場合は20歳未満）を監護するひとり親家庭の母・父など"),
   ("amount", "全部支給 月48,050円／一部支給 月48,040円〜11,340円。子ども2人目以降は1人につき全部支給11,350円・一部支給11,340円〜5,680円を加算（令和8年4月〜の見込額・国の全国共通額）"),
   ("condition", "受給者や扶養義務者の前年所得による支給制限があります。受給中は毎年、現況の届出が必要です。"),
   ("application", "{mn}のひとり親家庭向け手当の担当窓口で認定請求をします。必要書類（戸籍謄本など）は{mn}の担当窓口でご確認ください。"),
   ("payment", "1月・3月・5月・7月・9月・11月の年6回")]),
 ("ninpu", ("cat", "preg_gift"), "妊婦のための支援給付", "benefit", "pregnancy_birth", U_NINPU,
  "妊娠した方に、妊娠時と出産前後の2回に分けて支給される国の給付です（全国共通の制度）。",
  [("target", "{mn}に住民登録があり、妊娠している方（医療機関で胎児心拍が確認された方）"),
   ("amount", "妊婦給付認定後に5万円、妊娠している子どもの人数の届出後に子どもの人数×5万円（国の制度で全国共通額）"),
   ("condition", "胎児心拍の確認後に、住民票のある市区町村に申請します。給付とあわせて、保健師等による面談（伴走型の相談支援）が行われます。"),
   ("application", "{mn}の妊娠・出産の相談窓口で申請します（妊娠届や面談の際に案内されることが多い）。申請方法・期限は{mn}の担当窓口でご確認ください。")]),
 ("ikuji", ("title", "出産育児一時金"), "出産育児一時金（国民健康保険）", "benefit", "pregnancy_birth", U_IKUJI,
  "国民健康保険に加入している方が出産したときに支給される一時金です（全国共通の制度）。",
  [("target", "{mn}の国民健康保険に加入している方が出産したとき"),
   ("amount", "子ども1人につき原則50万円（国の制度）"),
   ("condition", "勤務先の健康保険などに加入している方は、加入している保険者から支給されます。医療機関に直接支払う「直接支払制度」を利用でき、出産費用が支給額より少ない場合は差額を申請できます。"),
   ("application", "{mn}の国民健康保険の担当窓口に申請します。必要書類・申請期限は{mn}の担当窓口でご確認ください。")]),
 ("nenkin", ("cat", "job_nenkin"), "国民年金保険料の免除・納付猶予", "reduction", "retirement_unemployment", U_NENKIN,
  "所得の減少や失業などで国民年金保険料の納付が難しいときに、保険料が免除・猶予される国の制度です（全国共通）。",
  [("target", "国民年金の第1号被保険者で、所得の減少や失業などにより保険料の納付が経済的に困難な方"),
   ("amount", "保険料の全額・4分の3・半額・4分の1の免除。20歳以上50歳未満の方は納付猶予も可能"),
   ("condition", "免除は本人・配偶者・世帯主、納付猶予は本人・配偶者の前年所得で審査されます。失業した場合の特例免除があります。申請時点から2年1か月前までの期間を申請できます。"),
   ("application", "{mn}の国民年金の担当窓口または年金事務所に申請書を提出します。電子申請（マイナポータル）にも対応しています。")]),
 ("kogaku", ("cat", "med_kogaku"), "高額療養費（国民健康保険）", "benefit", "retirement_unemployment", U_KOGAKU,
  "1か月の医療費の自己負担が限度額を超えたときに、超えた分が払い戻される制度です（全国共通の仕組み）。",
  [("target", "{mn}の国民健康保険に加入し、1か月の医療費の自己負担額が自己負担限度額を超えた方"),
   ("amount", "自己負担限度額を超えた分を支給（限度額は年齢と所得区分により異なる）"),
   ("condition", "直近12か月で高額療養費に該当した月が3か月以上ある場合、4か月目以降は限度額がさらに軽減されます（多数回該当）。限度額の区分は厚生労働省の最新情報をご確認ください。"),
   ("application", "{mn}の国民健康保険の担当窓口に申請します。申請の方法（申請書の送付の有無など）は{mn}の担当窓口でご確認ください。")]),
]


def main(dry=False):
    import build_site as bs   # classify / 既存制度の判定に使う（DB読み込みのみ）
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    nid = lambda t: (c.execute(f"SELECT COALESCE(MAX(id),0) FROM {t}").fetchone()[0]) + 1
    pid, pm_id, pf_id, ple_id = nid("programs"), nid("program_municipalities"), nid("program_facts"), nid("program_life_events")
    le = {r["slug"]: r["id"] for r in c.execute("SELECT id, slug FROM life_events")}
    munis = c.execute("SELECT * FROM municipalities WHERE is_active=1 ORDER BY id").fetchall()
    rec = []; added = 0
    for m in munis:
        code = bs.norm_code(m["prefecture_code"]); mn = m["municipality_name"]
        slug = SLUGS_BY_PREF.get(code, {}).get(mn)
        if not slug:
            continue
        ps = PREFECTURES[code][0]
        progs = c.execute("""SELECT p.* FROM programs p JOIN program_municipalities pm ON pm.program_id=p.id
                             WHERE pm.municipality_id=? AND p.status='active'""", (m["id"],)).fetchall()
        have_cats = set(); titles = []
        for p in progs:
            titles.append(p["title"] or "")
            have_cats.update(bs.classify(p["title"], p["summary"], p["benefit_description"], p["target_description"]))
        for key, (kind, val), title, ptype, ev, url, summary, facts in PROGRAMS:
            exists = (val in have_cats) if kind == "cat" else any(val in t for t in titles)
            if exists:
                continue
            facts_f = [(ft, tx.format(mn=mn)) for ft, tx in facts]
            official = f"{url}#{ps}-{slug}"
            tgt = next((v for ft, v in facts_f if ft == "target"), "")
            ben = " / ".join(v for ft, v in facts_f if ft in ("benefit", "amount"))
            rec.append([ps, slug, mn, title, official])
            added += 1
            if dry:
                continue
            c.execute("""INSERT INTO programs (id,title,program_type,summary,plain_summary,target_description,
                         benefit_description,status,official_url,reliability_status,last_verified_at)
                         VALUES (?,?,?,?,?,?,?, 'active', ?, 'needs_review', ?)""",
                      (pid, title, ptype, summary, summary, tgt, ben, official, VERIFIED))
            c.execute("INSERT INTO program_municipalities (id,program_id,municipality_id,area_scope) VALUES (?,?,?, 'municipal')",
                      (pm_id, pid, m["id"])); pm_id += 1
            for ft, v in facts_f:
                c.execute("""INSERT INTO program_facts (id,program_id,fact_type,value,evidence_url,confidence_score,
                             extraction_method,reviewed_status) VALUES (?,?,?,?,?,60,'national_standard','needs_review')""",
                          (pf_id, pid, ft, v, url)); pf_id += 1
            c.execute("""INSERT INTO program_life_events (id,program_id,life_event_id,relevance_score,display_reason)
                         VALUES (?,?,?,80,?)""", (ple_id, pid, le[ev], title)); ple_id += 1
            pid += 1
    if not dry:
        c.commit()
        out = os.path.join(ROOT, "data", "enrichment", f"additions_national_{VERIFIED[:7]}.csv")
        with open(out, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f); w.writerow(["pref_slug", "municipality_slug", "municipality", "title", "official_url"])
            w.writerows(rec)
        print(f"記録: {out}")
    import collections
    print(f"{'(dry-run) ' if dry else ''}追加 {added} 件", dict(collections.Counter(r[3] for r in rec)))

if __name__ == "__main__":
    main(dry="--dry-run" in sys.argv)
