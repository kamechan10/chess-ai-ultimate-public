# Chess AI Ultimate Ver.1.4.27.4（一般公開候補版）
公開専用GitHub分離・個人情報保護対応版 — Created with ChatGPT

無料・広告なし・登録不要。開発・公開者：kamechan10。権利を有する独自部分はGPL-3.0-only、第三者の原ライセンスは維持します。
- GitHub: https://github.com/kamechan10/chess-ai-ultimate-public（公開前はPrivate）
- 公開用タグ予定: v1.4.27.4（登録・公開前はリンク未開通）
- Firebase: chess-ai-ultimate / Spark、予定URL https://chess-ai-ultimate.web.app
- Stockfish 19 Lite / Rodent IV / Texel 1.08 / 内蔵JS。対局・解析・学習のロジックは前版と同一。

## ローカル確認
`python tools/prepare_stockfish.py`（取得済みの公式ハッシュ一致ファイルを再利用）
`python tools/check_preparation.py`
`python tools/check_release_candidate.py`
`python -m http.server 8769 --bind 127.0.0.1 --directory public`

## 公開準備の変更
- 前版1.4.27.2のAndroid実機確認を反映。Rodent・Texel再生成版を維持。Stockfishは公式JS/WASM一致確認済み。
- 大容量の対応ソース6ファイルはGitHubタグの無償取得リンクを使用し、Firebase配信対象外。元ファイルはこのZIPとGitHub登録対象に保持。GPL・CC0原文、出典対応表、ビルド情報は配信対象に維持。
- 定跡287件、教材255件は前版のデータを維持。作成経緯確認は第三者権利の不存在を保証しない。
- 旧Texel診断用ページは既存の非公開開発リポジトリに保存済み。新しい公開候補ZIPからは除外。対応ソース・ビルド条件・検証ログは維持。
- 既存の手動開始CI設定を収録。追加ビルドは実行しない。

## 公開前の手順（本ZIPはデプロイ不可）
1. Stockfish公式ファイルを準備し、ローカルチェックを実施。
2. 公開専用リポジトリ `chess-ai-ultimate-public` を新規・空・Privateで作成（フォーク・インポート・既存履歴のコピーはしない）。既存の開発用リポジトリはPrivateのまま保存。新規Git履歴に公式noreplyメールのみを設定し、登録ファイル・作者/コミッター・タグ・全参照・Actions/成果物等を点検。登録用ツールは別途。
3. タグ v1.4.27.4 を最新版コミットに設定。個人情報点検と公開許可後に新設リポジトリのみ公開し、タグを変更しない。
4. `python tools/check_release_candidate.py --online` で匿名アクセスと各ファイルのSHA-256を照合。ソース一式ZIPの取得も確認。
5. Firebase CLI・Spark・サイト状態を確認し、別途プレビュー用公開手順を整備。公開プレビューはURLを知る第三者もアクセスできる点に注意。
6. 8インチ端末、公開環境のAPI、リンク、キャッシュを確認後に正式公開。Cloudflare Web Analyticsは後日。

`firebase.json` は存在しない配信先ディレクトリとpredeployガードを使用し、誤デプロイを防ぎます。実際の配信設定案は `firebase.hosting-plan.json` に保存しています（これにもpredeployガードを設定）。現段階では変更・解除しないでください。公開操作は本ZIP・専用ローカルツールでは実行しません。

## 検証記録
`audit/rebuild-20261210/` に取得済みビルドログと実行時設定。`audit/android-test-20261210.txt` に前版実機確認。`public/third-party/build-verification/` に公開用記録。
