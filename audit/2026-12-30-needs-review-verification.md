# 暫定表示（needs_review）制度の公式ページ照合 2026-12-30

## 方法
- 対象: 自治体独自の needs_review 941件（国の制度1,033件は設計上 noindex のため対象外）。
- 941件の official_url を取得（884件取得成功）し、各 fact の**数値がすべて公式ページに存在**し、
  **主要な漢字語の5割以上が一致**し、制度名が一致するものを「照合済み」とした（目視抜き取り12件中12件一致）。
- 「公式ページでご確認ください」等の定型文だけの記録（就学援助など74件）は内容が薄いため対象外。

## 結果
- 照合済み 420件。ただし個別ページの index には『金額』が必要（build_site.py の no_amount ゲート）で、
  復元パーサは noindex を needs_review に戻すため、金額の無い照合済み記録は次回復元で暫定に戻る（掲載日の更新のみ残る）。
- 公式ページの金額を目視で確認し amount を追加した 13件が index 化（index 6019→6032）:
  794 青ヶ島 ヘリ運賃助成 / 485 中央区 里帰り妊婦健診 / 1788 世田谷・1790 練馬・1791 港 帯状疱疹 / 4342 流山 風しん / 4344 流山・4634 座間 肺炎球菌 / 4610 川崎 訪問理美容 / 4678 横須賀 施設入浴 / 4782 逗子 不育症 / 6148 南房総 配食 / 5933 我孫子 理髪
- 除外した誤帰属の例: 清川村『子育て世帯リフレッシュ事業』の月額4,500円は同ページのおむつ助成の額、茂原市『家族介護慰労金』ページの年6万円は介護用品支給の額。

