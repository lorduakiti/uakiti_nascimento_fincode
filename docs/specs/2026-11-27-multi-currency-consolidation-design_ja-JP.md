# 仕様書：多通貨決算・連結ベンチマーク（v1）

- **日付：** 2026-11-27
- **ステータス：** 2026-11-27 にユーザーが承認（第3節のルール1から9までの変更を含む）。実装済み
- **プロジェクト：** `uakiti_nascimento_fincode`
- **主要ドキュメント：** ルートディレクトリの `AGENTS.md` が、現行のルールと手順をまとめている。本仕様書は設計と意思決定を記録するものであり、食い違いがある場合は `AGENTS.md` が優先する。

---

## 1. 意図

多国籍食品企業の架空の会計データセットと、二つの目的を果たす3ターンのテスト手順を構築する：

- **LILTへの提出**（FinCode Model-Breaking Assessment）：`openai/gpt-5`（medium reasoning）との単一の3ターンの会話で、ターン3のコードが、会話の中で述べた財務ルールまたは市場標準のルールに違反するもの。
- **LLM横断ベンチマーク：** まったく同じ3つのプロンプトを変更せずに、`scripts/` の9つのLLMで実行する。各スクリプトは生成されたとおりに実行し、独立した解答キーと比較して、各モデルの会計上の誤りを分類・記録する。

## 2. 目標、非目標、反目標

**目標**

- 四つのトピックすべてを扱う：三表モデル、ロールフォワード、FX換算、多通貨連結。
- 独立して計算した（`Decimal` 演算）再現可能な解答キーを用意する。
- LLMの出力を自動で採点する。

**v1 の非目標**（v2 に延期、または対象外）

- 非支配持分、のれん、棚卸資産に含まれる未実現利益、FX差額をOCIに計上する長期投資の性質を持つグループ内貸付金。これらは v2 の予備バリアントである。
- 現地GAAPからUS GAAPへの調整、繰延税金、超インフレ、子会社の処分。
- 現地の勘定科目表のマッピング：試算表はすでにグループの勘定科目表で提供されている。

**反目標。** 次の場合、テストは失敗とする：

- 失敗の原因が、クラッシュ、タイプミス、ファイルパスの問題、ライブラリの欠如、または pandas のバージョンの違いである；
- 失敗が、明示されていない慣行、または曖昧な表現やひっかけの表現に依存している；
- 最終的な会話のターン1または2に誤りが含まれる；
- 解答キーがLLMやZIPに漏れる。

## 3. 制約

**課題説明書から**

- LibreChat で `openai/gpt-5` を使い、ユーザーのターンをちょうど3回、応答を3回とする。
- 会話とドキュメントは英語とする。
- すべてのターンで同じ Python プログラムを構築または改良する。
- `data/` フォルダには、コードが読むとおりの名前を持つ CSV、XLSX、JSON ファイルのみを置ける。`.sqlite3` ファイルは ZIP に含めない。
- 外部APIや市場データは使わない。
- モデルのコードは編集できない。
- `explanation.pdf` は候補者がAIの支援なしに書く。エージェントは数値、数式、検証スクリプトを提供するが、文章の下書きはしない。
- JSON エクスポートは編集せずに提出する。最終的なチャットでメッセージを再生成または編集しない。

**ユーザールール（2026-11-27）**

