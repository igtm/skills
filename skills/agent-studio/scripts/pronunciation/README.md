# 発話欄の生成
作業ディレクトリから実行する。入力の Markdown は5列、ヘッダー2行。ID は整数とする。`<skill-dir>` は本スキルのインストール先ディレクトリ。

```bash
python3 <skill-dir>/scripts/pronunciation/prepare.py productions/<case>/script.md productions/<case>/context.json productions/<case>/script-prepared.md
python3 <skill-dir>/scripts/pronunciation/test_prepare.py
```

元の発話欄に対し案件 JSON の [ID, 元フレーズ, 読み] で範囲を確定する。前後の句読点も含めて一意に絞る。未一致、複数一致、重複範囲、単字指定はエラー。指定範囲外で `dictionary.json` の語を長い順に一度だけ変換する。英数字とアンダースコアに隣接する語は除く。字幕には触れない。標準出力は [ID, 変更前, 変更後] の配列。音声化前に必ず差分を点検する。
