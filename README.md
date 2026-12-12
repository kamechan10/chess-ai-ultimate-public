# Chess AI Ultimate Ver.1.4.34（一般公開正式版）
全画面対応・盤面拡大・マウスドラッグ＆ドロップ反映版 — Created with ChatGPT

無料・広告なし・登録不要。開発・公開者：kamechan10。独自部分はGPL-3.0-only（権利を有する範囲）、第三者の原ライセンスは維持します。
- 正式サイト: https://chess-ai-ultimate.web.app
- 公開ソース: https://github.com/kamechan10/chess-ai-ultimate-public
- 固定タグ: v1.4.34。旧タグv1.4.27.4・v1.4.28・v1.4.29・v1.4.32.1は維持。
- 通常盤の全画面切替・マウスドラッグ＆ドロップ、棋譜一括解析の高速／詳細選択、解析結果の再利用。
- 新規利用時はレーティング指定・Elo 600。駒デザイン4種類、FIDE称号基準を参考にした独自棋力区分（公式棋力の保証ではありません）。
- 既存のWeb検索、学習教材、Cloudflare Web Analytics、配信設定、Stockfish Lite・Rodent IV・Texelの公開用エンジンを維持。Fullは単体版のみ。

## 検証と公開
`python tools/check_preparation.py` / `python tools/check_release_candidate.py --online` は検証のみ。
専用公開更新ツールで既存公開ファイルのSHA照合、新タグ登録、正式版直接更新を行う。プレビュー省略。元のFirebaseデプロイ禁止設定は維持。
過去のビルド記録・監査資料は履歴として保持。VALIDATION.txtは本版の確認範囲を記録。
