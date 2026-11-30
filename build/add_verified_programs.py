#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自治体の公式ページで金額を確認した制度を、未掲載の自治体に追加する（網羅の底上げ・第2弾）。

入力: data/enrichment/verified_<key>.csv
  列: pref_code, municipality, amount, official_url, verified_date, note
  - amount       : 公式ページで確認した金額の記載（例「5万円」）
  - official_url : 金額を確認した自治体の公式ページ（出典・公式ページ欄に使う）
  - verified_date: 公式ページを確認した日
制度ごとの文面は TEMPLATES に置く。金額以外の文面は、法令で全国共通の事項
（時効・他制度との調整）と「担当窓口で確認」の案内だけにし、自治体ごとに違う事項は書かない。

- 公式ページで確認済みのため reliability=reviewed（confidence 85）→ index 対象。
- 同じ自治体に同種制度（制度名の語）が既にあれば追加しない（冪等）。

  python3 build/add_verified_programs.py              # data/enrichment/verified_*.csv を全投入
  python3 build/add_verified_programs.py --dry-run
その後: PYTHONHASHSEED=0 python3 build/build_site.py → bash build/verify.sh（EXP_* を更新）
"""
import os, sys, csv, glob, sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.environ.get("SEIDO_DB", os.path.join(ROOT, "gov_life_support.sqlite3"))

# key -> (制度名, 既存判定の語, 種別, 生活場面, 要約, facts[(type, text)])  {mn}=自治体名 {amt}=金額
TEMPLATES = {
    "sosai": (
        "国民健康保険 葬祭費", ("葬祭費",), "benefit", "elderly_care",
        "{mn}の国民健康保険の加入者が亡くなったとき、葬祭を行った方に葬祭費（{amt}）が支給されます。",
        [("target", "{mn}の国民健康保険の加入者が亡くなり、葬祭（葬儀）を行った方（喪主など）"),
         ("amount", "{amt}"),
         ("condition", "後期高齢者医療制度の加入者（75歳以上の方など）は、後期高齢者医療制度から葬祭費が支給されます。"
                       "勤務先の健康保険から同様の給付を受けられる場合は、国民健康保険からは支給されません。"
                       "葬祭を行った日の翌日から2年を過ぎると申請できなくなります。"),
         ("application", "{mn}の国民健康保険の担当窓口に申請します。必要書類（会葬礼状や葬儀の領収書など）と申請方法は{mn}の公式ページでご確認ください。")]),
}


def main(dry=False):
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    nid = lambda t: (c.execute(f"SELECT COALESCE(MAX(id),0) FROM {t}").fetchone()[0]) + 1
    pid, pm_id, pf_id, ple_id = nid("programs"), nid("program_municipalities"), nid("program_facts"), nid("program_life_events")
    le = {r["slug"]: r["id"] for r in c.execute("SELECT id, slug FROM life_events")}
    added = skipped = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "enrichment", "verified_*.csv"))):
        key = os.path.basename(path)[len("verified_"):-4]
        if key not in TEMPLATES:
            print(f"  ! 文面テンプレートが無い: {key}"); continue
        title, kws, ptype, ev, summary_t, facts_t = TEMPLATES[key]
        for row in csv.DictReader(open(path, encoding="utf-8")):
            mn = row["municipality"].strip(); amt = row["amount"].strip()
            url = row["official_url"].strip(); vd = row["verified_date"].strip()
            m = c.execute("SELECT id FROM municipalities WHERE municipality_name=? AND prefecture_code=?",
                          (mn, row["pref_code"].strip().zfill(2))).fetchone()
            if not m:
                print(f"  ! 自治体が見つからない: {row['pref_code']} {mn}"); skipped += 1; continue
            have = [r[0] or "" for r in c.execute(
                "SELECT p.title FROM programs p JOIN program_municipalities pm ON pm.program_id=p.id "
                "WHERE pm.municipality_id=? AND p.status='active'", (m["id"],))]
            if any(k in t for t in have for k in kws):
                skipped += 1; continue
            facts = [(ft, tx.format(mn=mn, amt=amt)) for ft, tx in facts_t]
            summary = summary_t.format(mn=mn, amt=amt)
            tgt = next(v for ft, v in facts if ft == "target")
            added += 1
            if dry:
                continue
            c.execute("""INSERT INTO programs (id,title,program_type,summary,plain_summary,target_description,
                         benefit_description,status,official_url,reliability_status,last_verified_at)
                         VALUES (?,?,?,?,?,?,?, 'active', ?, 'reviewed', ?)""",
                      (pid, title, ptype, summary, summary, tgt, amt, url, vd))
            c.execute("INSERT INTO program_municipalities (id,program_id,municipality_id,area_scope) VALUES (?,?,?, 'municipal')",
                      (pm_id, pid, m["id"])); pm_id += 1
            for ft, v in facts:
                c.execute("""INSERT INTO program_facts (id,program_id,fact_type,value,evidence_url,confidence_score,
                             extraction_method,reviewed_status) VALUES (?,?,?,?,?,85,'manual_research','reviewed')""",
                          (pf_id, pid, ft, v, url)); pf_id += 1
            c.execute("""INSERT INTO program_life_events (id,program_id,life_event_id,relevance_score,display_reason)
                         VALUES (?,?,?,80,?)""", (ple_id, pid, le[ev], title)); ple_id += 1
            pid += 1
    if not dry:
        c.commit()
    print(f"{'(dry-run) ' if dry else ''}追加 {added} / 既存などでスキップ {skipped}")


if __name__ == "__main__":
    main(dry="--dry-run" in sys.argv)
