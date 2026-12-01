#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自治体の公式ページで金額を確認した制度を、未掲載の自治体に追加する（網羅の底上げ・第2弾）。

入力: data/enrichment/verified_<key>.csv
  列: pref_code, municipality, amount, official_url, verified_date, note
  - amount       : 公式ページで確認した金額の記載（例「5万円」）。空欄なら金額欄を出さない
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
        "国民健康保険 葬祭費", ("葬祭費",), "benefit", ("elderly_care",),
        ("{mn}の国民健康保険の加入者が亡くなったとき、葬祭を行った方に葬祭費（{amt}）が支給されます。", None),
        [("target", "{mn}の国民健康保険の加入者が亡くなり、葬祭（葬儀）を行った方（喪主など）"),
         ("amount", "{amt}"),
         ("condition", "後期高齢者医療制度の加入者（75歳以上の方など）は、後期高齢者医療制度から葬祭費が支給されます。"
                       "勤務先の健康保険から同様の給付を受けられる場合は、国民健康保険からは支給されません。"
                       "葬祭を行った日の翌日から2年を過ぎると申請できなくなります。"),
         ("application", "{mn}の国民健康保険の担当窓口に申請します。必要書類（会葬礼状や葬儀の領収書など）と申請方法は{mn}の公式ページでご確認ください。")]),
    "jukyo": (
        "住居確保給付金", ("住居確保給付金",), "housing_subsidy", ("moving", "retirement_unemployment"),
        ("離職・廃業や収入の減少で住まいを失うおそれがある方に、家賃相当額（{amt}）を原則3か月支給する制度です。",
         "離職・廃業や収入の減少で住まいを失うおそれがある方に、家賃相当額を原則3か月支給する制度です。"),
        [("target", "{mn}に住み、離職・廃業から2年以内、または本人の責任によらず収入が離職等と同程度まで減少し、住まいを失うおそれがある方（収入・資産の要件あり）"),
         ("amount", "{amt}"),
         ("condition", "支給は原則3か月で、要件を満たせば延長できます（最長9か月）。家賃は{mn}から家主等へ直接支払われます。"
                       "収入・資産の基準額は世帯人数で異なるため、{mn}の公式ページでご確認ください。"),
         ("application", "{mn}の自立相談支援機関（生活困窮者の相談窓口）に相談・申請します。")]),
    "shugaku": (
        "就学援助", ("就学援助", "就学奨励", "就学費"), "education_subsidy", ("childcare",),
        ("経済的な理由で就学が難しい小・中学生の保護者に、学用品費や給食費などを援助する制度です（{amt}）。",
         "経済的な理由で就学が難しい小・中学生の保護者に、学用品費や給食費などを援助する制度です。"),
        [("target", "{mn}に住み、小学校・中学校に通う子どもがいる保護者で、経済的な理由で就学に必要な費用の負担が難しい方（認定基準あり）"),
         ("amount", "{amt}"),
         ("benefit", "学用品費・新入学学用品費・学校給食費・修学旅行費などの援助（対象の費目と金額は{mn}の公式ページでご確認ください）"),
         ("application", "{mn}の教育委員会の担当窓口または在籍する学校に申請します。申請時期・認定基準は{mn}の公式ページでご確認ください。")]),
    "ninken": (
        "妊婦健康診査費用助成", ("妊婦健康診査", "妊婦健診"), "subsidy", ("pregnancy_birth",),
        ("妊娠中の健康診査の費用を、受診票の交付により助成します（{amt}）。",
         "妊娠中の健康診査の費用を、受診票の交付により助成します。"),
        [("target", "{mn}に住民登録があり、妊娠届を出した妊婦"),
         ("amount", "{amt}"),
         ("benefit", "妊婦健康診査の受診票を交付し、健診費用の一部を公費で負担（使える医療機関・助成の上限は{mn}の公式ページでご確認ください）"),
         ("application", "妊娠届の提出時に母子健康手帳とあわせて受診票が交付されます。転入した方や里帰り先で受診する方の手続きは{mn}の担当窓口でご確認ください。")]),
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
        title, kws, ptype, evs, (summary_t, summary_noamt), facts_t = TEMPLATES[key]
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
            facts = [(ft, tx.format(mn=mn, amt=amt)) for ft, tx in facts_t if amt or "{amt}" not in tx]
            summary = (summary_t if amt or not summary_noamt else summary_noamt).format(mn=mn, amt=amt)
            tgt = next(v for ft, v in facts if ft == "target")
            added += 1
            if dry:
                continue
            c.execute("""INSERT INTO programs (id,title,program_type,summary,plain_summary,target_description,
                         benefit_description,status,official_url,reliability_status,last_verified_at)
                         VALUES (?,?,?,?,?,?,?, 'active', ?, 'reviewed', ?)""",
                      (pid, title, ptype, summary, summary, tgt,
                       amt or next((v for ft, v in facts if ft == "benefit"), ""), url, vd))
            c.execute("INSERT INTO program_municipalities (id,program_id,municipality_id,area_scope) VALUES (?,?,?, 'municipal')",
                      (pm_id, pid, m["id"])); pm_id += 1
            for ft, v in facts:
                c.execute("""INSERT INTO program_facts (id,program_id,fact_type,value,evidence_url,confidence_score,
                             extraction_method,reviewed_status) VALUES (?,?,?,?,?,85,'manual_research','reviewed')""",
                          (pf_id, pid, ft, v, url)); pf_id += 1
            for ev in evs:
                c.execute("""INSERT INTO program_life_events (id,program_id,life_event_id,relevance_score,display_reason)
                             VALUES (?,?,?,80,?)""", (ple_id, pid, le[ev], title)); ple_id += 1
            pid += 1
    if not dry:
        c.commit()
    print(f"{'(dry-run) ' if dry else ''}追加 {added} / 既存などでスキップ {skipped}")


if __name__ == "__main__":
    main(dry="--dry-run" in sys.argv)
