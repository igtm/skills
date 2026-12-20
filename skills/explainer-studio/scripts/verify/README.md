# ローカル検証
作業ディレクトリから実行。Python 標準ライブラリのみ使用。`source.json` は信頼できる作業者が作成し、`root` と `tree` はそのファイルからの相対パス、`prefix` は対象のサブディレクトリ名と末尾の `/` を指定。GitHub recursive tree の取得済み JSON と同じリビジョンのファイル群を使う。`<skill-dir>` は本スキルのインストール先ディレクトリ。

```bash
python3 -I <skill-dir>/scripts/verify/source.py evidence/<target>/source.json
rg --no-config --hidden --no-ignore -n -F '<keyword>' productions/<case>/<target>/<path>
python3 -I <skill-dir>/scripts/verify/source.py evidence/<target>/source.json --quote <relative-path> 20 21
python3 -I <skill-dir>/scripts/verify/test.py
```

`tree.txt` は直下一覧、`files.json` は全相対パスと照合した blob ID。引用は一度に最大20行。再照合はオフラインで行い、署名や公開日時の認証とは区別する。取得済みの木を移動するときは `source.json` も更新する。
新規導入前は `name`, `version`, `source`（公式の HTTPS URL）, `published`（タイムゾーン付き公開日時）の JSON 配列に全依存を含め、次を実行する。

```bash
python3 -I <skill-dir>/scripts/verify/age.py releases.json
```

空・日時不明・168時間未満で拒否。これは投入したデータの日時検査のみ。情報源の真正性、依存の網羅、隔離の安全性は別途 `agents/verifier.md` の担当が確認する。