## 残課題
### 公式ページが取得できない（404・403・接続不可）64件 → URL移転の可能性。新URLの調査が必要
- 395 豊島区 国民年金保険料の免除等 (404) https://www.city.toshima.lg.jp/116/tetsuzuki/nenkin/nenkin/008389.html
- 792 御蔵島村 子ども医療費助成制度 (000) https://mikurasima.jp/data/reiki_int/reiki_taikei/r_taikei_08.html
- 800 立川市 義務教育就学児医療費助成制度 (404) https://www.city.tachikawa.lg.jp/kosodate/m-kosodate/1004939/1004957/1004966.html
- 878 青ヶ島村 紙おむつ等支給 (403) https://www1.g-reiki.net/vill.aogashima.tokyo/reiki_honbun/g163RG00000367.html
- 879 青ヶ島村 高校生等医療費助成 (403) https://www1.g-reiki.net/vill.aogashima.tokyo/reiki_honbun/g163RG00000386.html
- 881 青ヶ島村 高齢者肺炎球菌予防接種費助成 (403) https://www1.g-reiki.net/vill.aogashima.tokyo/reiki_honbun/g163RG00000290.html
- 904 青ヶ島村 重度身体障害者住宅設備改善費給付 (403) https://www1.g-reiki.net/vill.aogashima.tokyo/reiki_honbun/g163RG00000286.html
- 1170 稲城市 高齢者住宅「ジョイハウスたまがわ」 (404) https://www.city.inagi.tokyo.jp/kenko/koureifukushi/1003479/1013241.html
- 1191 東村山市 住居確保給付金（家賃補助） (403) https://www.city.higashimurayama.tokyo.jp/kenko/komatta/jyukyokakuhokyuhukin.html
- 1197 東村山市 高額介護サービス費 (403) https://www.city.higashimurayama.tokyo.jp/kenko/korei/kaigohoken/service/hutankeigen/kougakukaigo.html
- 1437 日の出町 日の出町 住居確保給付金 (000) https://kurashinosoudan.net/jyutakukakuhokyuufu
- 1444 奥多摩町 奥多摩町 住居確保給付金 (000) https://kurashinosoudan.net/jyutakukakuhokyuufu
- 1447 檜原村 檜原村 住居確保給付金 (000) https://kurashinosoudan.net/jyutakukakuhokyuufu
- 1505 小平市 自動通話録音機の無料貸出 (404) https://www.city.kodaira.tokyo.jp/kurashi/106/106786.html
- 1514 日野市 自動通話録音機の無料貸出 (404) https://www.city.hino.lg.jp/kurashi/annzen/torikumi/1011878.html
- 1811 東村山市 帯状疱疹ワクチン予防接種費用助成 (403) https://www.city.higashimurayama.tokyo.jp/kenko/kenko/seijinhoken/kansen/taijohoushin_yobou.html
- 1827 御蔵島村 帯状疱疹ワクチン予防接種費用助成 (000) https://www.mikurasima.jp/
- 1828 青ヶ島村 帯状疱疹ワクチン予防接種費用助成 (200) https://www.vill.aogashima.tokyo.jp/
- 1849 東村山市 国民年金保険料の免除・納付猶予 (403) https://www.city.higashimurayama.tokyo.jp/kurashi/zei/nenkin/menjyo.html
- 1863 瑞穂町 国民年金保険料の免除・納付猶予 (404) https://www.town.mizuho.tokyo.jp/kurashi/003/002/p001204.html
- 1873 御蔵島村 国民年金保険料の免除・納付猶予 (000) https://www.mikurasima.jp/
- 1874 青ヶ島村 国民年金保険料の免除・納付猶予 (200) https://www.vill.aogashima.tokyo.jp/
- 2084 昭島市 昭島市誕生祝記念品贈呈事業・バースデーサポートあきしま (404) https://www.city.akishima.lg.jp/s0585/010/010/130/010/20150626131752.html
- 2089 東村山市 東村山市ファーストバースデーサポート事業 (403) https://www.city.higashimurayama.tokyo.jp/kosodate/kodomokenko/1saiijo/FirstBirthday.html
- 2090 国分寺市 国分寺市ファーストバースデーサポート事業 (404) https://www.city.kokubunji.tokyo.jp/kurashi/kodomo/shussan/1029975.html
- 2142 奥多摩町 奥多摩町 定住支援（家賃補助・転居費用補助） (404) https://www.town.okutama.tokyo.jp/1/wakamonoteijusuishinka/ijuteijujoho/2/561.html
- 2172 狛江市 狛江市奨学資金 (404) https://www.komae.ed.jp/index.cfm/7,4735,35,html
- 2178 青ヶ島村 青ヶ島村出身高校生の奨学金支給 (404) https://www.vill.aogashima.tokyo.jp/office/reiki_int/reiki_honbun/g163RG00000149.html
- 2340 大島町 大島町 高額療養費・限度額適用認定（国保・後期高齢） (404) https://www.town.oshima.tokyo.jp/soshiki/jumin/kougakuryouyouhi.html
- 2361 目黒区 目黒区 就学援助制度 (403) https://www.city.meguro.tokyo.jp/kurashi/gakko/gakko_josei/shugakuenjo/
- 2479 奥多摩町 奥多摩町配食サービス（介護保険市町村特別給付） (000) http://www.town.okutama.tokyo.jp/reiki_int/reiki_honbun/k800RG00000635.html
- 2484 品川区 品川区高齢者地域配食サービス (404) https://www.city.shinagawa.tokyo.jp/ct/other000068500/haisyoku.pdf
- 2485 中野区 中野区お弁当・見守りサービス（高齢者配食） (404) https://www.city.tokyo-nakano.lg.jp/dept/172000/d031000.html
- 2496 多摩市 多摩市配食サービス（安否確認付き事業者一覧） (404) https://www.city.tama.lg.jp/kenkofukushi/1008237/koureisha/index.html
- 2497 羽村市 羽村市配食サービス (404) https://www.city.hamura.tokyo.jp/0000003008.html
- 2546 北区 北区 長寿のお祝い (404) https://www.city.kita.tokyo.jp/choju/faq/kenko/koresha/kor004.html
- 2553 小金井市 小金井市 敬老事業（100歳訪問・記念品贈呈） (404) https://www.city.koganei.lg.jp/shisei/461/pressrelease/r6/press20240902.html
- 2560 東大和市 東大和市 長寿祝金 (000) http://www.city.higashiyamato.lg.jp/reiki/reiki_honbun/g144RG00000352.html
- 2707 狛江市 狛江市 認可外保育施設等 利用補助（幼児教育・保育の無償化） (000) https://www.city.komae.tokyo.jp/index.cfm/43,100161,586,3431,html
- 2771 国分寺市 国分寺市 就労支援（自立生活サポートセンターこくぶんじ） (404) https://www.city.kokubunji.tokyo.jp/kurashi/1011730/1011778/1008746.html
- 2851 狛江市 狛江市 高齢者配食サービス（見守り・安否確認付き） (404) https://www.city.komae.tokyo.jp/index.cfm/44,4446,340,3398,html
- 2933 青梅市 青梅市 生活福祉資金貸付のご案内 (404) https://www.city.ome.tokyo.jp/soshiki/27/61.html
- 2940 葛飾区 葛飾区 生活福祉資金（福祉資金・教育支援資金・緊急小口資金）のご案内 (404) https://www.city.katsushika.lg.jp/kurashi/1000055/1002320/1002328.html
- 2954 大島町 大島町 移住者向け町営住宅（目的外使用） (404) https://www.town.oshima.tokyo.jp/soshiki/kensetsu/jutakumokutekigai.html
- 3421 日光市 産後ケア事業 (404) https://www.city.nikko.lg.jp/kenkou/akatyanngaumaretara.html
- 3473 常陸太田市 産後ケア事業 (200) https://www.city.hitachiota.ibaraki.jp/page/page008455.html
- 3478 那須烏山市 産後ケア事業 (200) https://www.city.nasukarasuyama.lg.jp/page/page003227.html
- 4722 秦野市 産婦健康診査費用助成 (404) https://www.city.hadano.kanagawa.jp/www/contents/1590800313368/index.html
- 4755 茅ヶ崎市 敬老祝金の贈呈 (404) https://www.city.chigasaki.kanagawa.jp/otoshiyori/ikigai/1030478.html
- 4822 鎌倉市 新生児聴覚検査費補助金 (404) https://www.city.kamakura.kanagawa.jp/skenkou/kenshin0sai.html
- 4823 鎌倉市 1か月児健康診査費補助金 (404) https://www.city.kamakura.kanagawa.jp/skenkou/kenshin0sai.html
- 4884 松田町 高齢者見守りサポート事業 (404) https://town.matsuda.kanagawa.jp/soshiki/7/mimamori.html
- 4903 真鶴町 敬老祝金 (000) http://www.town.manazuru.kanagawa.jp/kenko_fukushi/koreshasogoshien/281.html
- 4987 朝霞市 高齢者入浴助成 (404) https://www.city.asaka.lg.jp/soshiki/23/koureisyafukushi-service.html
- 5058 飯能市 ご長寿をお祝いします(敬老) (404) https://www.city.hanno.lg.jp/article/detail/552
- 5484 長瀞町 高齢者配食サービス (404) https://www.town.nagatoro.saitama.jp/life/kourei-haishoku/
- 5551 小川町 帯状疱疹ワクチン予防接種 (404) https://www.town.ogawa.saitama.jp/gyosei/sosiki/7/4/7/4914.html
- 5754 戸田市 新生児聴覚スクリーニング検査助成 (404) https://www.city.toda.saitama.jp/soshiki/250/health-ninpu-kenkousinsa.html
- 5776 ときがわ町 1か月児健康診査費用助成 (200) https://www.town.tokigawa.lg.jp/info/3275
- 5787 所沢市 妊娠を希望する女性等の風しん任意予防接種接種料の助成 (404) https://www.city.tokorozawa.saitama.jp/kenko/oshirase/hushinninijyosei.html
- 5806 鶴ヶ島市 訪問理美容サービス (200) https://www.city.tsurugashima.lg.jp/page/page001151.html
- 6413 横芝光町 不育症検査費用の助成 (404) https://www.town.yokoshibahikari.chiba.jp/soshiki/11/15207.html
- 6583 常陸太田市 常陸太田市高齢者バス利用促進助成金 (200) https://www.city.hitachiota.ibaraki.jp/page/page004203.html
- 7853 ふじみ野市 就学援助 (404) https://www.city.fujimino.saitama.jp/lifescenekarasagasu/nyuen_nyugaku/12636.html

