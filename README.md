# 高鉄棒V1 / HB-V1

Rev.0.1–0.21 の設計検討・数値解析・品質管理資料のアーカイブ。

**重要：全資料は研究・予備検討用です。実機の構造耐力、地盤固定、接合部、落下安全領域および独立審査は未確立であり、施工・使用は承認されていません。**

## インポート状況: INCOMPLETE

2026-12-11、コミット `ba55c4191dcf65740aa3ae9ca740f9b03ee2a0bc` までに主要成果物68件中32件（Python 12、TXT 9、CSV 11）を登録し、main から取得した Git blob SHA-1 と元ファイルの Git blob SHA-1 の全件一致を確認しました。

- 未反映の主要成果物: 36件（PDF 21、CSV 14、HTML 1）。
- 未反映の補助成果物: 79件（生成コード・グラフ・プレビュー等）。
- 対象主要成果物の期待ハッシュ: [IMPORT_EXPECTED_BLOBS.txt](IMPORT_EXPECTED_BLOBS.txt)。
- 原本を保持した全147件の別途アーカイブはローカルで SHA-256 照合済みです。GitHub 上の全件一致は未確認です。
- 同名の過去添付版は個別復元していません。

全147件のリモート照合が成功するまで、完了とは判定しません。インポート完了は設計・施工・使用承認を意味しません。

## チャット履歴: PARTIAL

- [プロジェクトのチャット履歴・開発経緯（暫定記録）](history/PROJECT_CHAT_HISTORY_PARTIAL.md): Rev.0.1〜0.21、確認できるユーザー発言、回答概要、成果物名、GitHub反映記録。
- 原文の完全なエクスポートは未取得。要約を全文記録とみなさない。
- 原本取得後、対象メッセージと添付の件数・ハッシュを照合するまで履歴保管も未完了。
- このリポジトリは公開設定。アカウント全体のエクスポートや対象外情報は登録しない。

## Rev.0.23 — 原本追加反映・転送準備

監査時点のコミット: `0988b24602b74f559c5643815bcd9dd2fba5b6cd`。

原本一致済みのCSV 8件を追加。主要成果物40/68、旧台帳全体40/147（Python12、TXT9、CSV19）。残り107件（主要28、補助79）とRev.0.21 PDF別版1件が未反映。更新後の確認対象は148件、反映済み40件。チャット原文は未取得。

転送用パッケージをローカルで生成し、模擬Gitリモートで148/148バイト一致、再実行時の差分なし、既存異版の衝突時の中止、README保持を確認。実GitHubへの一括pushは未実施。

状態: ARTIFACT_IMPORT_INCOMPLETE / CHAT_HISTORY_PARTIAL / DESIGN_RELEASE_HOLD。

## Rev.0.24 — チャット原文取得・検証の準備

監査対象: `703deb564d068c7e1176d276a02bc7234c0514ef`。主要成果物41/68件（Python12、TXT9、CSV20）。追加のRev.0.13荷重CSVは期待blob SHA-1と一致。旧台帳147件＋別版PDF1件を対象にすると41/148件、未反映107件。新規管理・監査ツールはこの基準件数に含めない。

[tools/extract_project_chat.py](tools/extract_project_chat.py) は公式エクスポートから明示した会話IDのオブジェクトを抽出し、全mappingノード・分岐・メッセージを保持した正規化JSONとSHA-256台帳をローカル出力する。模擬データによる抽出、分岐保持、無関係会話の除外、照合、上書き拒否、改変検知、存在しないIDの拒否を確認済み。実際の公式エクスポート未取得。分割エクスポート非対応、添付原本未検証。抽出ツールはアップロードを行わない。公開前に個人情報等の確認が必要。

```text
python tools/extract_project_chat.py list --source export.zip --title-contains 高鉄棒
python tools/extract_project_chat.py extract --source export.zip --id CONVERSATION_ID --out ../hbv1-private-chat
python tools/extract_project_chat.py verify --source export.zip --id CONVERSATION_ID --out ../hbv1-private-chat
```

原文全体の保存および全成果物のリモート反映は INCOMPLETE。設計承認は HOLD。

## Rev.0.24 — 全148件の固定台帳・検証ツール

