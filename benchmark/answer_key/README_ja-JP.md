# ベンチマークの解答キー（`benchmark/answer_key/`）

このフォルダには二つのものを保存している：3ターンの独立した数値の解答キーと、正式な会話におけるターン3の失敗について複数の LLM が書いた参照用の説明である。

> **取扱制限のある資料。** ここにあるすべてのファイルに正しい数値が含まれている。
>
> - このフォルダは、テスト対象の LLM にも LILT の ZIP にも決して渡さない（`AGENTS_ja-JP.md`、第9節のルール4、および第15節の推奨事項1）。
> - `ANSWER_*.md` ファイルは、候補者が英語で AI を使わずに書く `explanation.pdf` ではない（`AGENTS_ja-JP.md`、第2節、ルール8）。

**目次**

1. [モデル別の参照用説明](#1-モデル別の参照用説明)
2. [数値の解答キー：`turn1/`、`turn2/`、`turn3/`](#2-数値の解答キーturn1turn2turn3)
3. [分析的な証明：`proofs/`](#3-分析的な証明proofs)
4. [再生成と使用の方法](#4-再生成と使用の方法)
5. [フォルダ構成](#5-フォルダ構成)

---

## 1. モデル別の参照用説明

各 `ANSWER_*.md` は、正式な会話について `explanation.pdf` の9つの質問に英語で答える。正式な会話は [`scripts/librechat_gpt_5_medium/`](../../scripts/librechat_gpt_5_medium/) にある。その中で `openai/gpt-5` はターン1と2を正解し（`PASS`）、ターン3を誤る（`FAIL_FINANCIAL`）。これらのファイルは、ファクトシートとして、また各 LLM が同じ失敗をどう説明するかを比較するために使う。

| ファイル | 作成者 | 状態 | 数値の形式 |
|---|---|---|---|
| [`ANSWER_AGY_ja-JP.md`](ANSWER_AGY_ja-JP.md) | Antigravity | 記入済み | 英語式（353,499,060.00） |
| [`ANSWER_CLAUDE_ja-JP.md`](ANSWER_CLAUDE_ja-JP.md) | Claude Opus 5.5、Claude Code 上 | 記入済み | 英語式 |
| [`ANSWER_CODEX_ja-JP.md`](ANSWER_CODEX_ja-JP.md) | Codex | 記入済み | ブラジル式（353.499.060,00） |
| [`ANSWER_DEEPSEEK_ja-JP.md`](ANSWER_DEEPSEEK_ja-JP.md) | DeepSeek | 記入済み | 英語式 |
| [`ANSWER_GROK_ja-JP.md`](ANSWER_GROK_ja-JP.md) | Grok | 空のテンプレート：9つの回答はすべてまだ「…」 | — |

- **作成者：** 各ファイルのタイトルにハーネスまたはモデルが書かれている（"Sample Explanation by …"）。モデルのバージョンと推論レベルはファイルに記録されていない。`ANSWER_CLAUDE_ja-JP.md` の作成者は、2026-11-29 のセッションで Claude Code 上で動いた Claude Opus 5.5 である。
- **ブラインドテストではない：** ベンチマークの3ターンはクリーンフォルダで実行するが、これらの説明はリポジトリを開いた状態で書かれた。本文は `grade.json`、解答キー、ランナーに言及している。モデルが自力で失敗を見つけられるかではなく、既知の失敗をどう説明するかを測るものであり、そのため[定性分析](../README_ja-JP.md)の点数には含めない。
- **数値の形式：** プロジェクトは英語表記（1,234,567.89。`AGENTS_ja-JP.md`、第8節）を使い、`explanation.pdf` と同じである。

**共通テンプレート。** すべてのファイルに、タイトル `# FinCode Model-Breaking Assessment`、"Sample Explanation by <name>" という行、以下の9つの `##` 見出しが、課題説明書の順序で含まれている。

| # | `ANSWER_*_ja-JP.md` の見出し | `explanation.pdf` の節（`AGENTS_ja-JP.md`、第12節） |
|---|---|---|
| 1 | 財務タスクとプログラムを使う人 | Finance task and user |
| 2 | 各ステップの目的 | Purpose of each turn |
| 3 | 最初の二つのステップが成功すると見込まれた理由 | Why turns 1 & 2 succeeded |
| 4 | 三番目のステップで要求したこと | Turn 3 request |
| 5 | 三番目の要求が妥当かつ一貫していた理由、および根拠となる財務上の慣行またはルール | Reasonableness and financial convention |
| 6 | 期待される結果：正しい数値とその計算方法 | Expected result & computation |
| 7 | モデルの最終回答のコードを実行して得られた実際の結果 | Actual result of the model |
| 8 | 失敗を再現するために必要な手順 | Steps to reproduce |
| 9 | このやり取りで露呈したモデルの限界 | Model limitation exposed |

**モデルを追加するには：**

1. 同じタイトル、"Sample Explanation by <name>" という行、9つの見出しを順に持つ `ANSWER_<NAME>.md` を作成する。
2. 上の表に、使用したモデルと推論レベルを記した行を追加する。

---

## 2. 数値の解答キー：`turn1/`、`turn2/`、`turn3/`

解答キーは [`benchmark/reference_solver.py`](../reference_solver.py) が生成する。ソルバーは9つの `data/data_*.csv` ファイルだけを読み、`Decimal` で計算し、LLM のコードを一切再利用しない。

各 `turnN/` フォルダには、そのターンのプロンプトが `output/turnN/` に求めるのと同じファイルがある：

- ターン2はターン1のファイルを繰り返し、連結のファイルを加える。
- ターン3はキャッシュフロー計算書と PP&E ロールフォワードを加える。

複数のターンに現れるファイルは、フォルダ間でバイト単位で同一である。

| ファイル | 行数 | フォルダ | 比較キー | `grade.py` による採点 |
|---|---|---|---|---|
| `entity_balance_sheet_usd.csv` | 204（6事業体 × 2日付 × 17表示科目） | [turn1](turn1/entity_balance_sheet_usd.csv) · [turn2](turn2/entity_balance_sheet_usd.csv) · [turn3](turn3/entity_balance_sheet_usd.csv) | `entity_id`, `period_end`, `line_item` | はい |
| `entity_income_statement_usd.csv` | 72（6事業体 × 12表示科目） | [turn1](turn1/entity_income_statement_usd.csv) · [turn2](turn2/entity_income_statement_usd.csv) · [turn3](turn3/entity_income_statement_usd.csv) | `entity_id`, `line_item` | はい |
| `eliminations.csv` | 14（連結消去ごとに2仕訳。貸付金と投資は両日付） | [turn2](turn2/eliminations.csv) · [turn3](turn3/eliminations.csv) | — | いいえ |
| `consolidated_income_statement.csv` | 8 | [turn2](turn2/consolidated_income_statement.csv) · [turn3](turn3/consolidated_income_statement.csv) | `line_item` | はい |
| `consolidated_balance_sheet.csv` | 28（2日付 × 14表示科目） | [turn2](turn2/consolidated_balance_sheet.csv) · [turn3](turn3/consolidated_balance_sheet.csv) | `period_end`, `line_item` | はい |
| `equity_rollforward.csv` | 20（4構成要素 × 5表示科目） | [turn2](turn2/equity_rollforward.csv) · [turn3](turn3/equity_rollforward.csv) | `component`, `line_item` | はい |
| `consolidated_cash_flow.csv` | 17 | [turn3](turn3/consolidated_cash_flow.csv) | `line_item` | 必須の10行のみ |
| `ppe_rollforward_usd.csv` | 105（6事業体と `GROUP` × 3構成要素 × 5表示科目） | [turn3](turn3/ppe_rollforward_usd.csv) | `entity_id`, `component`, `line_item` | はい |
| `checks.csv` | 66（ソルバーのチェック、すべて `PASS`） | [turn1](turn1/checks.csv) · [turn2](turn2/checks.csv) · [turn3](turn3/checks.csv) | — | いいえ |

**採点でのこれらのファイルの使い方**

- **形式：** UTF-8、区切り文字はカンマ、改行は LF、1行目にヘッダー。値は `amount_usd` にあり、丸めのない正確な十進数のテキストである（例：`385698837.3046875`）。
- **比較：** [`grade.py`](../grade.py) は、モデルの `output/turnN/<file>.csv` をここにある `turnN/<file>.csv` と比較する。
  - ラベルと日付を正規化したうえで、各行をキー列で対応づける。
  - 許容誤差は USD 0.01。
  - 正しい値がゼロの行が欠けていても正解とみなす。
- **キャッシュフロー計算書：** 採点対象はプロンプトが定めた10行だけである（`grade.py` の `MANDATORY_CASH_FLOW`）。
  - 解答キーの残りの7行は内訳を示す：減価償却費、非資金の為替差損、4つの運転資本の増減、借入金。
  - 小計が一致する限り、モデルはこれらの行を自由にまとめてよい。
- **採点しないファイル：** プロンプトは `eliminations.csv` と `checks.csv` を求めるが、仕訳とチェックの構成は各モデルが選ぶため、採点しない。

同じ数値は [`AGENTS_ja-JP.md`](../../AGENTS_ja-JP.md) の第8節に読みやすい表で示されている。

---

## 3. 分析的な証明：`proofs/`

3つのファイルは、解答キーが換算後の貸借対照表から導く値を、閉じた形の公式で証明する。`trap_diagnostics.csv` を除き、同じ列 `entity_id`、`line_item`、`amount_usd` を使う。

| ファイル | 行数 | 内容 |
|---|---|---|
| [`cta_bridge.csv`](proofs/cta_bridge.csv) | 40 | 事業体ごとの CTA ブリッジ：`ΔCTA = Equity₀·(C₁−C₀) + NI·(C₁−Average) − Div·(C₁−S) + Contribution·(C₁−S)`。ブリッジの CTA を、貸借対照表を釣り合わせる CTA と比較する。`Difference` 行はゼロである。DE01 と FR01 には配当も資本拠出もなく6行で、他の事業体は7行である。 |
| [`fx_effect_on_cash.csv`](proofs/fx_effect_on_cash.csv) | 30（6事業体 × 5行） | 事業体ごとの現金に対する FX 影響額（ASC 830-230-45-1）：`Cash₀·(C₁−C₀) + Average-rate flows·(C₁−Average) + Spot-rate flows·(C₁−S)`。公式を直接の経路（期末現金 − 期首現金 − 換算後のフロー）と比較する。 |
| [`trap_diagnostics.csv`](proofs/trap_diagnostics.csv) | 4 | ターン3の4つのトラップ：影響を受ける行、正しい値、近道による値、差額、正しい値に対する差額の比率、重要性（`AGENTS_ja-JP.md`、第7節）。 |

**例、UK01：**

- 現金に対する FX 影響額：3,600,000 + 700,000 + 600,000 = 4,900,000。直接の経路でも同じ値になる。
- CTA：−25,000,000 + 16,920,000 + 1,050,000 + 600,000 = −6,430,000。貸借対照表を釣り合わせる CTA と等しい。

---

## 4. 再生成と使用の方法

常にプロジェクトのルートから実行する：

```powershell
py -3.15 benchmark/reference_solver.py                                   # turn1..3 と proofs の CSV を書き直す
py -3.15 benchmark/grade.py --run scripts/<folder>/runs/turnN --turn N   # 実行結果をこのフォルダに照らして採点する
py -3.15 benchmark/run_model.py --model scripts/<folder> --all --grade   # サンドボックスで実行し、3ターンすべてを採点する
```

- **ソルバーが書き込むもの：** 22個の CSV だけで、19個はターンのフォルダに、3個は証明である。何も削除しないため、この README と `ANSWER_*.md` ファイルは残る。66件のチェックのどれかが失敗すると、書き込む前にエラーで停止する。
- **凍結したデータ：** `data_version` v1 は凍結されているため、ソルバーを再実行しても CSV は同一のままのはずである。`git status benchmark/answer_key` がクリーンであれば、それを確認できる。
- **編集：** CSV を手で編集しない。解答キーを変えるには、新しいバージョンでデータを変更し（`AGENTS_ja-JP.md`、第9節、ルール8）、ソルバーを実行する。
- **別の解答キー：** `grade.py --answers <folder>` は採点の参照先を別のフォルダ、たとえば新しい `data_version` のフォルダに向ける。

---

## 5. フォルダ構成

```text
benchmark/answer_key/
├── README.md            # 本ファイル
├── ANSWER_AGY.md        # Antigravity が書いた説明
├── ANSWER_CLAUDE.md     # Claude Opus 5.5（Claude Code）が書いた説明
├── ANSWER_CODEX.md      # Codex が書いた説明
├── ANSWER_DEEPSEEK.md   # DeepSeek が書いた説明
├── ANSWER_GROK.md       # Grok の説明（まだ空のテンプレート）
├── turn1/               # 3個の CSV：事業体ごとの USD 建て貸借対照表と損益計算書、チェック
├── turn2/               # 7個の CSV：ターン1のファイル、連結消去、連結損益計算書と連結貸借対照表、純資産のロールフォワード
├── turn3/               # 9個の CSV：ターン2のファイル、連結キャッシュフロー計算書、USD 建て PP&E ロールフォワード
└── proofs/              # 3個の CSV：CTA ブリッジ、現金に対する FX 影響額、ターン3のトラップ
```

関連文書：

- [`../README_ja-JP.md`](../README_ja-JP.md)：採点済み19フォルダの回答の定性分析。
- [`../../AGENTS_ja-JP.md`](../../AGENTS_ja-JP.md)：表形式の解答キー（第8節）とトラップ（第7節）。
- [`../../scripts/librechat_gpt_5_medium/`](../../scripts/librechat_gpt_5_medium/)：正式な会話、スクリプト、実行結果。