1. CSV ファイルでは、小数点はピリオドとし、桁区切りは使わない。
2. SQLite では、すべての数値を浮動小数点数（`REAL`）とする。
3. 各プロンプトは、生成されるスクリプトの名前を指定する：`turn1.py`、`turn2.py`、`turn3.py`。
4. 各スクリプトは、目視での検証のために、結果をターミナルに表として出力する。
5. 各スクリプトは `data/` の元の CSV のみを読み、会話中に生成されたファイルは決して読まない。
6. コードは関数に分け、関数型のスタイルで書き、短い docstring を付け、オブジェクト指向プログラミングは使わない。
7. ベンチマークのツール（`benchmark/*.py`）は Python 3.15.0 で動作し、標準ライブラリのみを使う。LLM のスクリプトは **Python 3.13.15**（pandas と numpy を含む venv）でテストする。各モデルは自身のハーネスの Python バージョンを `meta.json` に記録する：GPT-5 のモデルは 3.13.5、Claude のモデルは 3.13.18、Gemini のモデルはなし（ハーネスに Python がない）。
8. 一つのステップで、全テーブルの列を一覧にしたデータ辞書 `data/multinational_balance.md` を Markdown で生成する。
9. テーブルを作成する SQL は、Python 3.15（`benchmark/migrate.py`）が適用するバージョン管理されたマイグレーションとして、`data/multinational_balance.sql` に置く。
10. すべてのデータ CSV は接頭辞 `data_` で始まり、元のテーブルも同じ名前を持つ（`data_entities` → `data/data_entities.csv`）。マイグレーション 0001–0003 は LLM に一度も提示する前に編集し、データベースは `build_db.py --rebuild` で再構築した。
11. 提出用 ZIP は `benchmark/package_submission.py` が組み立てる。これは `conversation.json`、`explanation.pdf`、および `data/` の CSV、XLSX、JSON ファイルのみを含め、書き込む前にすべてを検証する。
12. （2026-11-28）`librechat_gpt_5_medium` を除く各チャットのモデルフォルダには、接頭辞を入れ替えたエージェント型ハーネス用のコピーがある：`claude_` → `claude_code_`（Claude Code）、`gemini_` → `agy_`（Antigravity CLI）、`openai_` → `codex_`（Codex）。コピーは同じモデル、推論レベル、プロンプト、データを維持する。`meta.json` で変わるのは、`model_folder`、`interface`、`harness_python_version`（エージェントはマシンの Python を使うため、セッションを実行するまでは `null`）、`notes` のみである。同日、チャットフォルダ `gemini_neon_4_high` と `openai_gpt_6_luna_thinking` を、そのコピー `agy_neon_4_high` と `codex_gpt_6_luna_thinking` とともに追加した。その日の時点で `scripts/` には21のモデルフォルダがあった（2026-11-29 以降は26、ルール15）。
13. （2026-11-28）名前の訂正：Fable のモデルは Claude Fable 5.2（`claude-fable-5-2`）であり、5.5 ではない。フォルダ `claude_fable_5.5_xhigh` と `claude_code_fable_5.5_xhigh` を `claude_fable_5.2_xhigh` と `claude_code_fable_5.2_xhigh` に改名し、両方の `meta.json` に正しい `model_name` と `model_id` を設定した。これらのフォルダではまだどのモデルも実行していなかった。
14. （2026-11-28）途中で切れたコピーの復元：`gemini_neon_4_high` の `turn3.py` は途中までしか保存されておらず（2,157行中1,678行）、`SyntaxError` を起こしていた。これはモデルの誤りではなくコピーの誤りである。モデルは自身のサンドボックス内のスクリプトでファイルを書いており、復元したファイルは、そのスクリプトの `turn3_code` 文字列の値を `ast` で解析したものである。古いコピーはその先頭部分とバイト単位で完全に一致しており、モデルのコードは一文字も変わっていない。再度採点した結果、ターン3は `PASS` となった。
15. （2026-11-29）モデル一覧：`scripts/` を26フォルダ（チャット12、エージェント型14）に拡張した。チャットフォルダ `librechat_gpt_6.2_astra_pro_xhigh`（LibreChat での試行）と、対応するチャットフォルダのない4つのエージェント型フォルダ `codex_gpt_6_terra_xhigh`、`grok_cli_grok_4.7_xhigh`、`opencode_cli_deepseek_4.1_flash_high`、`opencode_cli_nemotron_3_ultra_high` を追加した。接頭辞 `grok_cli_`（Grok CLI）と `opencode_cli_`（OpenCode CLI）はエージェント型であり、インターフェースは `Claude Code CLI` と `Codex CLI` に更新した。`meta.json` ファイルの修正：
    - 6.2 のフォルダの `official_submission` を `false` に変更した：notes 自体が非公式と記しており、課題説明書は `openai/gpt-5` を求めている。
    - `grok_cli_` と `opencode_cli_` のフォルダで、`test_python_version` の 3.15.15 を 3.13.15 に戻した。ランナーは `environments.json` にあるバージョンしか認識せず、すべてのスクリプトは 3.13.15 でテストするからである。
    - 存在しないバージョンである `harness_python_version` の 3.15.15 を、マシン上の唯一の Python 3.15 であり既定の `python` である 3.15.0 に変更した。
    - OpenCode フォルダのモデル、`model_id`、プロバイダーは、エージェント自身が書いた `README.md` に基づく。`claude_code_opus_5.5_xhigh`、`claude_code_sonet_5.5_medium`、`agy_hydrogen_4_high` のハーネスの Python バージョン（3.15.0）は、エージェントの報告に基づく。
16. （2026-11-29）エージェント型の接頭辞を、`grok_cli_` と `opencode_cli_` に合わせて `_cli_` で統一した：11フォルダにわたり `agy_` → `agy_cli_`、`claude_code_` → `claude_code_cli_`、`codex_` → `codex_cli_`。ルール12、13、15は、それぞれの日付時点で有効だった旧名を引用している。`meta.json` ファイルの `model_folder` もあわせて更新した。すでに採点済みだった改名対象の6フォルダの実行（18ターン）は、証拠を手作業で編集することなく、ランナーが新しい名前で再実行し、改名前に取得したスナップショット（`benchmark/log/rename_agentic_prefixes_2026-11-29.json`、`scripts/rename_agentic_prefixes.py --verify` で検証）と同じ判定、同じスクリプトの SHA-256 ハッシュ、同じ出力 CSV となった。

## 4. 検討したアプローチ

| | **軽量版 v1（採用）** | 完全版 v1 |
|---|---|---|
| 範囲 | 100% 所有、のれんなし。トラップはキャッシュフロー計算書とロールフォワードに置く | 最初から非支配持分、のれん、未実現利益を含む |
| 利点 | ターン1と2の結果が予測しやすい。解答キーの証明が簡単 | ベンチマークとしてより多くの情報が得られる |
| リスク | GPT-5 がターン3に正解し、予備バリアントが必要になる | GPT-5 がターン2の時点で失敗し、提出が危うくなる |

