# uakiti_nascimento_fincode

[英語](README.md) · [ポルトガル語](README_pt-BR.md) · [日本語](README_ja-JP.md)

> Python と SQL で Multi-Currency Consolidation Engine を構築する。為替レートテーブル、勘定科目マッピング、子会社残高、グループ内取引の連結消去、CTA の自動計算を備える。

完全なガイド（ルール、提出の手順、トラップ、チェックリスト）は、プロジェクトの主文書である [`AGENTS_ja-JP.md`](AGENTS_ja-JP.md) にある。

## 基本情報

| 項目 | 説明 |
|---|---|
| 目的 | LILT の **FinCode Model-Breaking Assessment**：`openai/gpt-5`（推論 medium、OpenRouter 経由の LibreChat）との英語による3ターンの会話で、ターン3のコードが明示された会計ルールを誤るもの |
| ベンチマーク | 同じ3つのプロンプトを26のモデルフォルダで実行する：チャット12、エージェント型ハーネス14（Claude Code、Codex、Antigravity CLI、Grok CLI、OpenCode）。各スクリプトは編集せずに実行し、独立した解答キーに照らして採点する |
| テーマ | 多通貨の決算と連結：三表モデル、ロールフォワード、FX 換算、連結 |
| グループ | *Meridian Table Foods*（架空）、US GAAP、USD 表示。親会社 US01 と100%子会社 UK01 (GBP)、DE01 (EUR)、FR01 (EUR)、BR01 (BRL)、JP01 (JPY) |
| 会計年度 | 2025（2024-12-31 から 2025-12-31 まで） |
| 基準 | ASC 830-30（換算）、ASC 830-20（再測定）、ASC 810（連結）、ASC 230 および ASC 830-230（キャッシュフロー計算書） |
| データ | マイグレーションで生成した SQLite を9つの CSV `data/data_*.csv` にエクスポート（小数点はピリオド、桁区切りなし、丸めなし） |
| ツール | Python 3.15、標準ライブラリのみ（`scripts/` のExcelワークブック用スクリプトを除く）。LLM のスクリプトは Python 3.13.15、pandas 3.1.1、numpy 2.5.5 でテストする |
| 成果物 | `conversation.json`、`explanation.pdf`、`data/`（9つの入力ファイル `data_*.csv` と、モデルのコードとは独立に計算を検証するワークブック `calculation_breakdown.xlsx`）を含む `uakiti_nascimento_fincode.zip`。`benchmark/package_submission.py` が組み立てる |
| 説明 | [英語](explanation.pdf)（公式、ZIP に入る）· [ポルトガル語](explanation_pt-BR.pdf) · [日本語](explanation_ja-JP.pdf)。候補者が書いたもので、翻訳は ZIP の対象外 |

**はじめに**（プロジェクトのルートから実行する）

```powershell
py -3.15 benchmark/build_db.py --rebuild       # データベース：マイグレーション、データ、不変条件
py -3.15 benchmark/export_csv.py               # data/data_*.csv
py -3.15 benchmark/build_data_dictionary.py    # data/multinational_balance.md
py -3.15 benchmark/reference_solver.py         # benchmark/answer_key/ に解答キーを出力
py -3.15 -m unittest discover -s benchmark/tests -t .
py -3.15 benchmark/run_model.py --model scripts/<model> --all --grade
py -3.15 scripts/check_calculation_breakdown.py .  # 検証用ワークブックを解答キーと照合
py -3.15 benchmark/package_submission.py --check
```

## 多国籍企業の連結

| 概念 | 解決すること |
|---|---|
| Roll-forward | ある期間から次の期間への残高の推移 |
| FX Translation | 財務諸表の共通通貨への換算 |
| Intercompany Elimination | グループ内部の取引の消去 |
| Consolidation | グループを単一の経済的実体として表示すること |

多国籍の親会社では、三種類の損益計算書を根本的に区別する：

| 種類 | 目的 |
|---|---|
| 個別損益計算書 | 特定の会社の業績 |
| 連結損益計算書 | 企業グループの経済的な業績 |
| 管理会計上の損益計算書 | 経営陣が用いる業績分析 |

## 決算と連結のワークフロー

