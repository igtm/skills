# 技術解説スタジオ 運用ガイド

## 起動例

作業ディレクトリに依頼ファイル（例：`briefs/topic.md`）を用意し、次の形式で起動する。

> explainer-studio スキルを使い、briefs/topic.md で制作チームを起動。メインは制作せず、制作責任者の終了まで介入しない。

別の題材では依頼ファイルを複製し、題材・参考・条件を変更してパスを置き換える。各役の指示書はスキル内の `agents/` にあり、実行席の割り当ては `agents/producer.md` が管理する。出力先は作業ディレクトリの `productions/` 配下に案件別フォルダを作成する。再制作は各案件の手順を使用する。

工程設計には ScreenSkills の [絵コンテ担当](https://www.screenskills.com/job-profiles/browse/animation/pre-production/storyboard-artist/) と [音響担当](https://www.screenskills.com/job-profiles/browse/animation/post-production/sound-designer-animation/) の職務説明を参照し、仮編集と音響を独立した確認工程にしている。

## 日本語の執筆と音声

- ライターは環境に `japanese-tech-writing` スキル（[k16shikano の文章規範](https://gist.github.com/k16shikano/fd287c3133457c4fd8f5601d34aa817d) 由来、`~/.agents/skills/`・`~/.claude/skills/`・`~/.codex/skills/` 等）が導入されていればそれを参照する（任意依存）。未導入の場合は `agents/writer.md` 内のフォールバック規範で執筆・推敲し、その旨を `writing-check.md` に記録する。
- 音声担当は [edge-tts](https://github.com/rany2/edge-tts) を利用する。初見審査担当は冒頭の理解を先に記録し、全編審査へ進む。

## 映像のレイアウト審査

Python 標準ライブラリ、FFmpeg、ffprobe、ImageMagick、DejaVu Sans Mono を使う。`<skill-dir>` は本スキルのインストール先ディレクトリ。

```bash
python3 <skill-dir>/scripts/snapshots.py productions/<case>/final.mp4 --at 2 28 00:42
```

動画と同じ場所の `final-qa/` に時刻とフレーム番号付きの `sheet-*.jpg`、原寸 PNG、対象動画の SHA256 と時刻を含む `index.json` を出す。現在の画像は `index.json` に記載されたものだけを使う。先頭・末尾と、隣の `captions.srt` または同名 SRT の各区間中央を採用。字幕がなければ均等に12点。`--srt` で指定、`--count` で均等抽出数変更、`--boundaries` で字幕切替前後 250ms と切替時を追加、`--out` で別フォルダに保存。時刻は秒または分:秒。動画をデコードし表示時刻から該当フレームを特定する。抽出は自動、図の意味と版面は審査担当が判定する。

字幕を隠した図の初見審査には `snapshots.py` に `--only-at --at 29 32 35 39 42 --hide-bottom 21 --out /tmp/blind-review` のように追加する。下端を隠す高さは動画全体に対するパーセントで、版面に合わせて指定する。原寸画像・一覧の両方に適用される。通常の審査とは別の出力先にする。

## 依存パッケージの公開日ポリシー

新規にパッケージや一時ツールを導入する場合は、推移依存を含め公開から **7日以上経過した版のみ** を使うことを推奨する。

- **Python (`uv`)**: `UV_EXCLUDE_NEWER='7 days'` または `--exclude-newer` を指定して `uv tool run` / `uv run` を実行する。
- **JS/TS (`pnpm`)**: `pnpm-workspace.yaml` 等で `minimumReleaseAge: 10080`（分）を設定する。
- **その他**: `scripts/verify/age.py` で公開日時の 168 時間ルールを検証する。既存のロックファイルや直接 URL・外部コマンドによる導入は設定だけでは保証できないため、プロジェクトの `AGENTS.md` 等のルールも併せて適用する。