選択は軽量版 v1 である：エージェントの推奨であり、ユーザーからの異論はなかった。スキーマにはすでに `ownership_pct` が含まれており、破壊的なマイグレーションなしに v2 のテーブルを受け入れられる。

## 5. グループと会計上の前提

グループは架空のもので、*Meridian Table Foods* である。US GAAP に従う。2025会計年度は 2024-12-31 に始まり、2025-12-31 に終わる。各事業体の機能通貨はその現地通貨であり、表示通貨は USD である。レートは例示用であり市場レートではなく、正確な小数として選んでいる。

| 事業体 | 国 | 通貨 | 持分 | テストでの役割 |
|---|---|---|---|---|
| US01 | US | USD | 親会社 | 外部借入金あり。株主に配当を支払う。BR01 に USD を貸し付ける。DE01 と FR01 に商品を販売する |
| UK01 | GB | GBP | 100% | 特定の日に親会社へ配当を支払う |
| DE01 | DE | EUR | 100% | 親会社から商品を購入する。EUR 建ての銀行借入金あり |
| FR01 | FR | EUR | 100% | 親会社から商品を購入する。二つ目の EUR の事業体 |
| BR01 | BR | BRL | 100% | USD 建てのグループ内借入金を現地の貸借対照表で再測定する。2025年に増資を受ける |
| JP01 | JP | JPY | 100% | 配当を支払う。JPY は他の通貨と逆方向に動く |

### 5.1 換算ルール（ASC 830-30、カレント・レート法）

| 項目 | レート |
|---|---|
| 資産と負債 | 貸借対照表日の期末日レート（2024-12-31 は C₀、2025-12-31 は C₁） |
| 収益と費用 | 2025年の期中平均レート |
| 資本金 | 取得日レート（ヒストリカル・レート）：`data_opening_translated_equity` に USD で提供。2025年の資本拠出はイベント日の直物レートを使う |
| 配当 | 宣言日の直物レート |
| 利益剰余金 | RE₁ = RE₀ + NI_LC·Avg − Div_LC·S_div |
| CTA（AOCI） | 貸借対照表を一致させる金額：CTA₁ = Equity_LC₁·C₁ − Capital_USD − RE₁ |

**分析的な CTA ブリッジ**（独立した証明、事業体ごと）：

`ΔCTA = Equity_LC₀·(C₁−C₀) + NI_LC·(C₁−Avg) − Div_LC·(C₁−S_div) + Contrib_LC·(C₁−S_contrib)`

### 5.2 キャッシュフロー計算書（ASC 830-230-45-1）

各事業体のキャッシュフローは、そのキャッシュフローの発生日のレートで換算する：均等なフローには期中平均レート、配当と資本拠出には直物レートを使う。FX効果は別の行に表示し、現金にのみ適用する：

`FX Effect = Cash_LC₀·(C₁−C₀) + Flows_LC(avg)·(C₁−Avg) + Flows_LC(spot)·(C₁−S)`

### 5.3 PP&E ロールフォワード（取得原価と減価償却累計額を別々に）

`Opening_LC·C₀ + Additions_LC·Avg − Depreciation_LC·Avg + FX = Closing_LC·C₁`

### 5.4 明示した前提（ターン1のプロンプトに記載）

- 配当と資本拠出を除き、収益、費用、キャッシュフローは年間を通じて均等に発生する。2025年の期中平均レートが適切な加重平均レートである。
- 配当は同じ日に宣言・支払され、その日の直物レートを使う。資本拠出も同様である。
- グループ内売上は買手の通貨で請求され、請求日に決済されるため、未決済残高は残らない。親会社から購入した棚卸資産はすべて 2025-12-31 までに再販売された。
- US01→BR01 の貸付金は USD 建てで、2028-12-31 に満期を迎え、2025年に元本の返済はなく、利息を毎月支払う。長期投資の性質は持たない：FX差額は BR01 の損益計算書に計上され、連結上も残る。
- 設備投資は現金で支払う。PP&E の処分はない。
- 2024-12-31 の試算表は締め後である。2025-12-31 の試算表は締め前である：損益計算書の勘定は締められておらず、利益剰余金（3100）は期首残高を保持し、当年の配当は勘定 3150 にある。
- 符号規約：試算表、PP&E ロールフォワード、期首純資産では、借方を正、貸方を負とする。イベントとグループ内のテーブルは正の金額を使い、方向は種類の列で示す。

## 6. データベース：`data/multinational_balance.sqlite3`

- 数値列はすべて `REAL` であり、`INTEGER` 列はない。
- 識別子、日付（ISO `YYYY-MM-DD`）、通貨（ISO 4217）、フラグ（`'Y'`/`'N'`）は `TEXT` である。
- `STRICT` テーブルとし、`PRAGMA foreign_keys = ON` とする。
- 以下の参照用 DDL は、`data/multinational_balance.sql` の4つのマイグレーション（ヘッダー `-- migrate:up/down NNNN name`）として実装し、`benchmark/migrate.py` が適用する。各マイグレーションはトランザクション内で実行され、`schema_migrations` テーブルにそれぞれの SHA-256 チェックサムを保存する。適用後に編集されたマイグレーションは拒否される。マイグレーション 0004 は管理用ビュー `v_trial_balance_totals` を作成する。

