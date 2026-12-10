# Chess AI Ultimate Ver.1.4.28（一般公開正式版）
Cloudflare Web Analytics導入・正式版表記修正版 — Created with ChatGPT

無料・広告なし・登録不要。開発・公開者：kamechan10。権利を有する独自部分はGPL-3.0-only、第三者の原ライセンスは維持します。
- 正式サイト: https://chess-ai-ultimate.web.app （Firebase Hosting / Spark）
- 公開ソース: https://github.com/kamechan10/chess-ai-ultimate-public
- 本版の固定タグ: v1.4.28（公開更新時に新規登録。既存タグv1.4.27.4は変更しない）
- Stockfish 19 Lite / Rodent IV / Texel 1.08 / 内蔵JS。エンジン・対局・解析・学習データは前版と同じ。

## 変更内容
- 本体ページだけでCloudflare Web Analyticsの公開用計測コードを使用。正式サイトのHTTPS originに完全一致する場合のみ読み込む。ローカル・プレビュー・別ドメインでは読み込まない。
- プライバシー説明・公開版表記・本版固定タグへのリンクを更新。
- 過去のビルド記録、検証資料、GPL・CC0原文と出典対応表は保持。旧版番号のあるビルド情報は履歴であり変更しない。

## ローカル確認（公開しない）
`python tools/prepare_stockfish.py`（旧版の公式ハッシュ一致ファイルを再利用）
`python tools/check_preparation.py`
`python tools/check_release_candidate.py`
`python -m http.server 8769 --bind 127.0.0.1 --directory public`

## 公開更新手順（本ZIPはデプロイ不可）
1. ローカル構成確認・個人情報点検。旧開発用リポジトリはPrivateのまま変更しない。
2. 既存の公開専用リポジトリのmainに、本版の点検済みファイルだけを追加コミット（既存履歴を維持）。作者・コミッターは公式noreply。新タグv1.4.28を固定し、旧タグは変更しない。登録用ツールは別途用意する。
3. `python tools/check_release_candidate.py --online` で匿名取得と照合。ソース一式ZIPも別途照合。対応ソース6ファイルはGitHubのみで提供し、Firebaseは35ファイルに限定。
4. Spark・既存正式サイト・公開履歴の確認後、別途プレビュー配信。プレビューでは計測しないため、解析コードの実通信・集計は正式公開後に確認する。
5. プレビュー確認後、承認された固定バージョンを正式サイトに公開。配信後SHA・WASM MIME・キャッシュ・安全ヘッダー・除外6件を確認。

`firebase.json` と `firebase.hosting-plan.json` の既存predeployガードは維持。誤公開防止のため、このZIPから直接デプロイしないでください。前版専用公開ツールは本版には使用できません。

## 検証記録
`audit/rebuild-20261210/`、`audit/android-test-20261210.txt`、`public/third-party/build-verification/` は過去の実機・ビルド記録。`VALIDATION.txt` は本版の確認状況。