### 記載の数値が公式ページに見つからない 27件（表記揺れか、内容が古い可能性）
- 51 世田谷区 子ども等医療助成費の払い戻しの申請 不一致: [['18']]
- 319 墨田区 国民健康保険 高額医療・高額介護合算療養費 不一致: [['500']]
- 370 大田区 転入届（区外から大田区へ） 不一致: [['17']]
- 480 練馬区 認可外保育施設等の保育料への各種助成 不一致: [['160']]
- 578 文京区 転出届（文京区から区外や国外に引越しされる方） 不一致: [['14']]
- 602 台東区 転入・転居・転出・世帯変更の届出 不一致: [['30']]
- 641 大田区 後期高齢者医療 限度区分記載入り資格確認書 不一致: [['31']]
- 667 板橋区 負担限度額認定 不一致: [['80.9']]
- 742 江東区 地球温暖化防止設備導入助成 不一致: [['16']]
- 922 御蔵島村 高齢者緊急通報システム 不一致: [['65'], ['65']]
- 1794 文京区 帯状疱疹ワクチン予防接種費用助成 不一致: [['64']]
- 1807 昭島市 帯状疱疹ワクチン予防接種費用助成 不一致: [['65', '64']]
- 1809 町田市 帯状疱疹ワクチン予防接種費用助成 不一致: [['64']]
- 1814 東大和市 帯状疱疹ワクチン予防接種費用助成 不一致: [['64']]
- 1818 多摩市 帯状疱疹ワクチン予防接種費用助成 不一致: [['64']]
- 1822 八丈町 帯状疱疹ワクチン予防接種費用助成 不一致: [['65', '64']]
- 1867 八丈町 国民年金保険料の免除・納付猶予 不一致: [['50']]
- 1945 台東区 長寿のお祝い（満100歳到達者） 不一致: [['100'], ['100'], ['100']]
- 1991 日の出町 木造住宅耐震 診断費・改修費助成金交付制度 不一致: [['56']]
- 2080 立川市 立川市ファーストバースデーサポート事業 不一致: [['31']]
- 2330 武蔵村山市 武蔵村山市 高額療養費・限度額適用認定（国保・後期高齢） 不一致: [['74']]
- 2499 武蔵野市 武蔵野市食事サービス 不一致: [['65'], ['500']]
- 2651 北区 北区 要介護高齢者等寝具乾燥サービス 不一致: [['40']]
- 2713 稲城市 稲城市 認可外保育（東京都認証保育所利用者利用料補助金） 不一致: [['160']]
- 2723 八丈町 八丈町 一時預かり保育 不一致: [['350']]
- 4821 鎌倉市 産後のお母さん向け配食サービス 不一致: [['60'], ['60']]
- 4947 上尾市 高齢者肺炎球菌ワクチン予防接種公費助成(市独自66歳以上対象) 不一致: [['64']]

