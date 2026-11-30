# 原本DBの更新・再生成フロー（メンテナンス手順）

このリポジトリには元DB `gov_life_support.sqlite3` を**含めていません**（`.gitignore` で
`*.sqlite3` を除外＝内部データは非公開の方針）。一方で公開中の `docs/` には、サイト生成に
必要な全データ（制度・自治体・出典・対象/金額/内容などの facts・ライフイベント割当）が
含まれているため、**docs から原本DBを復元できます**。

これにより「DBが手元に無くても、原本を編集して再生成する」運用が可能です。

## テーブル構成（build_site.py が参照する6テーブル）
`municipalities` / `programs` / `program_municipalities` / `program_facts`
（対象者・支給額・内容給付・申請方法・条件＝各 dt/dd はここ） / `program_life_events` / `life_events`

## 更新フロー（3ステップ）

```bash
# 1) 公開中の docs から原本DBを復元
python3 build/rebuild_db_from_docs.py         # -> gov_life_support.sqlite3 を生成

# 2) 原本DBを編集（例：金額や内容の更新、新規制度の追加）
#    - 既存の項目更新/追加は program_facts を UPSERT（fact_type: target/amount/benefit/application/condition ...）
#    - 新規制度は programs + program_municipalities + program_facts を INSERT
#    - 既に docs に反映済みの加筆は、手順1の復元時点でDBに取り込まれている
#      （data/enrichment/*.csv は追加調査の元ネタとして保持）

# 3) DB から docs を再生成（CNAME/.nojekyll は保持される）
python3 build/build_site.py                    # SEIDO_DB 既定 = gov_life_support.sqlite3
```

`docs/` を commit → 公開元ブランチ（現状 `claude/seido-navi-db-publish-9t2kq4`）へマージで本番反映。

## 復元の忠実性（検証済み・2026-07-24）
`rebuild_db_from_docs.py` → `build_site.py`（**`PYTHONHASHSEED=0` 固定**）の往復再生成で：
- **掲載（index）1,869ページは現行docsとバイト完全一致**。
- **全3,058ページで facts（対象/金額/内容/出典）の内容喪失はゼロ**（機械検証済み）。
- noindex（暫定データ）1,189ページの差分は次の2点のみ＝**制度データ自体は不変**：
  1. facts の表示順が build_site の正準順（対象→金額→内容…）に整列
  2. 比較(hikaku)カテゴリの自動リンクが `classify()` で再計算（隠し列
     `benefit_description`/`target_description` を facts から近似するため一部ズレる）
→ 次回の再生成で docs は「DBの出力」に正規化され、以後は安定（fixpoint）。

> **決定性**: build_site は set 反復順が `PYTHONHASHSEED` に依存するため、
> 再生成時は `PYTHONHASHSEED=0 python3 build/build_site.py` を推奨（seed固定で完全再現）。
>
> **注意**: 元DB本体は入手できないため「元DBそのものとのバイナリ差分」は比較不可。
> 検証しているのは「復元DB→再生成した**サイト**が現行docsと一致し、内容が失われないこと」。
> 元DBにのみ在るサイト非表示の列（内部審査メモ・amount_min/max 等）は復元対象外。

## 暮らしデータ（実態統計）の年次リフレッシュ
制度データ（`gov_life_support.sqlite3`）とは独立した実態統計を、別DB
`data/livability_stats.db`（リポジトリ同梱・`reinfolib_tokyo.db` と同じ「別DB→build時結合」方式）に
持たせている。指標は long 形式（1指標1行）で、現状は次の5種：
`population`(人口) / `setai`(世帯数) / `taikijido`(待機児童数) /
`hoiku_riyou_rate`(保育サービス利用率) / `shugakumae_jinko`(就学前人口)。

- 取り込み: `build/ingest_livability_stats.py`（キー不要の公開CSV/Excel を curl で取得）。
  - 待機児童・保育: こども家庭庁「保育所等関連状況取りまとめ」表4（東京都掲載分の `d/tosei` 番号）。
  - 人口・世帯: 東京都「住民基本台帳による世帯と人口」第5表 `jyXXqv0500.csv`（階層=0 が自治体合計）。