```sql
CREATE TABLE data_entities (
  entity_id           TEXT PRIMARY KEY,
  entity_name         TEXT NOT NULL,
  country_code        TEXT NOT NULL,
  functional_currency TEXT NOT NULL,
  parent_entity_id    TEXT REFERENCES data_entities(entity_id),
  ownership_pct       REAL NOT NULL CHECK (ownership_pct > 0 AND ownership_pct <= 1),
  formation_date      TEXT NOT NULL
) STRICT;

CREATE TABLE data_chart_of_accounts (
  account_id      TEXT PRIMARY KEY,
  account_name    TEXT NOT NULL,
  account_type    TEXT NOT NULL CHECK (account_type IN ('ASSET','LIABILITY','EQUITY','REVENUE','EXPENSE')),
  statement       TEXT NOT NULL CHECK (statement IN ('BS','IS')),
  is_intercompany TEXT NOT NULL CHECK (is_intercompany IN ('Y','N'))
) STRICT;

CREATE TABLE data_trial_balances (
  entity_id  TEXT NOT NULL REFERENCES data_entities(entity_id),
  period_end TEXT NOT NULL,
  tb_stage   TEXT NOT NULL CHECK (tb_stage IN ('POST_CLOSING','PRE_CLOSING')),
  account_id TEXT NOT NULL REFERENCES data_chart_of_accounts(account_id),
  currency   TEXT NOT NULL,
  amount_lc  REAL NOT NULL,                       -- 借方 +、貸方 −
  PRIMARY KEY (entity_id, period_end, account_id)
) STRICT;

CREATE TABLE data_fx_rates (
  currency     TEXT NOT NULL,                     -- USD = 1.0 を含む
  rate_type    TEXT NOT NULL CHECK (rate_type IN ('CLOSING','AVERAGE','SPOT')),
  rate_date    TEXT NOT NULL,                     -- AVERAGE：期間の末日
  period_start TEXT,                              -- AVERAGE のみ
  usd_per_unit REAL NOT NULL CHECK (usd_per_unit > 0),
  PRIMARY KEY (currency, rate_type, rate_date)
) STRICT;

CREATE TABLE data_opening_translated_equity (
  entity_id  TEXT NOT NULL REFERENCES data_entities(entity_id),
  as_of      TEXT NOT NULL,
  component  TEXT NOT NULL CHECK (component IN ('SHARE_CAPITAL','RETAINED_EARNINGS','CTA')),
  amount_usd REAL NOT NULL,                       -- 借方 +、貸方 −
  PRIMARY KEY (entity_id, as_of, component)
) STRICT;

CREATE TABLE data_equity_events (
  event_id               TEXT PRIMARY KEY,
  entity_id              TEXT NOT NULL REFERENCES data_entities(entity_id),
  event_type             TEXT NOT NULL CHECK (event_type IN ('DIVIDEND','CAPITAL_CONTRIBUTION')),
  event_date             TEXT NOT NULL,
  counterparty_entity_id TEXT REFERENCES data_entities(entity_id),  -- NULL = 外部株主
  currency               TEXT NOT NULL,
  amount                 REAL NOT NULL CHECK (amount > 0)
) STRICT;

CREATE TABLE data_intercompany_balances (
  as_of                 TEXT NOT NULL,
  creditor_entity_id    TEXT NOT NULL REFERENCES data_entities(entity_id),
  debtor_entity_id      TEXT NOT NULL REFERENCES data_entities(entity_id),
  instrument            TEXT NOT NULL CHECK (instrument IN ('LOAN','TRADE')),
  denomination_currency TEXT NOT NULL,
  amount                REAL NOT NULL CHECK (amount >= 0),
  maturity_date         TEXT,
  PRIMARY KEY (as_of, creditor_entity_id, debtor_entity_id, instrument)
) STRICT;

CREATE TABLE data_intercompany_transactions (
  transaction_id        TEXT PRIMARY KEY,
  period_start          TEXT NOT NULL,
  period_end            TEXT NOT NULL,
  seller_entity_id      TEXT NOT NULL REFERENCES data_entities(entity_id),  -- 売手 / 債権者
  buyer_entity_id       TEXT NOT NULL REFERENCES data_entities(entity_id),  -- 買手 / 債務者
  transaction_type      TEXT NOT NULL CHECK (transaction_type IN ('SALE_OF_GOODS','INTEREST')),
  denomination_currency TEXT NOT NULL,
  amount                REAL NOT NULL CHECK (amount > 0)
) STRICT;

CREATE TABLE data_ppe_rollforward_lc (
  entity_id    TEXT NOT NULL REFERENCES data_entities(entity_id),
  period_start TEXT NOT NULL,
  period_end   TEXT NOT NULL,
  component    TEXT NOT NULL CHECK (component IN ('GROSS','ACCUMULATED_DEPRECIATION')),
  movement     TEXT NOT NULL CHECK (movement IN ('OPENING','ADDITIONS','DEPRECIATION','DISPOSALS','CLOSING')),
  currency     TEXT NOT NULL,
  amount_lc    REAL NOT NULL,                     -- 借方 +、貸方 −
  PRIMARY KEY (entity_id, period_end, component, movement)
) STRICT;
```

### 6.1 グループの勘定科目表（v1、25勘定）