## 追補（同日・第2弾）定型文だけだった記録に公式の金額を追加し 48件を正式掲載（index 6032→6080）
- 住居確保給付金 21件: 公式ページの家賃補助の支給上限額（月額・世帯人数別）を追加し、「公式ページでご確認ください」の定型文を削除。
  厚木・鎌倉・綾瀬・三浦・川越・越谷・春日部・上尾・朝霞・羽生・市川・習志野・成田・木更津・我孫子・印西・銚子・富津・鴨川・水戸・守谷。
  真岡市・大網白里市は上限額の直接記載がないため見送り。
- 就学援助 27件: 新入学学用品費（入学準備金）を公式ページまたは公式のお知らせPDFから追加（PDF由来は evidence_url にPDFのURL）。
  国の基準額は小学校64,300円・中学校81,000円だが、柏・平塚・我孫子・茂原・熊谷・水戸・みどりは57,060円・63,000円、
  筑西は入学準備援助費 小44,300円・中77,000円と記載（公式記載のとおり掲載）。
  対象範囲の注記（4月認定者のみ・入学前支給との関係）は各ページの記載どおりに個別に書き分けた。
- 未対応: 就学援助のうち金額記載がページ・PDFから読み取れない約47件、住居確保給付金8件。

## 追補（第3弾）就学援助の残り・移転先URLの是正

### 1. 就学援助 24件に金額を追加（すべて公式ページ・公式PDFの記載どおり）
- PDF（通知・案内）から: 7856 行田、7861 富士見、7864 日高、7866 船橋、7896 北茨城、7901 鹿沼
- 下層ページから: 7831 藤沢、7836 秦野、7838 綾瀬、7839 三浦、7841 川口、7843 越谷、7850 入間、
  7852 鴻巣、7858 飯能、7863 蓮田、7867 松戸、7870 流山、7871 習志野、7873 木更津、7875 鎌ケ谷、
  7878 旭、7888 守谷、7893 石岡
- 注意: 7841 川口は「小学校54,060円・中学校63,000円」と記載。国の基準（小57,060円）より低い。
  7896 北茨城・7863 蓮田は 57,060円/63,000円。いずれも 2027年1〜3月に新年度額へ更新されるか再確認する。
- 付記（対象・条件）は各ページの記載ごとに個別に書いた（自治体をまたいで共通化しない）。
- 見送り: 7868 市川（PDFの文字が崩れて読めない）、7853 ふじみ野（公式ページ消失・検索でも移転先なし）。