監査対象コミット: `f0db37ee8c510e6ab3db0b7513f0a9d4b2064f54`。

- 追加登録: `HB-V1_force_ranges_rev13.csv`。元の75データ行、8,881 bytes、Git blob SHA-1 `84dd4a5d68cb4bd86c574e54b2d59e9fc75bc27b` と一致。
- 既知の成果物148件（主要68、補助79、PDF別版1）の全パスと期待ハッシュ: [IMPORT_EXPECTED_BLOBS_REV24.txt](IMPORT_EXPECTED_BLOBS_REV24.txt)。ローカル転送パッケージの台帳から作成し、Git blob SHA-1 `ec687595e2255e970b2d17c67013c03b2d91901c` の一致を確認。
- GitHubから41件を再取得して全件ハッシュ一致。未反映107件（主要27、補助79、PDF別版1）。台帳や監査ツールなどの管理用ファイルはこの148件に含めない。
- [検証プログラム](tools/verify_repository.py) はコミット内の固定台帳、全パス、Git blobハッシュと実バイトを検査。ローカル模擬Gitリポジトリで全148件一致、欠落1件＋改変1件の検出、台帳改変の拒否を試験済み。
- 作業環境からGitHubへの直接Git接続はDNS解決失敗。実リモートへの残りのバイナリ・大容量データの転送は未実施。
- チャット原文エクスポートは未取得。過去の同名添付の全版は未確認。

全成果物を転送した後、以下で確認する。

```bash
git fetch origin main
python tools/verify_repository.py --ref origin/main
```

148/148 ARTIFACTS_PASS は既知の成果物の一致のみを示す。チャット原文・未取得の旧版の完全性や設計承認を意味しない。

状態: ARTIFACT_IMPORT_INCOMPLETE / CHAT_HISTORY_PARTIAL / DESIGN_RELEASE_HOLD。

## Rev.0.25 — バイナリ・HTML原本追加転送

監査対象: `4653747a199ed782f6d057dd00ec35457bb12e25` / Git tree `a8cc6327084ae2d69c21696e1fdb3020a8e1f10f`（非切捨て）。固定台帳148件を照合し、45件一致、103件未反映、0件不一致。今回の追加: Rev.0.20 PDF、Rev.0.10 HTML、Rev.0.16・0.18報告書生成コード。PDFはBase64から原本blobを作成し、HTMLは抽出テキストを原本blobと照合して登録。大容量CSVの抽出は原本の精度・全行を保証できないため未登録。直接Git接続はDNS解決不可。チャット全文エクスポート未取得。

[全148件の照合結果](history/ARCHIVE_AUDIT_REV25.csv)。このCSVは管理資料であり固定台帳148件には含めない。

状態: ARTIFACT_IMPORT_INCOMPLETE / CHAT_HISTORY_PARTIAL / DESIGN_RELEASE_HOLD。

## Rev.0.26 — 報告書生成コードとビューア原本の追加登録

2026-12-12 JST。監査対象コミット `5bbee3e160969e98f254667d843699bf6173f912`、Git tree `484613113b08bbb21ff06934d3032b3b60a38cd1`（非切捨て）。固定台帳148件のうち 49件一致、99件未反映、0件ハッシュ不一致。追加4件は `_hb10/viewer.js`、`_hb11/report.py`、`_hb12/make_report.py`、`_hb17/report.py`。すべて元のGit blob SHA-1と一致し、登録後のファイル取得でも確認。viewer.jsは原本一致済みHTMLからscript部分を抽出した。生成コードはZIP収録原本から転送し、再生成はしていない。

[全148件の監査台帳 Rev.0.26](history/ARCHIVE_AUDIT_REV26.csv)。残存99件はPDF21、時系列CSV5、補助成果物73。直接Git通信は2026-12-12にもDNS解決失敗。既存のRev.0.23転送パッケージの外側・内側ZIPのCRC検査に合格。チャット原文は未取得、過去同名添付全版の完全性は未確立。管理用監査資料は固定148件に加算しない。

状態: ARTIFACT_IMPORT_INCOMPLETE / CHAT_HISTORY_PARTIAL / DESIGN_RELEASE_HOLD。