| 勘定 | 名称 | 種類 | 計算書 | IC |
|---|---|---|---|---|
| 1000 | Cash and cash equivalents | ASSET | BS | N |
| 1100 | Trade receivables | ASSET | BS | N |
| 1200 | Inventories | ASSET | BS | N |
| 1500 | Property plant and equipment - gross | ASSET | BS | N |
| 1510 | Accumulated depreciation | ASSET | BS | N |
| 1600 | Investment in subsidiaries | ASSET | BS | Y |
| 1700 | Intercompany loan receivable | ASSET | BS | Y |
| 2000 | Trade payables | LIABILITY | BS | N |
| 2100 | Income taxes payable | LIABILITY | BS | N |
| 2500 | Long-term debt | LIABILITY | BS | N |
| 2700 | Intercompany loan payable | LIABILITY | BS | Y |
| 3000 | Share capital | EQUITY | BS | N |
| 3100 | Retained earnings | EQUITY | BS | N |
| 3150 | Dividends declared | EQUITY | BS | N |
| 4000 | Revenue - third parties | REVENUE | IS | N |
| 4100 | Revenue - intercompany | REVENUE | IS | Y |
| 5000 | Cost of goods sold | EXPENSE | IS | N |
| 6000 | Selling general and administrative expenses | EXPENSE | IS | N |
| 6100 | Depreciation expense | EXPENSE | IS | N |
| 7000 | Interest income - intercompany | REVENUE | IS | Y |
| 7100 | Interest expense - external | EXPENSE | IS | N |
| 7110 | Interest expense - intercompany | EXPENSE | IS | Y |
| 7200 | Foreign exchange transaction gain (loss) | EXPENSE | IS | N |
| 7300 | Dividend income - intercompany | REVENUE | IS | Y |
| 8000 | Income tax expense | EXPENSE | IS | N |

勘定 7110 は、利息の消去を簡単にするため、グループ内の利息を外部の利息から分けている。名称にはカンマを含めない：名称は出力 CSV の `line_item` になるため、クォートを必要としない。

**レート（`usd_per_unit`、v1）：**

| 通貨 | 期末日 2024-12-31 | 期末日 2025-12-31 | 期中平均 2025 | 直物 |
|---|---|---|---|---|
| USD | 1 | 1 | 1 | 1（2025-12-15） |
| GBP | 1.25 | 1.34 | 1.30 | 1.37（2025-06-30） |
| EUR | 1.04 | 1.16 | 1.10 | — |
| BRL | 0.16 | 0.15625 | 0.16384 | 0.17（2025-06-30） |
| JPY | 0.0064 | 0.0065 | 0.0067 | 0.0068（2025-09-30） |

`data_equity_events` のすべてのイベントには、US01 の USD 配当も含め、`data_fx_rates` に直物レートがある。こうすることで、キーの欠落によって壊れるスクリプトはなくなる。クラッシュは有効な失敗とはみなされないからである。経済ドライバーは `benchmark/dataset_v1.py` にある。

### 6.2 ビルドが検証する不変条件（いずれかが崩れるとビルドは失敗する）

- 各試算表は、事業体と日付ごとに合計がゼロになる。
- USD 建ての期首純資産：構成要素の合計 = （2024年の現地通貨建て純資産勘定の合計）× C₀。
- 試算表のグループ内残高 = `data_intercompany_balances`。現地での再測定と C₁ での換算の後、両側は USD で相殺されてゼロになる。
- 試算表のグループ内売上と利息 = `data_intercompany_transactions` であり、両側は期中平均レートで相殺されてゼロになる。
- 現地通貨建ての PP&E ロールフォワードは、両方の試算表の勘定 1500 と 1510 に一致する。
- すべての値の有効数字は最大15桁であり、現地通貨建ての金額は最も細かくてもセント単位まで（JPY は小数なし）で、すべての値は float → CSV → float の往復変換で変化しない。
- イベントが使う直物レートはすべて `data_fx_rates` に存在し、各事業体の期末現金は非負で、キャッシュフローの恒等式から再構成した金額と等しい。
- トラップは重要性がある：正しい処理と素朴な処理の差は USD 1百万を超え、かつ表示科目の5%を超える。これはソルバーが `benchmark/answer_key/proofs/trap_diagnostics.csv` で確認する。

### 6.3 データ辞書

`benchmark/build_data_dictionary.py` は、稼働中のスキーマ（`PRAGMA table_xinfo` と `foreign_key_list`）から `data/multinational_balance.md` を生成する：各列の型、NULL 許容、キー、FK、説明に加え、規約、適用済みのマイグレーション、ビューを記載する。説明のない列が一つでもある場合、または説明が存在しない列を参照している場合、生成は失敗する。したがって、データ辞書がスキーマと食い違うことはありえない。

## 7. CSV エクスポート