### 2. 公式ページの移転（自動転送）を追跡して URL を是正
| ID | 制度 | 新URL | 追加・修正した事実 |
|---|---|---|---|
| 3473 | 常陸太田 産後ケア | city.hitachiota.ibaraki.jp/kosodate/tanjo/page008455.html | URLのみ |
| 3478 | 那須烏山 産後ケア | city.nasukarasuyama.lg.jp/…/page003227.html | 対象を「産後1年未満」に修正 |
| 5806 | 鶴ヶ島 訪問理美容 | city.tsurugashima.lg.jp/…/page001151.html | URLのみ |
| 6583 | 常陸太田 高齢者バス | city.hitachiota.ibaraki.jp/kurashi/sumai-traffic/traffic/page004203.html | 運賃半額（ページ記載の通常運賃を併記） |
| 5776 | ときがわ 1か月児健診 | town.tokigawa.lg.jp/…/1month-kennkousinnsa.pdf | 上限6,000円・対象・申請方法 |

### 3. 公式ページが消えた（404）制度の移転先を検索で特定（検索結果の公式URLを直接取得して照合）
| ID | 制度 | 新URL | 追加・修正した事実 |
|---|---|---|---|
| 4822 | 鎌倉 新生児聴覚検査 | city.kamakura.kanagawa.jp/boshi/sinnseijityoukaku.html | AABR 3,000円・OAE 1,500円 |
| 4823 | 鎌倉 1か月児健診 | city.kamakura.kanagawa.jp/boshi/1kagetujikennsinn.html | 上限3,000円 |
| 4722 | 秦野 産婦健診 | city.hadano.kanagawa.jp/kosodate/mokuteki/2/4/1601.html | 1回5,000円まで |
| 5551 | 小川町 帯状疱疹ワクチン | town.ogawa.saitama.jp/gyosei/sosiki/7/4/7/6677.html | 自己負担 生5,830円・不活化19,990円 |
| 5754 | 戸田 新生児聴覚 | city.toda.saitama.jp/site/dacco/health-ninpu-kenkousinsa.html | URLのみ（助成額の記載なし） |
| 2090 | 国分寺 ファーストバースデー | city.kokubunji.tokyo.jp/…/1028491.html | QUOカードPay 6万円相当 |
| 3421 | 日光 産後ケア | city.nikko.lg.jp/soshiki/5/1022/10/2/7440.html | 令和8年4月から利用料無料 |
| 800 | 立川 マル子 | city.tachikawa.lg.jp/…/1028397.html | 保険診療の自己負担分を助成 |
| 5484 | 長瀞 配食 | town.nagatoro.saitama.jp/life/長瀞町高齢者配食サービスのご案内/ | 町が見守り費用1食200円を負担 |
| 2084 | 昭島 誕生祝・バースデーサポート | city.akishima.lg.jp/…/1003743.html | URLのみ（ギフト券の額の記載なし） |
| 4987 | 朝霞 高齢者入浴助成 | city.asaka.lg.jp/soshiki/58/nyuyoku.html | 2027年3月末で新規受付終了を追記 |

### 4. 見送り・要対応
- 2142 奥多摩 定住支援: 現行ページに「家賃補助・転居費用補助」の記載がなく、制度名そのものが確認できない。据え置き。
- 2172 狛江市奨学資金: 検索結果では令和7年に条例廃止とされるが、公式ページは消失しており本文で確認できず。据え置き（廃止扱いは要確認）。
- 2485 中野・2497 羽村・2553 小金井: 検索に出たURLも 404。据え置き。
- 常陸太田（3473・6583）など転送先が見つかったもの以外の 404 約30件は未着手。

### 結果
- index 6080 → 6114（+34）。facts 36663 → 36698。verify PASS、リンク切れ 0。

## 追補（第4弾）国の共通ページを仮出典にしていた制度を、自治体公式ページで確認

### 背景
暫定表示の残り1,879件のうち1,033件は、出典が国の共通ページ（こども家庭庁・厚労省・年金機構）のままの「自治体ページ未確認」記録だった
（出産育児一時金254、国民年金免除242、妊婦のための支援給付220、国保高額療養費161、児童手当93、児童扶養手当63）。
同じ制度で自治体ページを確認済みの記録は既に正式掲載されているため、検索需要の大きい3制度から自治体公式ページを探して確認した。

