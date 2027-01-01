# 調べたこと

Web上の情報で、解説どうしで食い違う部分もある。実機で確かめるまでは出発点の値。

## 参考モデル
- Robot M (DDWMAKER): https://makerworld.com/models/1342778
  - 派生物の配布が禁止なので、一体印刷で動くという考え方だけ参考にした。形はオリジナル。
  - 作者の「ROBOT PARK」には B, C, E, G, M, M02 などが並ぶ。E は小型の20関節で、最小サイズは0.2mmノズル向け(0.4mm用は隙間を調整した別版)。M は C と E を合わせた22関節の発展形。

## print-in-place の技法
- 片側の隙間: 0.25mm前後から。ヒンジ0.3〜0.4mm、ボール0.35〜0.5mmという目安もある。
- 似た一体印刷マネキンは0.3mm。よく動くがポーズの保持は弱め。
- ピンは縦向きだと隙間がそろう。横向きの穴は45°のしずく形にする。
- 見えない張り出しは45°以内。底の角は面取りして1層目のつぶれを逃がす。
- 積層0.16〜0.2mm、Arachne。曲げすぎを防ぐストッパーを入れる。
- 資料: https://www.sovol3d.com/blogs/news/print-in-place-3d-printing-how-to-design-hinges-joints-and-moving-parts-that-actually-work
- 資料: https://makerworld.com/models/1843283

## Dummy 13
- v1.0 by soozafone / Lucky 13 Toys, CC BY 4.0: https://makerworld.com/en/models/638587-dummy-13-version-1-0
- 関節の寸法だけを使った。元ファイルはこのリポジトリに入れていない。

## 人体の可動域と立ち方(gen7)
検索結果の抜粋で見た値。元ページの本文は開けていないので、引用するときは確かめること。
- 股の曲げ・伸ばし・開き: https://pmc.ncbi.nlm.nih.gov/articles/PMC8167346/
- 肩・ひじ・ひざ・足首の範囲: https://pmc.ncbi.nlm.nih.gov/articles/PMC9306192/
- 首・ひじなどの正常範囲の表: https://clik.dva.gov.au/book/export/html/78034
- 立ち姿勢の重心線が足首の前を通ること: https://ouhsc.edu/bserdac/dthompso/web/namics/posture.htm
- 腰だけの可動域は良い出典が見つからず、体幹全体の値からの割り当て。