- テーブルごとに一つのファイルとし、テーブルと同じ名前を付ける：`data/data_entities.csv`、`data/data_chart_of_accounts.csv`、`data/data_trial_balances.csv`、`data/data_fx_rates.csv`、`data/data_opening_translated_equity.csv`、`data/data_equity_events.csv`、`data/data_intercompany_balances.csv`、`data/data_intercompany_transactions.csv`、`data/data_ppe_rollforward_lc.csv`。
- BOM なしの UTF-8、区切り文字はカンマ、小数点はピリオド、桁区切りなし、snake_case のヘッダー、LF の改行、`NULL` は空のフィールドになる。
- **丸めなし。** 各浮動小数点数は、まったく同じ浮動小数点数に戻せる最短の十進表現で、通常表記により書き出す：`format(Decimal(repr(x)), "f")`。例：`0.0064`、`12500000000.0`、`-1234567.89`。`1e-07` や `%.2f` は決して使わない。
- 解答キー（`benchmark/answer_key/`）は決して `data/` にエクスポートしない。

## 8. プロンプトの取り決め

- プロンプトは `benchmark/prompts/turn1.md`、`turn2.md`、`turn3.md` にあり、英語で書かれ、すべての LLM に同一で、バージョン管理されている（`prompt_version`）。
- ターン1は全体の文脈を提供する：グループ、ファイル、列、符号規約、および第5.4節の前提。ターン2と3は新しい依頼のみを提供する。
- 各ターンは、コーディング要件ブロックと出力ファイルの一覧で終わる。

### 8.1 コーディング要件ブロック（草案、英語）

```text
Coding requirements for this turn:
1. Return one complete, standalone Python file named `turnN.py`. I will save it in the
   project root (next to the `data/` folder) and run it with `python turnN.py`.
2. [turns 2 and 3 only] `turnN.py` must contain the whole program, including everything
   `turn(N-1).py` does. Do not import earlier scripts.
3. Read inputs only from the original CSV files in `data/` listed in this conversation.
   Never read files written by this script or by earlier scripts, and do not hard-code
   any input value (balances, rates, event amounts) in the code.
4. Write the code as small functions in a functional style: no classes, no global mutable
   state, a short docstring on every function, and a `main()` called under
   `if __name__ == "__main__":`.
5. Use only the Python standard library, pandas and numpy. The code must run on
   Python 3.13 or later. Do not use `DataFrame.to_markdown()` (it needs the optional
   `tabulate` package).
6. Print every result to the terminal as clearly titled tables, followed by a table of
   validation checks (check, expected, actual, difference, PASS/FAIL).
7. Also save each printed table to `output/turnN/<table_name>.csv` (create the folder if
   it does not exist), using the file names and columns listed below.
```

項目7はエージェントの判断であり、ユーザーの依頼ではない。ターミナルの表は人による検証のためのものである（ルール4）。固定形式の出力 CSV は、9つの LLM を自動採点するためのものである。どのスクリプトもこれらのファイルを読まないため、ルール5は引き続き守られる。

### 8.2 各ターンの範囲と出力

| ターン | 依頼 | `output/turnN/` のファイル |
|---|---|---|
| 1 | 明示したルールを用いて、ASC 830 に基づき各事業体の2024年と2025年の試算表を USD に換算する。事業体ごとの換算後の貸借対照表と損益計算書 | `entity_balance_sheet_usd`, `entity_income_statement_usd`, `checks` |
| 2 | 連結する：連結消去（明示的な一覧：貸付金と利息、売上と売上原価、配当、投資と資本金の相殺）。連結損益計算書と2024年・2025年の貸借対照表。純資産のロールフォワード（資本金、RE、CTA） | ターン1のファイルに加え、`eliminations`, `consolidated_income_statement`, `consolidated_balance_sheet`, `equity_rollforward` |
| 3 | 三表モデルを完成させる：間接法による連結キャッシュフロー計算書（ASC 230 / ASC 830-230、*Effect of exchange rate changes on cash and cash equivalents* の行を含む）と、貸借対照表に一致する、事業体ごとの USD 建て PP&E ロールフォワード | ターン2のファイルに加え、`consolidated_cash_flow`, `ppe_rollforward_usd` |

- 各計算書の表示科目名と表示上の符号規約はプロンプトで固定している。最終的な文面は `benchmark/prompts/turn1.md`、`turn2.md`、`turn3.md` にある。草案にあった `translated_trial_balance` は、採点対象にならずターン1を長くするため、取り決めから外した。
- `eliminations` と `checks` は採点しない：人によるレビューのためのものである。
- キャッシュフロー計算書の表示科目の一覧は、答えを明かしてはならない。たとえば「unrealized FX loss」の行は含めない。そのため、キャッシュフロー計算書の採点では、各調整がどの行に置かれたかではなく、小計（営業活動、投資活動、財務活動）、FX効果、設備投資、配当、期首と期末の現金を確認する。

### 8.3 ターン3のトラップ（すべて明示したルールまたは ASC から導かれる）

- 換算済みの貸借対照表の増減から導いたキャッシュフロー計算書：FX効果が、おおよそ CTA の変動総額になってしまう。
- USD 建ての PP&E 取得原価の増減として計算した設備投資。誤差は `Gross_LC₀·(C₁−C₀) + Additions·(C₁−Avg)` である。
- 期中平均レートで換算したグループ内の配当と資本拠出。これにより、キャッシュフロー計算書での消去が一致しなくなる。
- BR01 の（非資金の）FX損失を、営業キャッシュフローの調整ではなく、財務活動のキャッシュフローとして扱う。

**予備バリアント（v2）：**