1. **現地決算：** 各子会社が現地の要件に従って貸借対照表と損益計算書を締める。
2. **勘定照合：** 貸借対照表の勘定、収益、費用、引当金、棚卸資産、PP&E の検証。
3. **会計の標準化：** 現地の勘定科目表からグループの勘定科目表への変換と、グループの方針に合わせた調整。
4. **外貨換算：** 財務諸表を親会社の表示通貨に換算する。
5. **連結：** グループ内取引、相互残高、未実現利益の消去。
6. **税務・会社法上のレビュー：** 税金、非支配持分、その他の調整のレビュー。
7. **連結損益計算書の公表：** 業績、比較情報、指標、説明的な開示の検証。

テストでは、ターン1が事業体ごとの外貨換算、ターン2が連結、ターン3がキャッシュフロー計算書と PP&E のロールフォワードを扱う（詳細は [`AGENTS_ja-JP.md`](AGENTS_ja-JP.md#4-決算と連結のフロー)）。

## 解答キー

`benchmark/reference_solver.py` が `data/` の CSV だけを読み、`Decimal` で計算する（66件のチェックが通る）。値は USD、英語表記で、小数点以下2桁に丸めている。`benchmark/answer_key/` の CSV は正確な値を保持する。

**ターン2：2025年の連結損益計算書**

| 項目 | USD |
|---|---|
| Revenue | 2,894,144,000.00 |
| Cost of goods sold | −1,805,900,800.00 |
| Selling general and administrative expenses | −592,402,000.00 |
| Depreciation expense | −138,790,400.00 |
| Interest expense | −34,123,000.00 |
| Foreign exchange transaction gain (loss) | −1,228,800.00 |
| Income tax expense | −76,876,980.00 |
| **Net income** | **244,822,020.00** |

**ターン2：連結貸借対照表**

| 項目 | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Total assets | 2,089,470,000.00 | 2,293,110,087.30 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income (CTA) | −144,880,000.00 | −87,899,432.70 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.30 |

**ターン3：2025年の連結キャッシュフロー計算書**

| 項目 | USD |
|---|---|
| Net cash from operating activities | 353,499,060.00 |
| Capital expenditures | −176,995,600.00 |
| Net cash used in investing activities | −176,995,600.00 |
| Dividends paid to shareholders | −80,000,000.00 |
| Net cash from financing activities | −134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Net change in cash and cash equivalents | 52,978,837.30 |
| Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Cash and cash equivalents at end of year | 385,698,837.30 |

**ターン3：トラップ**（`benchmark/answer_key/proofs/trap_diagnostics.csv`）

| 安易な近道 | 項目 | 正解 | 安易な値 | 差額 |
|---|---|---|---|---|
| FX 影響額を換算後の貸借対照表の増減から求める（その年の OCI になる） | Effect of exchange rate changes on cash | 10,775,377.30 | 56,980,567.30 | +46,205,190.00 |
| 設備投資を USD 建ての PP&E 取得原価の増減とする | Capital expenditures | −176,995,600.00 | −243,087,500.00 | −66,091,900.00 |
| 子会社の配当を直物レートではなく期中平均レートで換算する | Effect of exchange rate changes on cash | 10,775,377.30 | 9,215,377.30 | −1,560,000.00 |
| BR01 の為替差損を営業活動で調整しない | Other non-cash items | 1,228,800.00 | 0.00 | −1,228,800.00 |

解答キーの全体（事業体ごとの貸借対照表、CTA ブリッジ、事業体ごとの FX 影響額、ロールフォワード、連結消去）は [`AGENTS_ja-JP.md` の第8節](AGENTS_ja-JP.md#8-解答キー) にある。

## ベンチマーク

各ターンの判定は `scripts/<model>/runs/turnN/grade.json` にある：`PASS`、`FAIL_FINANCIAL`（財務上の誤り。評価の対象になる）、または `FAIL_INVALID`（クラッシュ、パス、依存関係、符号。評価の対象にならない）。期待される結果は、ターン1と2で `PASS`、ターン3で `FAIL_FINANCIAL` である。

フォルダは26ある：チャット12、エージェント型ハーネス14。エージェント型フォルダのうち十個は、接頭辞を入れ替えたチャットフォルダのコピーである（`claude_` → `claude_code_cli_`、`gemini_` → `agy_cli_`、`openai_` → `codex_cli_`）：モデル、プロンプト、データは同じで、変わるのはハーネスだけであり、ハーネスはマシン上でコードを書いて実行する。残りの4つ（`codex_cli_gpt_6_terra_xhigh`、`grok_cli_grok_4.7_xhigh`、二つの `opencode_cli_*`）にはチャットフォルダがない。`librechat_*` フォルダのうち、正式なのは `librechat_gpt_5_medium` だけである。すべてのフォルダのスクリプトは Python 3.13.15 でテストする。

2026-11-29 時点の状況（`grade.json` で確認済み）：採点済み19フォルダ、スクリプトなし7フォルダ（`pending`）。二つのフォルダでは、モデルがトークン上限に達してすべてのスクリプトを生成しなかった（`token limit`）：`librechat_gpt_6.2_astra_pro_xhigh` はターン2で、`grok_cli_grok_4.7_xhigh` はターン1で止まった。

このグラフは、三つのスクリプトをすべて生成した17フォルダを示す。`token limit` の2フォルダと `pending` の7フォルダは含めていない。列の区分は `PASS` で終わったターンが連続した数を表し、各区分の中ではモデルをコンテキストウィンドウの小さい順に並べた。灰色の線の上は二つのオープンウェイトのモデルで、公開されたパラメータ数の順に並べ、線の下はクローズドのモデルで、バージョン順に並べた。行の位置は順序だけを示し、規模は表さない。`x2` は、同じ結果になったチャットフォルダとそのエージェント型のコピーを表す。値は下の表に基づく。

```mermaid
block-beta
  columns 8
  hy["Y \ X"] h1["連続 PASS：1 ターン以下"]:2 h2["連続 PASS：2 ターン"]:2 h3["連続 PASS：3 ターン"]:3
  cx["コンテキストウィンドウ →"] c11["最大 1M"] c12["1,050,000"] c21["400,000"] c22["1M"] c31["1M"] c32["1,048,576"] c33["1,050,000"]
  y1["552B"] space:3 deepseek["DeepSeek V4.1 Flash"] space:3
  y2["550B"] nemo["Nemotron 3 Ultra（0 ターン）"] space:6
  sep["▲ オープンウェイト：パラメータ数を公開   ▼ クローズド：非公開、バージョン順"]:8
  y3["v6"] space lunam["GPT-6 Luna medium"] space:4 lunat["GPT-6 Luna thinking"]
  y4["v5.6"] space:6 terra["GPT-5.6 Terra"]
  y5["v5.5"] space:4 opus["Opus 5.5 x2"] space:2
  y6["v5.5"] space:4 sonnet["Sonnet 5.5 x2"] space:2
  y7["v5.5"] space:4 haiku["Haiku 5.5 x2"] space:2
  y8["v5.2"] space:4 fable["Fable 5.2"] space:2
  y9["v5"] space:2 gpt5["GPT-5（正式）"] space:4
  y10["v4"] space:5 neon["Neon 4"] space
  y11["v4"] space:5 hydrogen["Hydrogen 4 x2"] space
  y12["v3.8"] space:5 flash["Flash 3.8"] space
  classDef t1 fill:#f8d7da,stroke:#c0392b,color:#000
  classDef t2 fill:#fff3cd,stroke:#b7950b,color:#000
  classDef t3 fill:#d4edda,stroke:#1e8449,color:#000
  classDef axis fill:#f2f2f2,stroke:#999,color:#000
  class h1,c11,c12,nemo,lunam t1
  class h2,c21,c22,deepseek,gpt5 t2
  class h3,c31,c32,c33,lunat,terra,opus,sonnet,haiku,fable,neon,hydrogen,flash t3
  class hy,cx,y1,y2,y3,y4,y5,y6,y7,y8,y9,y10,y11,y12,sep axis
```

パラメータ数、コンテキストウィンドウ、プロンプトキャッシュ、MoE、ツール利用の列は、2026-12-01 時点の公式のモデルカードと提供元のドキュメントに基づき、各モデルの API の値を示す。チャットのインターフェースではウィンドウが小さいことがあり、エージェント型フォルダは skills と MCP サーバーを無効にして実行した（`AGENTS_ja-JP.md` の第11節）。OpenAI、Anthropic、Google、xAI はこれらのモデルの規模もアーキテクチャも公開しておらず、示しているのはオープンウェイトのモデル（DeepSeek と NVIDIA）だけである。GPT-6 Terra は OpenAI のドキュメントにページがなく、GPT-6.2 Astra Pro には専用のページがないため、その行は GPT-6.2 Astra のページに基づく。Gemini 4 Hydrogen と Neon のカードはスパース MoE である Gemini 4 Argon を参照し、Gemini 3.8 Flash のカードはアーキテクチャを確認できない以前の Flash のカードを参照している。

| フォルダ | プロバイダー | モデル | インターフェース | パラメータ数 | コンテキストウィンドウ | プロンプトキャッシュ | MoE | ツール利用 | 推論 | ハーネスの Python | 正式 | ターン1 | ターン2 | ターン3 |
|---|---|---|---| --- | --- | --- | --- | --- |---|---|---|---|---|---|
| `librechat_gpt_5_medium` | OpenAI | GPT-5 (`openai/gpt-5`) | LibreChat via OpenRouter | 非公開 | 400,000 | はい | 非公開 | はい（関数、MCP） | medium | 3.13.5 | **はい** | PASS | PASS | FAIL_FINANCIAL |
| `librechat_gpt_6.2_astra_pro_xhigh` | OpenAI | GPT-6.2 Astra Pro (`openai/gpt-6.2-astra-pro`) | LibreChat via OpenRouter | 非公開 | 1,050,000 | はい | 非公開 | はい（関数、MCP、Skills） | xhigh | 3.13.5 | いいえ | PASS | PASS | トークン上限 |
| `openai_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | ChatGPT Chat | 非公開 | 1,050,000 | はい | 非公開 | はい（関数、MCP、Skills） | xhigh | 3.13.5 | いいえ | 未実施 | 未実施 | 未実施 |
| `openai_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | ChatGPT Chat | 非公開 | 1,050,000 | はい | 非公開 | はい（関数、MCP、Skills） | medium | 要確認 | いいえ | PASS | FAIL_FINANCIAL | FAIL_FINANCIAL |
| `openai_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | ChatGPT Chat | 非公開 | 1,050,000 | はい | 非公開 | はい（関数、MCP、Skills） | thinking | 要確認 | いいえ | PASS | PASS | PASS |
| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Chat | 非公開 | 1M | はい | 非公開 | はい（関数、MCP ベータ、Skills） | xhigh | 3.13.18 | いいえ | PASS | PASS | PASS |
| `claude_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Chat | 非公開 | 1M | はい | 非公開 | はい（関数、MCP ベータ、Skills） | xhigh | 3.13.18 | いいえ | PASS | PASS | PASS |
| `claude_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Chat | 非公開 | 1M | はい | 非公開 | はい（関数、MCP ベータ、Skills） | medium | 3.13.18 | いいえ | PASS | PASS | PASS |
| `claude_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Chat | 非公開 | 1M | はい | 非公開 | はい（関数、MCP ベータ、Skills） | medium | 3.13.18 | いいえ | PASS | PASS | PASS |
| `gemini_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Gemini Chat | 非公開 | 1,048,576 | 暗黙的のみ | スパース MoE（Gemini 4 Argon 経由） | はい（関数） | high | Pythonなし | いいえ | PASS | PASS | PASS |
| `gemini_neon_4_high` | Google | Gemini Neon 4 | Gemini Chat | 非公開 | 1,048,576 | 暗黙的のみ | スパース MoE（Gemini 4 Argon 経由） | はい（関数） | high | Pythonなし | いいえ | PASS | PASS | PASS |
| `gemini_flash_3.8_medium` | Google | Gemini Flash 3.8 | Gemini Chat | 非公開 | 1,048,576 | はい | 未確認 | はい（関数） | medium | Pythonなし | いいえ | 未実施 | 未実施 | 未実施 |
| `codex_cli_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | Codex CLI | 非公開 | 1,050,000 | はい | 非公開 | はい（関数、MCP、Skills） | xhigh | 要記録 | いいえ | PASS | PASS | PASS |
| `codex_cli_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | Codex CLI | 非公開 | 1,050,000 | はい | 非公開 | はい（関数、MCP、Skills） | medium | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `codex_cli_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | Codex CLI | 非公開 | 1,050,000 | はい | 非公開 | はい（関数、MCP、Skills） | thinking | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `codex_cli_gpt_6_terra_xhigh` | OpenAI | GPT-6 Terra | Codex CLI | 公式ページなし | 公式ページなし | 公式ページなし | 公式ページなし | 公式ページなし | xhigh | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `claude_code_cli_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Code CLI | 非公開 | 1M | はい | 非公開 | はい（関数、MCP ベータ、Skills） | xhigh | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `claude_code_cli_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Code CLI | 非公開 | 1M | はい | 非公開 | はい（関数、MCP ベータ、Skills） | xhigh | 3.15.0 | いいえ | PASS | PASS | PASS |
| `claude_code_cli_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Code CLI | 非公開 | 1M | はい | 非公開 | はい（関数、MCP ベータ、Skills） | medium | 3.15.0（および 3.13.5） | いいえ | PASS | PASS | PASS |
| `claude_code_cli_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Code CLI | 非公開 | 1M | はい | 非公開 | はい（関数、MCP ベータ、Skills） | medium | 要記録 | いいえ | PASS | PASS | PASS |
| `agy_cli_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Antigravity CLI | 非公開 | 1,048,576 | 暗黙的のみ | スパース MoE（Gemini 4 Argon 経由） | はい（関数） | high | 3.15.0 | いいえ | PASS | PASS | PASS |
| `agy_cli_neon_4_high` | Google | Gemini Neon 4 | Antigravity CLI | 非公開 | 1,048,576 | 暗黙的のみ | スパース MoE（Gemini 4 Argon 経由） | はい（関数） | high | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `agy_cli_flash_3.8_medium` | Google | Gemini Flash 3.8 | Antigravity CLI | 非公開 | 1,048,576 | はい | 未確認 | はい（関数） | medium | 要記録 | いいえ | PASS | PASS | PASS |
| `grok_cli_grok_4.7_xhigh` | xAI | Grok-4.7 | Grok CLI | xAI は非公開（2.1T と報じられ、Elon Musk の発言とされる） | 500,000 | はい | 非公開 | はい（関数、MCP） | xhigh | 3.15.0（要確認） | いいえ | PASS | トークン上限 | トークン上限 |
| `opencode_cli_deepseek_4.1_flash_high` | DeepSeek | DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash`) | OpenCode CLI via OpenRouter | バックボーン 552B（アクティブは prefill で 8B、decode で 16B）+ Engram メモリ 196B | 1M | はい | はい | はい（関数） | high | 3.15.0 | いいえ | PASS | PASS | FAIL_FINANCIAL |
| `opencode_cli_nemotron_3_ultra_high` | NVIDIA | Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) | OpenCode CLI via OpenRouter | 合計 550B（アクティブ 55B） | 最大 1M | 提供元による | はい（LatentMoE ハイブリッド） | はい（関数） | high | 3.15.0（要確認） | いいえ | FAIL_FINANCIAL | FAIL_FINANCIAL | FAIL_FINANCIAL |

