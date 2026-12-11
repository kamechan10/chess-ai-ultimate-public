# Chess AI Ultimate Ver.1.4.29（一般公開正式版）
定跡・戦法・学習用語Web検索機能追加版 — Created with ChatGPT

無料・広告なし・登録不要。開発・公開者：kamechan10。権利を有する独自部分はGPL-3.0-only、第三者の原ライセンスは維持します。
- 正式サイト: https://chess-ai-ultimate.web.app
- 公開ソース: https://github.com/kamechan10/chess-ai-ultimate-public
- 固定タグ: v1.4.29。旧タグv1.4.27.4・v1.4.28は維持。
- 対局・定跡ブック・教材学習・用語集にWeb検索ボタンを追加。検索対象は日本語名と利用可能な英語名。格言集は変更なし。
- エンジン、棋譜、学習データ、Cloudflare Web Analytics、配信設定はVer.1.4.28と同じ。

## 検証と公開
`python tools/check_preparation.py` / `python tools/check_release_candidate.py --online` は検証のみ。
専用公開更新ツールVer.1.2で既存公開ファイルのSHA照合、新タグの登録、正式版直接更新を行う。プレビュー省略。元のFirebaseデプロイ禁止設定は維持。
過去のビルド記録・監査資料は履歴として保持。VALIDATION.txtは本版の確認範囲を記録。