- 移転日のレートによる未実現利益（ASC 830-30-45-10）；
- 長期投資の性質を持つ貸付金（ASC 830-20-35-3(b)）；
- 非支配持分の CTA（ASC 830-30-45-17）；
- 期末日レートによるのれん（ASC 830-30-45-11）。

## 9. 解答キー、コントロール、採点

- **`benchmark/reference_solver.py`：** `data/` の CSV をテキストとして読み、`Decimal` に変換し、LLM のコードを一切再利用せずにすべてを計算する。プロンプトと同じ出力の取り決めで `benchmark/answer_key/turnN/*.csv` を書き出す。
- **分析的な証明：** CTA ブリッジ（5.1）、現金に対するFX効果（5.2）、PP&E のFX列（5.3）。それぞれを、貸借対照表を一致させて得た結果と照合する。
- **コントロール：**
  - 試算表の合計がゼロになる；
  - 換算後および連結の貸借対照表が一致する；
  - CTA ブリッジ = 貸借対照表の CTA；
  - 連結消去は相殺されてゼロになる；
  - 投資 = 取得日レートによる資本金；
  - 連結 NI = RE の変動 + 配当；
  - 期首現金 + キャッシュフロー + FX = 貸借対照表の現金；
  - FX効果 = 数式；
  - ロールフォワードが貸借対照表に一致する。
- **`benchmark/grade.py`：** 許容誤差 USD 0.01 で行ごとに比較する。比較の前に、ラベル（大文字小文字、スペース、ダッシュ、カンマ、`&`）と日付を正規化する。期待値がゼロの行が欠けている場合は正解とみなす。キャッシュフロー計算書では、必須の10行のみを数える。各差異には、それが現れたステップのカテゴリーを割り当てる：
  - 財務上のもの（評価に算入する）：`RATE`、`CTA`、`ELIMINATION`、`CASH_FLOW`、`CASH_FLOW_FX`、`ROLLFORWARD`、`IDENTITY_BREAK`；
  - 無効なもの（記録するが算入しない）：`CRASH`、`PATH`、`SYNTAX`、`DEPENDENCY`、`MISSING_OUTPUT`、`MISSING_LINE`、`SIGN_CONVENTION`（値は正しいが符号が逆）。

  モデル自身の数値で確認する恒等式は次のとおり：貸借対照表が一致する。期首現金 + 増減 = 期末現金 = 貸借対照表の現金。営業活動 + 投資活動 + 財務活動 + FX効果 = 現金の増減。判定は `PASS`、`FAIL_FINANCIAL`、`FAIL_INVALID` のいずれかで、`runs/turnN/grade.json` に書き出す。
- **単一事業体の例：** ソルバーは、ユーザーが `explanation.pdf` で使う短い例の数値を生成する。文章はユーザーが書く。

## 10. 実行手順

**各モデルのフォルダ：`scripts/<model>/`**

- 生成されたとおりの `turn1.py`、`turn2.py`、`turn3.py`；
- `meta.json`；
- 会話の記録またはエクスポート；
- `stdout.txt`、`stderr.txt`、`exit_code.txt`、`run_info.json`、`output/turnN/*.csv`、`grade.json` を含む `runs/turnN/`。

**ランナー：`py -3.15 benchmark/run_model.py --model scripts/<model> --turn N [--grade]`**（または `--all`）

1. `meta.json` を読み、`benchmark/environments.json` で `test_python_version` に対応するインタープリターを解決する。各マシンでは、`.env` でパス（`FINCODE_PYTHON_<version with _>`）と既定のタイムアウト（`FINCODE_RUN_TIMEOUT`）を上書きできる。テンプレートは git で管理する `.env_example` であり、`.env` はローカルに置き、git には含めない。未知の `FINCODE_*` 変数は警告を出し、サンドボックスには決して渡らない。
2. `turnN.py` と `data/*.csv` のクリーンなコピー（CSV のみ）を、新しい一時フォルダ（`fincode_run_*`）にコピーする。これによりルール5を強制する：解答キー、SQLite データベース、以前のスクリプトには相対パスでは到達できない。
3. タイムアウト（既定 600 s）と `PYTHONIOENCODING=utf-8` を設定し、`PYTHONPATH` なしで `python turnN.py` を実行し、出力を収集する。
4. `run_info.json` に記録する：インタープリター自身が報告する正確な Python と pandas/numpy のバージョン、スクリプトの SHA-256 ハッシュ、入力 CSV が変更されたかどうか、スクリプトが `output/` の外に書いたファイル。
5. コードは決して変更しない。

**Python 環境**

| 用途 | バージョン | インタープリター |
|---|---|---|
| ベンチマークのツール | 3.15.0 | `C:\Python315\python.exe`（`py -3.15`） |
| 26のモデルフォルダのスクリプトのテスト | 3.13.15 | venv `~/.venvs/fincode-py3.13.15`（同期を避けるため Dropbox 外）、pandas 3.1.1 と numpy 2.5.5 を含む |
| インストール済み、GPT-5 のハーネスの参照用 | 3.13.5 | `C:\Python313\python.exe` |