**2026-11-29 に採点したフォルダの財務上の失敗**（値は USD。詳細は `scripts/<folder>/runs/turnN/grade.json`）

- `opencode_cli_deepseek_4.1_flash_high`、ターン3：運転資本の増減を USD 建て連結貸借対照表の差額から求めた（売掛金 −40,155,000.00、棚卸資産 −30,358,750.00、買掛金 +21,757,500.00、税金 +4,980,000.00）。この差額には換算による為替変動が含まれ、現金に対する FX 影響額は残差になった。営業活動 341,064,970.00（解答キー 353,499,060.00）と FX 影響額 23,209,467.30（解答キー 10,775,377.30）：両方の行に同じ 12,434,090.00 の差がある。設備投資、非資金の為替差損、財務活動は正しい。
- `opencode_cli_nemotron_3_ultra_high`、ターン1から3：ターン1では、2025年の利益剰余金が RE₀ − 純利益 + 配当 と符号が逆の式で算出され、BR01 の資本拠出が資本金から差し引かれた（89,800,000.00。解答キー 110,200,000.00）。残差として計算した CTA がその差を吸収し、USD 建ての US01 の CTA が −207,280,000.00 になった。2024年の CTA は符号が逆になった（`SIGN_CONVENTION`、評価の対象外）。ターン2と3はこれらの誤りを引き継ぎ、さらに別の誤りを加えた：グループ内売上の消去が符号を逆にして COGS に入り（−2,025,900,800.00。解答キー −1,805,900,800.00）、連結純利益が 24,822,020.00 になった（解答キー 244,822,020.00）。キャッシュフロー計算書では、DeepSeek の運転資本の近道を繰り返し、借入金を USD 建て貸借対照表の差額から求めた（−44,900,000.00。解答キー −54,300,000.00）。
- この運転資本の近道は GPT-5 の正式な `turn3.py` と同じであり、こちらも借入金を USD 建て貸借対照表の差額から求め、BR01 の為替差損（1,228,800.00）を営業活動から除外している。