### 方法
- 各自治体の公式サイト（同じ自治体の他制度で使っている公式ドメイン）をトップから巡回し、制度名のリンクを探索。
- 見つかったページ本文に、制度名・現行の金額（児童手当 15,000/10,000/30,000円、児童扶養手当 48,050円・11,350円、
  妊婦支援給付 5万円）が載っていることを機械判定し、文脈を目視確認してから採用。
- 金額はページ記載どおり。自治体独自の上乗せ・電子地域通貨での受取（鹿沼市 各10万円、桐生市 桐ペイ、館林市 ぽんちゃんPay、
  伊勢崎市 ISECA、表示はページ記載どおり）や、給付名が異なる自治体（三郷市・ふじみ野市・境町・みどり市など）は個別に記載。
- ページで確認できなかった事実（支給月など）は、出典を国のページのまま残した。

### 結果
| 制度 | 自治体ページで確認 | 残り（暫定） |
|---|---|---|
| 児童手当 | 55件 | 38件 |
| 児童扶養手当 | 19件 | 44件 |
| 妊婦のための支援給付 | 106件 | 114件 |
- index 6114 → 6294（+180）。facts 36698（増減なし）。verify PASS、リンク切れ 0。
- 残りは、公式サイトが本環境から接続できない自治体（許可追加が一部拒否された）か、金額記載ページが見つからなかったもの。

## 追補（第5弾）国保の出産育児一時金・高額療養費を自治体公式ページで確認

- 方法は第4弾と同じ（自治体公式サイトを巡回 → 本文の制度名・金額を機械判定 → 文脈を目視確認）。
  - 出産育児一時金: 見出しに制度名、本文に「50万円」と「国民健康保険／国保」。48万8千円（産科医療補償制度の対象外の出産など）を
    記載しているページ（54件）は注記として併記。
  - 高額療養費: 見出しに制度名、本文に限度額式「80,100円＋（医療費−267,000円）×1%」と「国民健康保険」。
    限度額表が画像のページなどは判定に通らず見送り。
- 結果: 出産育児一時金 76件、高額療養費 18件を確認（計94件）。index 6294 → 6388。verify PASS、リンク切れ 0。

### 接続許可の上限
- 公式サイトに接続できない自治体が77あり、許可の追加を申請したが、1ホストの追加も拒否された。
  推測ですが、環境の許可ホスト数の上限（約300件）に達している。これらの自治体の確認は、別環境を用意しない限り進められない。

## 追補（第6弾）高額療養費の限度額改定（令和8年8月）への追随と、所得制限額の更新

### 発見した誤り（是正済み）
- 高額療養費の自己負担限度額は令和8年8月診療分から改定（70歳未満の区分ウ 80,100円＋1% → 85,800円＋（医療費−286,000円）×1%、
  年間上限の新設など）。サイトには改定前の額を現行として載せた記録が残っていた。
  - 第5弾で追加した国保の高額療養費18件: 14件は公式ページが新しい額 → 新しい額に修正。4件（狭山・鋸南・長生・高萩）は
    公式ページが改定前の表のまま → 例示の数字を外した。
  - 東京の高額療養費・限度額適用認定 14件（多摩・昭島・立川・国立・三鷹・武蔵野・足立〔後期高齢〕・羽村・府中・東大和・稲城・
    清瀬・狛江・調布）: 公式ページを再取得し、新しい額が載っている12件は新しい額へ。狛江（ページが旧表）と調布（ページ消失）は数字を外した。
- 東京都の所得制限額（児童育成手当・マル障・心身障害者福祉手当など。扶養0人で366万1千円 → 375万8千円）:
  公式ページが新額に更新済みの18件を修正。公式ページが旧額のまま・接続不可の数件（新島村、東村山市など）は出典どおり据え置き。

### 追加確認
- 国保の高額療養費: 新しい限度額で判定し直し、22件を追加確認（計40件）。

### 判断
- マル障・ひとり親医療費助成の自己負担上限（外来18,000円・57,600円）は、公式ページが現在もこの額のため据え置き。
  高額療養費の改定に連動して見直されるかは「わからない」（公式発表を確認できていない）。
- 国民年金保険料の免除（暫定303件）は、全国共通で窓口も年金事務所のため、自治体別に正式掲載すると内容の薄い量産ページになる
  おそれがあり、着手しない。

### 結果
- index 6388 → 6410（+22）。verify PASS、リンク切れ 0。