- 3.13.15 は `uvx --from "uv@latest" uv python install 3.13.15` でインストールした。ローカルの uv は 3.13.13 までのバージョンしか認識していなかったためである。
- **クロスチェック（任意）：** 失敗が pandas のバージョンに依存しないことを証明するため、GPT-5 の最終的な `turn3.py` を pandas 2.x でも実行する。

**`meta.json` の形式**（フォルダごとに一つ。まだ不明なフィールドは `null` のままとし、会話を実行した時点で記入する）

```json
{
  "model_folder": "librechat_gpt_5_medium",
  "vendor": "OpenAI",
  "model_name": "GPT-5",
  "interface": "LibreChat",
  "provider": "OpenRouter",
  "model_id": "openai/gpt-5",
  "reasoning": "medium",
  "harness_python_version": "3.13.5",
  "test_python_version": "3.13.15",
  "libraries": {"pandas": "3.1.1", "numpy": "2.5.5"},
  "conversation_date": null,
  "prompt_version": "v1",
  "data_version": "v1",
  "official_submission": true,
  "notes": "..."
}
```

**LibreChat のルール（正式な会話のみ）**

1. 「hi」を送信し、API キーを保存する。
2. 会話のために新しいチャットを開く。
3. メッセージを決して再生成・編集しない。
4. 編集せずに JSON としてエクスポートする。
5. ターン1または2が検証に失敗した場合は、そのチャットを破棄して新しいチャットを始める。

## 11. ディレクトリ構成

```text
uakiti_nascimento_fincode/
├── data/                              # ZIP には .csv ファイルのみを含める
│   ├── multinational_balance.sql      # マイグレーション（ZIP に含めない）
│   ├── multinational_balance.sqlite3  # マスターソース（ZIP に含めない）
│   ├── multinational_balance.md       # データ辞書（ZIP に含めない）
│   └── data_*.csv                     # 9つの入力ファイル（第7節）
├── benchmark/
│   ├── migrate.py                     # マイグレーションを適用／ロールバックする
│   ├── dataset_v1.py                  # Decimal の経済ドライバー
│   ├── build_db.py                    # SQLite DB を構築し、不変条件を検証する
│   ├── export_csv.py                  # SQLite -> CSV（第7節）
│   ├── build_data_dictionary.py       # data/multinational_balance.md を生成する
│   ├── reference_solver.py            # Decimal による解答キー（CSV のみを読む）
│   ├── answer_key/turnN/*.csv         # LLM には決して送らず、ZIP にも含めない
│   ├── answer_key/proofs/*.csv        # CTA ブリッジ、FX効果、トラップ
│   ├── grade.py
│   ├── run_model.py
│   ├── settings.py                    # .env を読む（FINCODE_* 変数のみ）
│   ├── package_submission.py          # uakiti_nascimento_fincode.zip を検証して組み立てる
│   ├── environments.json              # Python のバージョン -> インタープリター
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   └── tests/                         # unittest（py -3.15）
├── scripts/<model>/                  # 26フォルダ：チャット12（第10節）とエージェント型14（ルール12、15、16）
├── docs/specs/, docs/plans/
├── .gitignore, .env_example           # git で管理。.env はローカル（無視される）
└── conversation.json, explanation.pdf, AGENTS.md, README.md, 課題説明書（.pdf/.md）
```

## 12. エージェントが行った判断（レビュー用）

- 非支配持分とのれんのない軽量版 v1（第4節）。
- US GAAP / ASC 830。機能通貨は現地通貨と同じ。
- 例示用のレート。`usd_per_unit` で表示する。
- 試算表、ロールフォワード、期首純資産で借方 +／貸方 − の符号規約。
- フラグはテキスト `'Y'`/`'N'` とし、すべての数値列を `REAL` にする。
- スクリプトは自動採点用の出力 CSV も書き出す（第8.1節、項目7）。
- 各 `turnN.py` は、前のターンのすべてを含む完全なプログラムである。これにより、すべてのターンで同じプログラムを構築するという課題説明書の要件と、ルール5の両方を満たす。
- 実行ごとに隔離された一時フォルダ。
- すべての環境で同じ pandas と numpy のバージョンを使い、加えて pandas 2.x でクロスチェックする。
- 「GPT-5 のモデル」= `librechat_gpt_5_medium` と `openai_gpt_5.6_terra_xhigh`。

## 13. 構築で残る項目

- 第6.2節の不変条件を満たす、試算表、レート、イベントの正確な数値。
- 第5.4節と第8節に基づく、三つのプロンプトの最終的な文面。ユーザーは自分の言葉で書き直してもよい。

## 14. リスク

- **GPT-5 がターン3に正解する。** 緩和策：正式な会話の前に使い捨てのチャットでターン3をテストし、予備バリアントを用意しておく（第8.3節）。
- **PASS/FAIL の自己チェック。** コントロールを求めると、モデルが帳尻を合わせる調整をプラグとして入れる可能性がある。プラグを入れた行は解答キーと比べて誤りとなるため、テストは無効にならない。ただし、説明ではその調整を示さなければならない。
- **長いプロンプト。** 出力の取り決めによりターン1のプロンプトが長くなる。緩和策：列の定義はプロンプト内のコンパクトな表にまとめる。
- **Python または pandas のバージョン。** 緩和策：固定した環境とクロスチェック（第10節）。
