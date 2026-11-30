#!/usr/bin/env bash
# docs の構造変更が「復元パーサ（rebuild_db_from_docs.py の正規表現）」を壊していないかを
# 1コマンドで検証する安全ゲート。過去に fact ラベルへ <svg> を入れて FACT_RE が壊れ、
# program_facts が 11048 -> 66 に激減した事故があった。その再発をここで必ず捕まえる。
#
# 仕組み（ラウンドトリップの冪等性を確認）:
#   1) 現行 docs -> DB を復元し、件数が期待値どおりか検証
#   2) DB -> docs を PYTHONHASHSEED=0 で決定的に再生成
#   3) 再生成後の docs -> DB をもう一度復元し、件数が期待値どおりか検証
#   すべて一致 = 構造変更後もパーサ健在。1つでも欠けると FAIL で止まる。
#
# 使い方:  bash build/verify.sh
# 件数を意図的に増減した（制度を追加した等）ときは環境変数で期待値を上書き:
#   EXP_FACTS=11200 EXP_PROGRAMS=3120 bash build/verify.sh
set -euo pipefail
cd "$(dirname "$0")/.."

EXP_MUNI=${EXP_MUNI:-307}
EXP_EVENTS=${EXP_EVENTS:-5}
# 既定値は現行baseline（2026-11: 関東1都6県に展開。東京62＋神奈川33＋埼玉63＋千葉53＋茨城42＋栃木24＋群馬30=307）。
# 千葉53市町村（栄 追加）。茨城42市町村（阿見 追加）。栃木24市町。群馬30市町村。
# 独自制度の投入により programs=6716 / facts=31436 まで増加済み（2026-11 時点の実データ）。
# facts は プレースホルダfact（「空欄」「記載なし」等）を生成側フィルタ(facts_of の
# FACT_PLACEHOLDERS)で非表示化したため 31436→31414 に減少。
#   内訳: amount の17件は正直な定性金額へ値を修正して掲載(index)維持、
#         条件/申請欄の22件はプレースホルダのみのため非表示化（＝22件分がdocsから消える）。
# 2026-11-30: 全国一律の国の制度（児童手当など6制度）を未掲載の自治体に1,033件追加
#   （build/add_national_programs.py、noindex）→ programs=7749 / facts=35702。
# 制度・自治体を増減したら都度この既定値も更新するか、環境変数で上書きすること。
EXP_PROGRAMS=${EXP_PROGRAMS:-7759}
EXP_FACTS=${EXP_FACTS:-35742}

counts() {  # DB の主要件数を "muni events programs facts" として出力
  python3 - "$1" <<'PY'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
q = lambda t: c.execute(f"select count(*) from {t}").fetchone()[0]
print(q("municipalities"), q("life_events"), q("programs"), q("program_facts"))
PY
}

check() {  # ラベル 期待(muni events programs facts) 実測... を突き合わせる
  local label="$1"; shift
  local got="$*"
  local want="$EXP_MUNI $EXP_EVENTS $EXP_PROGRAMS $EXP_FACTS"
  if [ "$got" != "$want" ]; then
    echo "  ✗ FAIL [$label]  got: $got  want: $want"
    echo ""
    echo "復元パーサが構造変更で壊れた可能性が高い。build/rebuild_db_from_docs.py の"
    echo "正規表現（FACT_RE / OFFICIAL0_RE / TITLE_RE / BADGE_RE 等）を確認すること。"
    echo "件数を意図的に変えた場合は EXP_FACTS 等の環境変数で期待値を更新。"
    exit 1
  fi
  echo "  ✓ ok   [$label]  $got"
}

echo "[1/3] docs -> DB を復元して件数検証 ..."
python3 build/rebuild_db_from_docs.py >/dev/null
check "restore-before" $(counts gov_life_support.sqlite3)

echo "[2/3] DB -> docs を決定的に再生成 (PYTHONHASHSEED=0) ..."
PYTHONHASHSEED=0 python3 build/build_site.py >/dev/null
echo "  ✓ built"

echo "[3/3] 再生成後の docs -> DB を復元して件数検証 ..."
python3 build/rebuild_db_from_docs.py >/dev/null
check "restore-after " $(counts gov_life_support.sqlite3)

echo ""
echo "PASS  (muni=$EXP_MUNI events=$EXP_EVENTS programs=$EXP_PROGRAMS facts=$EXP_FACTS)"
echo "docs の差分は git diff で確認できます。"