- 表示:
  - 自治体ハブの「暮らしデータ」帯 = `build/livability_html.py` の `stats_band_html()`。
  - 横断ランキング = `build/build_site.py` の `build_kurashi_data()`（ハブ `/kurashi-data/` と
    指標別 `/kurashi-data/<key>/`）。指標を増やすには `KURASHI_INDS` に1行足すだけ。

**年に一度の更新手順**：
```bash
# 1) 出典が新年度版に更新されていたら、先に ingest_livability_stats.py 内の
#    URL / year を新しい版へ差し替える（URLを替えないと前年と同じ数値になる）。
# 2) 再取得→統計DB再構築→サイト再生成→検証 を一括実行:
bash build/refresh_stats.sh
# 3) git diff で docs の統計更新分を確認 → commit → 公開元ブランチへマージで本番反映。
```
統計DBの行数・指標内訳は `ingest_livability_stats.py` 実行時に標準出力へ表示される
（現状 5指標 × 62自治体 = 310行）。`verify.sh` は制度データの件数のみを見るため、
統計の増減では FAIL しない（ランキングページは DB 復元の対象外）。

## 補足
- `build/build_site.py` 末尾に `if __name__ == "__main__": main()` を追加済み（実行部の補完）。
- 相場・駅データ（相場グラフ等）は別DB `data/reinfolib_tokyo.db`（リポジトリ同梱）から生成。
- 復元DBは公開情報のみで構成されるため内部の審査用データは含まない。恒久的に手元DBを
  正としたい場合は、`.gitignore` に `!gov_life_support.sqlite3` の例外を足してコミットも可能。

## 写真を追加・差し替えたとき（軽量WebP）
`docs/assets/photos/cropped/` または `web/` の写真を追加・差し替えたら、再生成の前に
軽量版（WebP・幅480/960）を作ってコミットする。生成済みのものは自動で飛ばす（冪等）。

```bash
python3 build/make_webp.py
PYTHONHASHSEED=0 python3 build/build_site.py
```

`build_site.py` は `<dir>/w/<名前>-480.webp` と `-960.webp` が両方ある写真だけ
`<picture>` で WebP を出し分ける。無い写真は従来どおり JPEG のみ（表示は崩れない）。

## 制度詳細ページの「この制度の要点」枠（keybox）について
要点枠は復元パーサ（rebuild_db_from_docs.py）に拾われないよう、`class="fact"`・`<dt>`・
`class="offbtn"`・`class="badge"`・`<h2>` を使っていない。要点枠を改修するときもこの制約を守り、
必ず `bash build/verify.sh` を通すこと。

## 近くの自治体の同じ制度・特集/ガイドとの相互リンク（回遊導線）
- 隣接データ `data/kanto_neighbors.json` は `build/build_neighbors.py` で生成（国土数値情報 行政区域を
  簡略化した公開GeoJSON）。市区町村の増減や合併があったら再生成してコミットする。
  ファイルが無い場合、制度詳細の「近くの自治体の「◯◯」」欄は出ないだけで生成は失敗しない。
- 特集と制度カテゴリの対応は `build_site.py` の `FEATURE_CATS`。特集を追加したら、
  主題に直接対応するカテゴリがあれば登録する（制度詳細の「あわせて読みたい」と、
  特集本文末の「お住まいの市区町村を選ぶ」に反映される）。
- 深掘りガイドはテーマ（slug から導出）→カテゴリ `GUIDE_THEME_CID` で自動対応。

## 全国共通の国の制度（児童手当など6制度）の補完
`build/add_national_programs.py` が、未掲載の市区町村に国の制度を「全国共通の制度」として追加する
（2026-11-30 に1,033件）。内容は国の公表情報（こども家庭庁・厚生労働省・日本年金機構）で確認した範囲のみ。
- 公式ページ欄は国の制度ページ＋`#<県>-<自治体>`（UNIQUE(title, official_url) のため）。表示は「国の制度ページで確認」。
- 公式ページ・出典がすべて `.go.jp` の掲載は、ページ冒頭に「国が定める全国共通の制度です」の注記を出す（`is_national_record`）。
- noindex（needs_review）。一覧・もらえるお金診断・近くの自治体の比較には表示される。
- 金額改定（例: 児童扶養手当は毎年4月）のときは、スクリプト内の文言を直し、追加済みレコードの
  program_facts を UPDATE してから再生成する。自治体の公式ページを確認できたら、その自治体分は
  通常の掲載（自治体の公式URL・reviewed）に置き換えるのが望ましい。