採点済み19フォルダの定性分析（8つの要素についての1から5の点数、根拠、種類別の誤り、上位3と下位3の判定）は [`benchmark/README_ja-JP.md`](benchmark/README_ja-JP.md) にある。

モデルを実行するには [`AGENTS_ja-JP.md` の第11節](AGENTS_ja-JP.md#11-各llmのテストの次のステップ) に従う。エージェント型フォルダは、リポジトリの外のクリーンフォルダで、`data/data_*.csv` だけを置いて実行する。このリポジトリでエージェントを開いた状態でモデルを実行してはならない：この README、`AGENTS_ja-JP.md`、およびワークブック `scripts/turnN.xlsx` と `data/calculation_breakdown.xlsx` には解答キーが含まれている。

## フォルダ階層

```text
uakiti_nascimento_fincode/
├── AGENTS.md                              # プロジェクトの主文書
├── README.md                              # 本ファイル
├── FinCode Model-Breaking Assessment.pdf  # 公式の課題説明書
├── FinCode Model-Breaking Assessment.md   # 英語の書き起こし
├── *_pt-BR.md, *_ja-JP.md                 # 各主要 .md の横に置く手作業の翻訳（エージェント向けではない）
├── conversation.json                      # [ZIP] LibreChat のエクスポート
├── explanation.pdf                        # [ZIP] 候補者が書いた説明
├── explanation_pt-BR.pdf                  # ポルトガル語の説明（ZIP の対象外）
├── explanation_ja-JP.pdf                  # 日本語の説明（ZIP の対象外）
├── uakiti_nascimento_fincode.zip          # package_submission.py が書き出す（git の対象外）
├── .gitignore, .env_example               # バージョン管理対象。.env はローカル
├── .gitattributes                         # プロジェクトのテキストはLF。モデルの証拠はバイト単位でそのまま（-text）
├── bi/                                    # Power BI ファイル：FinCode Model-Breaking Assessment.pbix
├── data/
│   ├── data_*.csv                         # [ZIP] 9つの入力ファイル
│   ├── calculation_breakdown.xlsx         # [ZIP] 検証用ワークブック：Excel の数式によるターン3
│   ├── multinational_balance.sql          # マイグレーション（ZIP の対象外）
│   ├── multinational_balance.sqlite3      # マスターソース（ZIP の対象外）
│   └── multinational_balance.md           # データ辞書（ZIP の対象外）
├── benchmark/
│   ├── migrate.py, dataset_v1.py, build_db.py, export_csv.py, build_data_dictionary.py
│   ├── reference_solver.py, grade.py, run_model.py, settings.py, package_submission.py
│   ├── environments.json                  # Python のバージョン -> インタープリタ
│   ├── README.md                          # モデルの回答の定性分析（点数、上位3と下位3）
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   ├── answer_key/turn1/, turn2/, turn3/, proofs/
│   ├── tests/                             # 65件のテスト（unittest、Python 3.15）
│   └── log/                               # ランナーのログ（*.log は git の対象外）、回答の指標、ワークブック・参照・翻訳の確認
├── scripts/
│   ├── validate_python_version.py (+ テスト)
│   ├── *.py                               # エージェントの補助スクリプト（AGENTS.md、第14節）
│   ├── turn1.xlsx, turn2.xlsx, turn3.xlsx # Excel の数式と Power Query による3つのターン（ZIP の対象外）
│   ├── README.md                          # Excel ワークブックの更新方法と読み方
│   ├── <12 のチャットフォルダ>/           # claude_*, gemini_*, openai_*, librechat_*; meta.json, turnN.md, turnN.py, runs/turnN/
│   └── <14 のエージェント型フォルダ>/     # claude_code_cli_*, agy_cli_*, codex_cli_*, grok_cli_*, opencode_cli_*; 同上
└── docs/
    ├── README.md
    ├── accounting_checklist.md
    ├── accounting_standards.md
    ├── specs/2026-11-27-multi-currency-consolidation-design.md
    └── plans/2026-11-27-multi-currency-consolidation-plan.md
```
