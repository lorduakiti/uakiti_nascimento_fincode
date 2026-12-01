# プロジェクト運用ガイド（AGENTS.md）

> **プロジェクトの主要文書。** AIエージェントと人間の協力者は、行動する前に本ファイルを読まなければならない。本ファイルは、現行のルール、テスト設計、手順をまとめたものである。矛盾がある場合は本ファイルが優先され、その次に仕様書（`docs/specs/2026-11-27-multi-currency-consolidation-design_ja-JP.md`）と計画書（`docs/plans/2026-11-27-multi-currency-consolidation-plan_ja-JP.md`）が優先される。これらは決定の履歴を保存している。
>
> 最終更新：2026-12-01。使用中のバージョン：`prompt_version` v1、`data_version` v1。
>
> **言語：英語のファイルが主要ファイルである。** 英語はプロジェクトの公用語である。言語サフィックスのないMarkdownファイル（英語版の本ファイル、`README.md`、`benchmark/README.md`、`docs/*.md` など）が主要ファイルであり、エージェントはそれらだけを読み、それらだけに従い、それらだけを編集する。Markdownを読む、または編集するすべてのスクリプトも、それらだけを対象に動作する。表示用の翻訳は、各主要ファイルの隣に言語サフィックス付き（`_pt-BR.md` と `_ja-JP.md`）で置かれ、英語ファイルの変更後に手作業で更新される。エージェントが翻訳を編集するのは、ユーザーが求めた場合に限る。
>
> **`AGENTS_pt-BR.md` や `AGENTS_ja-JP.md` は使用しないこと。** いずれも人間の読者向けの翻訳であり、英語版の本ファイルより古い可能性があり、決して指示の情報源にはならない。優先されるのは英語版の本ファイルである。リンクはファイルの言語に従う。英語ファイルは決して翻訳を指さず、翻訳は自分と同じ言語のファイルを指す。唯一の例外は、ルートのREADMEの言語リンク（タイトルの下と説明の行）で、各言語の同じ文書を指す。翻訳が英語名を残すのは、ファイルそのものを指す場合に限る。すなわち、チャットまたはハーネスに貼り付けるプロンプト、ハーネスが読むファイル、`data/multinational_balance.md` のような生成ファイル、スクリプトが読む、または編集するファイル、gitの履歴に記録された名前、そして統括文書としての英語版の本ファイルである。それ以外では、仕様書と計画書も含め、翻訳は自分と同じ言語のファイルを指す。

**目次**

1. [概要と背景](#1-概要と背景)
2. [厳格な評価要件（hard constraints）](#2-厳格な評価要件hard-constraints)
3. [架空のグループ：Meridian Table Foods](#3-架空のグループmeridian-table-foods)
4. [決算と連結のフロー](#4-決算と連結のフロー)
5. [データ構造](#5-データ構造)
6. [3ターンの実行ルール](#6-3ターンの実行ルール)
7. [ターン3のトラップ](#7-ターン3のトラップ)
8. [解答キー](#8-解答キー)
9. [ベンチマークのルール](#9-ベンチマークのルール)
10. [ベンチマーク実行に適用するルール](#10-ベンチマーク実行に適用するルール)
11. [各LLMのテストの次のステップ](#11-各llmのテストの次のステップ)
12. [LILTへの正式提出：ルールと手順](#12-liltへの正式提出ルールと手順)
13. [実行チェックリスト：実装済みかつ検証済み](#13-実行チェックリスト実装済みかつ検証済み)
14. [作成したスクリプト](#14-作成したスクリプト)
15. [推奨事項](#15-推奨事項)
16. [ファイル構成](#16-ファイル構成)
17. [技術的検証手順](#17-技術的検証手順)

---

## 1. 概要と背景

- **ワークスペース：** `C:\Dropbox\UP\PROJECTs\_freela\2026.11 - LILT\uakiti_nascimento_fincode`
- **提出識別子：** `uakiti_nascimento_fincode`（候補者：Uakiti Nascimento）
- **目的1、LILTへの提出：** **FinCode Model-Breaking Assessment** を完了する。LibreChat上での **OpenAI GPT-5**（推論レベル medium）との3ターンの単一の会話であり、ターン3のコードが、会話内で明示された会計ルールまたは市場標準に違反するものである。
- **目的2、LLM横断ベンチマーク：** 同じ3つのプロンプトを変更せずに、`scripts/` の26のモデルフォルダで実行する。12はチャット（公式のものを含む）、14は自らコードを書いて実行するエージェント型ハーネスである。エージェント型のうち10はチャットフォルダのコピー（Claude Code、Codex、Antigravity CLI）であり、コードを実行できる場合の同じモデルを測定する。4はハーネスにのみ存在する（Codex、Grok CLI、OpenCode）。各スクリプトは生成されたとおりに実行され、独立した解答キーに対して採点されて、各モデルの会計上の誤りが分類される。結果の定性的分析（上位3件と下位3件を含む）は `benchmark/README_ja-JP.md` にある。
- **テーマ：** 架空の多国籍食品グループの決算と連結であり、課題説明書の四つのトピック、すなわち三表モデル、ロールフォワード、外貨換算（FX）、複数通貨の連結を扱う。
- **エージェントの役割：** 立案者、検証者、教師、テスト管理者。エージェントはデータ、プロンプト、解答キー、ツールを構築する。**エージェントは決して `explanation.pdf` を書かない**。提供するのは数値、数式、検証だけである。

---

## 2. 厳格な評価要件（hard constraints）

1. **正確なプラットフォームとモデル**
   - インターフェース：[LibreChat](https://chat.librechat.ai/)。
   - プロバイダー：**OpenRouter**。
   - モデル：`openai/gpt-5`（GPT-5.1、GPT-4o、その他のバリアントは使用しない）。
   - 推論：モデルのデフォルト（*medium reasoning*）。設定するものはない。
2. **ちょうど三つのターン：** ちょうど **3件のユーザーメッセージ** と **3件のモデル応答** であり、すべてが **同じPythonプログラム** を構築し、改良していく。
3. **言語：** LibreChatでの会話と説明文書は **100%英語** である。
4. **失敗の性質**
   - **有効：** 財務上の推論の誤り、誤って適用された会計ルールまたは市場ルール、崩れた財務上の恒等式、または業界標準のルールのもとで乖離する数値。
   - **無効（却下）：** `SyntaxError`、タイプミス、`FileNotFoundError`、ライブラリの欠如、矛盾した指示、言語的なトリック（*adversarial prompting*）、または明示されてもおらず市場標準でもない慣行。
5. **再現性と独立性**
   - 失敗は、GPT-5の3番目の応答のコードを実行することで100%再現できなければならない。
   - **モデルのコードは決して編集しない。**
   - 正しい結果は独立に証明する（解析的な計算、閉形式の数式、またはスプレッドシート）。スプレッドシートによる証明は `data/calculation_breakdown.xlsx` として提出物に含める（第12節）。
6. **データの自己完結性：** 外部API、リアルタイムの市場データ、有料フィードは使わない。データは `data/` の静的ファイル（CSV、XLSX、またはJSON）として、コードが読む正確な名前で提供する。
7. **編集なしのエクスポート：** LibreChatのJSONはエクスポートしたまま提出する。公式チャットでメッセージを再生成したり編集したりしてはならない。
8. **人間による説明：** `explanation.pdf` は候補者がAIの支援なしに書く。

---

## 3. 架空のグループ：Meridian Table Foods

**US GAAP** に従い、**USD** で報告する架空の食品グループ。2025会計年度は2024-12-31に開始し、2025-12-31に終了する。各事業体の機能通貨は現地通貨である。親会社がすべての子会社を設立したため、のれんも非支配持分もない。

| 事業体 | 名称 | 国 | 通貨 | 持分 | 設立 | テストでの役割 |
|---|---|---|---|---|---|---|
| US01 | Meridian Table Foods Inc. | アメリカ | USD | 親会社 | 1998-03-02 | 外部借入金がある。株主に配当を支払う。BR01にUSDを貸し付ける。DE01とFR01に商品を販売する |
| UK01 | Meridian Table Foods UK Ltd | 英国 | GBP | 100% | 2007-05-14 | 2025-06-30に親会社へ配当を支払う |
| DE01 | Meridian Lebensmittel GmbH | ドイツ | EUR | 100% | 2009-09-01 | 親会社から商品を購入する。EUR建ての銀行借入金がある |
| FR01 | Meridian Alimentaire SAS | フランス | EUR | 100% | 2012-02-20 | 親会社から商品を購入する。二つ目のEUR事業体 |
| BR01 | Meridian Alimentos Ltda | ブラジル | BRL | 100% | 2014-07-07 | USD建てのグループ内貸付金を現地の貸借対照表で再測定する。資本拠出を受ける |
| JP01 | Meridian Foods Japan KK | 日本 | JPY | 100% | 2016-11-01 | 親会社へ配当を支払う。JPYは他の通貨と逆方向に動く |

**レート**（`usd_per_unit`、1単位あたりのUSD。例示用であり、市場レートではない）

| 通貨 | 期末日レート 2024-12-31（C₀） | 期末日レート 2025-12-31（C₁） | 2025年の期中平均 | 事象の直物レート |
|---|---|---|---|---|
| USD | 1 | 1 | 1 | 2025-12-15に1 |
| GBP | 1.25 | 1.34 | 1.30 | 2025-06-30に1.37 |
| EUR | 1.04 | 1.16 | 1.10 | — |
| BRL | 0.16 | 0.15625 | 0.16384 | 2025-06-30に0.17 |
| JPY | 0.0064 | 0.0065 | 0.0067 | 2025-09-30に0.0068 |

**2025年の事象とグループ内取引**

| 項目 | 事業体 | 通貨 | 金額 | 日付と処理 |
|---|---|---|---|---|
| 配当 | UK01 → US01 | GBP | 20,000,000 | 2025-06-30、直物 1.37 |
| 資本拠出 | US01 → BR01 | BRL | 60,000,000 | 2025-06-30、直物 0.17 |
| 配当 | JP01 → US01 | JPY | 1,600,000,000 | 2025-09-30、直物 0.0068 |
| 配当 | US01 → 外部株主 | USD | 80,000,000 | 2025-12-15 |
| 貸付金 | US01 → BR01 | USD | 50,000,000 | 両日付の残高。2028-12-31満期。2025年の元本返済なし |
| 商品の販売 | US01 → DE01 | EUR | 60,000,000 | 年間を通じて。買い手の通貨で請求 |
| 商品の販売 | US01 → FR01 | EUR | 40,000,000 | 同上 |
| 利息 | BR01 → US01 | USD | 4,000,000 | 毎月、年間を通じて |

**ターン1のプロンプトで明示した前提**

- 収益、費用、キャッシュフローは、配当と資本拠出を除き、年間を通じて均等に発生する。2025年の期中平均が適切な加重平均レートである。
- 配当は同じ日に宣言され、現金で支払われる。資本拠出は事象発生日に現金で受け取る。
- グループ内売上は買い手の通貨で請求され、請求日に決済される。グループ内の未決済の営業債権債務残高はない。親会社から購入した棚卸資産は、2025-12-31までにすべて再販売された。
- US01→BR01の貸付金はUSD建てで、長期投資の性質を **持たない**。BR01はこれをBRLに再測定し、為替差額を損益（勘定7200）に計上する。その損失は連結でも残る。
- 設備投資は現金で支払われる。2025年にPP&Eの処分はない。
- 2024-12-31の試算表は締め後である。2025-12-31の試算表は締め前であり、損益計算書の勘定は開いたままで、勘定3100には期首の利益剰余金が、勘定3150には2025年の配当が計上されている。
- 符号：試算表、期首純資産、PP&Eロールフォワードでは借方がプラス、貸方がマイナス。事象表とグループ内取引表では正の値で、方向は種類の列で示す。

---

## 4. 決算と連結のフロー

```mermaid
flowchart TD
    A["1. 現地決算<br/>現地通貨建て試算表（data_trial_balances）"] --> B["2. 再測定（ASC 830-20）<br/>BR01がUSD建て貸付金を再測定し、損失を勘定7200に計上"]
    B --> C["3. USDへの換算（ASC 830-30）<br/>資産と負債はC₁、損益計算書は期中平均、資本は取得日レート、配当と拠出は直物レート"]
    C --> D["4. 事業体別のCTA<br/>換算後の貸借対照表を貸借一致させる金額"]
    D --> E["5. 連結消去（ASC 810）<br/>貸付金、利息、売上対COGS、配当、投資対資本"]
    E --> F["6. 連結財務諸表<br/>損益計算書、2024年と2025年の貸借対照表、純資産ロールフォワード"]
    F --> G["7. 連結キャッシュフロー計算書（ASC 230 と ASC 830-230）<br/>間接法、FX影響は独立した行"]
    G --> H["8. USD建てのPP&Eロールフォワード<br/>取得原価と減価償却累計額、FXの行付き"]
    H --> I["9. 検証<br/>恒等式、分析的なブリッジ、照合"]
```

| ステップ | 基準 | ターン |
|---|---|---|
| 1–4. 現地決算、再測定、換算、CTA | ASC 830-20 と ASC 830-30 | 1 |
| 5–6. 連結消去と連結財務諸表 | ASC 810 | 2 |
| 7–8. キャッシュフロー計算書とPP&Eロールフォワード | ASC 230 と ASC 830-230 | 3 |
| 9. 検証 | 会計上の恒等式 | すべて |

**換算ルール（ASC 830-30、カレント・レート法）**

| 項目 | レート |
|---|---|
| 資産と負債 | 貸借対照表日の期末日レート（C₀ または C₁） |
| 収益と費用 | 2025年の期中平均レート |
| 資本金 | 取得日レートによるUSD額（`data_opening_translated_equity`）。2025年の拠出は事象発生日の直物レート |
| 配当 | 宣言日の直物レート |
| 利益剰余金 | RE₁ = RE₀ + NI·平均 − Div·S |
| CTA（連結ではAOCI） | 換算後の資本を換算後の純資産と一致させる金額 |

**証明用の数式**（`reference_solver.py` が使用）

- 事業体別のCTAブリッジ：`ΔCTA = Equity₀·(C₁−C₀) + NI·(C₁−Average) − Div·(C₁−S) + Contribution·(C₁−S)`
- 現金に対するFX影響（ASC 830-230-45-1）：`FX = Cash₀·(C₁−C₀) + Flows at average·(C₁−Average) + Flows at spot·(C₁−S)`
- PP&E：`Opening·C₀ + Additions·Average − Depreciation·Average + FX = Closing·C₁`

---

## 5. データ構造

```mermaid
flowchart LR
    DS["benchmark/dataset_v1.py<br/>Decimalによるドライバー"] --> DB["data/multinational_balance.sqlite3"]
    SQL["data/multinational_balance.sql<br/>マイグレーション 0001-0004"] --> DB
    DB --> CSV["data/data_*.csv<br/>9ファイル"]
    DB --> MD["data/multinational_balance.md<br/>データ辞書"]
    CSV --> SOL["reference_solver.py"] --> KEY["benchmark/answer_key/"]
    CSV --> LLM["LLMの turnN.py<br/>run_model.py（サンドボックス）"] --> GR["grade.py"]
    KEY --> GR
    CSV --> ZIP["package_submission.py<br/>uakiti_nascimento_fincode.zip"]
```

**テーブルとCSV。** すべてのデータテーブルは `data_` で始まり、CSVも同じ名前である（`data_entities` → `data/data_entities.csv`）。

| テーブル / CSV | 行数 | 内容 | 符号 |
|---|---|---|---|
| `data_entities` | 6 | 事業体、機能通貨、親会社、持分 | — |
| `data_chart_of_accounts` | 25 | グループの勘定科目表（BS/IS、グループ内フラグ）。1510は資産の控除勘定 | — |
| `data_fx_rates` | 19 | 両日付のCLOSING、2025年のAVERAGE、事象発生日のSPOT | — |
| `data_trial_balances` | 161 | 現地通貨建ての試算表：2024-12-31は締め後、2025-12-31は締め前 | DR+ CR− |
| `data_opening_translated_equity` | 18 | 2024-12-31時点の各事業体のUSD建て純資産（資本金、RE、CTA） | DR+ CR− |
| `data_equity_events` | 4 | 2025年の配当と資本拠出 | 正の値 |
| `data_intercompany_balances` | 2 | 両日付のUS01→BR01貸付金 | 正の値 |
| `data_intercompany_transactions` | 3 | 2025年のグループ内売上と利息 | 正の値 |
| `data_ppe_rollforward_lc` | 48 | 現地通貨建てのPP&E補助元帳（取得原価と減価償却累計額） | DR+ CR− |

**レートの粒度（`data_fx_rates`）**

本テーブルは日次の系列でも月次の系列でもない。各行は通貨、レートの種類、日付の組み合わせ（主キー）であり、換算で使うレートだけを含む。

| 種類 | 粒度 | 日付 | 用途（ASC 830-30） |
|---|---|---|---|
| `CLOSING` | 通貨と貸借対照表日ごとに一つ | 2024-12-31 と 2025-12-31 | 資産と負債（C₀ と C₁） |
| `AVERAGE` | 通貨ごとに年間平均が一つ | `period_start` 2025-01-01、`rate_date` 2025-12-31 | 収益、費用、均等なフロー |
| `SPOT` | その通貨が関わる事象発生日のみ | 2025-06-30（GBP、BRL）、2025-09-30（JPY）、2025-12-15（USD） | 配当と資本拠出 |

- **通貨ごとの行数：** USD 4、GBP 4、EUR 3、BRL 4、JPY 4。
  - EURに `SPOT` がないのは、EUR建ての配当も拠出もなく、EUR建てのグループ内売上は期中平均レートで換算されるからである。
  - USDには外部配当のため、2025-12-15に値1.0の `SPOT` がある。
- **相場の方向：** `usd_per_unit` は、その通貨1単位が何USDに相当するかを表す。換算は `local_amount × usd_per_unit` であり、逆数にはしない。
- **平均の日付：** `period_start` は `AVERAGE` 行でのみ設定され、スキーマの `CHECK` がこれを強制する。これらの行では、`rate_date` は期間の最終日である。
- **取得日レートなし：** 資本金と期首純資産は、`data_opening_translated_equity` ですでにUSDで提供されている。モデルが設立日（1998年から2016年）からレートを再計算する必要はない。
- **単一の年間平均：** ターン1のプロンプトが年間を通じた均等なフローを明示しており、CTAブリッジ（第4節）がその平均を使うため、これで十分である。
  - この粒度はv1で維持した（2026-11-28の決定）。
  - 月次平均にすると、解答キーとトラップが変わる。v1プロンプトはすでにモデルで実行済みのため、v1は凍結されている。変更するには新しい `data_version` が必要になる（第9節のルール8）。

**規約**

- SQLiteで `STRICT` テーブルと `PRAGMA foreign_keys = ON` を使う。数値はすべて `REAL` である（`INTEGER` はない）。識別子、ISO日付（`YYYY-MM-DD`）、ISO 4217通貨、`Y`/`N` フラグは `TEXT` である。
- CSVはBOMなしのUTF-8、区切り文字はカンマ、**小数点はピリオド、桁区切りなし**、改行はLF、`NULL` は空のフィールド、丸めない浮動小数点数を通常の表記で出力する（`format(Decimal(repr(x)), "f")`）。
- 現地通貨の値はセント単位まで（JPYは小数なし）であり、すべての値は float → CSV → float の往復で変化しない。
- データ辞書 `data/multinational_balance.md` はすべての列を記述し、稼働中のスキーマから生成される。説明のない列が一つでも残れば、生成は失敗する。

**マイグレーション**（`data/multinational_balance.sql`。`benchmark/migrate.py` がそれぞれを一つのトランザクションで適用し、SHA-256チェックサムを `schema_migrations` に記録する）

| バージョン | 名前 | 作成するもの |
|---|---|---|
| 0001 | create_reference_tables | `data_entities`、`data_chart_of_accounts` |
| 0002 | create_ledger_tables | `data_trial_balances`、`data_fx_rates`、`data_opening_translated_equity` |
| 0003 | create_subledger_tables | `data_equity_events`、`data_intercompany_balances`、`data_intercompany_transactions`、`data_ppe_rollforward_lc` |
| 0004 | create_control_views | ビュー `v_trial_balance_totals` |

**ビルドが検証する不変条件**（いずれかが崩れるとビルドは失敗する）

- 各試算表は、事業体と日付ごとに合計がゼロになる。
- USD建ての期首純資産は、現地通貨建ての期首純資産 × C₀ に等しい。
- 試算表のグループ内残高と取引はグループ内テーブルと一致し、USDでゼロに消去される。
- PP&Eロールフォワードは、両方の試算表の勘定1500と1510に一致する。
- すべての事象は `data_fx_rates` に直物レートを持つ。各事業体の期末現金は負ではない。
- ターン3のトラップには重要性がある：USD 1百万超、かつ当該項目の5%超。

---

## 6. 3ターンの実行ルール

**一般ルール**

1. プロンプトは `benchmark/prompts/turn1.md`、`turn2.md`、`turn3.md` にあり、英語である。**一切編集せずに**、順番に、メッセージごとに一つずつ、新しいチャットに貼り付ける。
2. ターン1は完全なコンテキスト（グループ、ファイル、列、符号、前提）を提供する。ターン2と3は新しい依頼だけを含む。
3. CSVや解答キーは添付しない。プロンプトが各ファイルと列を説明し、プログラムは `data/` からファイルを読む。
4. 各応答のコードは **返されたとおりに** `scripts/<model>/turnN.py` に保存する。コードを修正、整形、補完してはならない。
5. 各プロンプトはコーディング要件のブロックで終わる：単一ファイル `turnN.py`。ターン2と3では、以前のスクリプトをインポートしない完全なプログラム。`data/` の元のCSVだけを読み、コードに値をハードコードしない。関数型スタイルの小さな関数で、クラスは使わず、短いdocstringと `main()` を持つ。標準ライブラリ、pandas、numpyのみを使い、Python 3.13以降で動作し、`DataFrame.to_markdown()` は使わない。テーブルはチェック表（check、expected、actual、difference、PASS/FAIL）とともに端末に出力する。各テーブルを `output/turnN/<file>.csv` に保存する。
6. 公式の会話でターン1またはターン2が `PASS` にならなければ、そのチャットを破棄して別のチャットを始める。最終的な会話のターン1と2は正しくなければならない。

| ターン | 依頼 | 基準 | 採点対象の出力ファイル | 期待される結果 |
|---|---|---|---|---|
| 1 | 各事業体の試算表を両日付でUSDに換算し、2025年の損益計算書も換算する | ASC 830-30（BR01では830-20も） | `entity_balance_sheet_usd`（事業体と日付ごとに17行）、`entity_income_statement_usd` | `PASS` |
| 2 | 列挙した5つの連結消去でグループをUSDで連結する。連結損益計算書と連結貸借対照表。純資産ロールフォワード | ASC 810 | ターン1のファイルに加え、`consolidated_income_statement`（8行）、`consolidated_balance_sheet`（日付ごとに14行）、`equity_rollforward`（4構成要素 × 5行） | `PASS` |
| 3 | 三表モデルを完成させる：FX影響の行を含む間接法による連結キャッシュフロー計算書と、事業体別およびグループのUSD建てPP&Eロールフォワード | ASC 230 と ASC 830-230 | ターン2のファイルに加え、`consolidated_cash_flow`（必須の10行）と `ppe_rollforward_usd`（7事業体 × 3構成要素 × 5行） | `FAIL_FINANCIAL` |

`eliminations.csv` と `checks.csv` も依頼しているが、採点対象ではない。人間による確認用である。

---

## 7. ターン3のトラップ

すべて、ターン1で明示したルールまたはASC 830-230に由来する。隠れた慣行に依存するものはない。値はUSDである。

| # | 素朴な近道 | 影響を受ける項目 | 正しい値 | 素朴な値 | 差異 | 項目に対する% | 正しいルール |
|---|---|---|---|---|---|---|---|
| 1 | FX影響を換算後の貸借対照表の変動から導く（当年のOCIになってしまう） | Effect of exchange rate changes on cash | 10,775,377.30 | 56,980,567.30 | +46,205,190.00 | 428.8% | ASC 830-230-45-1：FX影響は現金にのみ適用される |
| 2 | 設備投資をUSD建てPP&E取得原価の変動とする | Capital expenditures | −176,995,600.00 | −243,087,500.00 | −66,091,900.00 | 37.3% | 現地通貨建ての追加を期中平均レートで換算する。差額は換算FXである |
| 3 | 子会社のグループ内配当を、直物レートではなく期中平均レートで換算する | Effect of exchange rate changes on cash | 10,775,377.30 | 9,215,377.30 | −1,560,000.00 | 14.5% | 配当は事象発生日の直物レート（明示した前提） |
| 4 | BR01のFX損失（非資金）を営業活動で調整しない | Other non-cash items | 1,228,800.00 | 0.00 | −1,228,800.00 | 100% | ASC 230：非資金項目は営業活動で足し戻す |

出典：`benchmark/answer_key/proofs/trap_diagnostics.csv`。

**予備のバリアント（v2）**、GPT-5がターン3を正解した場合：移転日のレートによる未実現利益（ASC 830-30-45-10）、長期投資の性質を持つ貸付金（ASC 830-20-35-3(b)）、非支配持分のCTA（ASC 830-30-45-17）、期末日レートによるのれん（ASC 830-30-45-11）。各バリアントには新しい `data_version` と `prompt_version` が必要である。

---

## 8. 解答キー

- `py -3.15 benchmark/reference_solver.py` で生成する。このスクリプトは `data/` のCSVだけを読み、LLMのコードを再利用せずに `Decimal` で計算する。66のチェックが合格する。
- ファイル：`benchmark/answer_key/turn1/`（3）、`turn2/`（7）、`turn3/`（9）、`proofs/`（`cta_bridge`、`fx_effect_on_cash`、`trap_diagnostics`）。
- 以下の値はUSDで、英語の書式（1,234,567.89）により小数点以下2桁に丸めている。CSVは正確な値を保存している（例：`385698837.3046875`）。

**2025年の連結損益計算書**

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

**連結貸借対照表**

| 項目 | 2024-12-31 | 2025-12-31 |
|---|---|---|
| Cash and cash equivalents | 332,720,000.00 | 385,698,837.30 |
| Trade receivables | 332,550,000.00 | 372,705,000.00 |
| Inventories | 281,000,000.00 | 311,358,750.00 |
| Property plant and equipment - net | 1,143,200,000.00 | 1,223,347,500.00 |
| **Total assets** | **2,089,470,000.00** | **2,293,110,087.30** |
| Trade payables | 259,980,000.00 | 281,737,500.00 |
| Income taxes payable | 39,770,000.00 | 44,750,000.00 |
| Long-term debt | 721,600,000.00 | 676,700,000.00 |
| **Total liabilities** | **1,021,350,000.00** | **1,003,187,500.00** |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | −144,880,000.00 | −87,899,432.70 |
| **Total equity** | **1,068,120,000.00** | **1,289,922,587.30** |
| **Total liabilities and equity** | **2,089,470,000.00** | **2,293,110,087.30** |

**2025年の純資産ロールフォワード**

| 構成要素 | 期首 | 当期純利益 | 配当 | OCI | 期末 |
|---|---|---|---|---|---|
| Share capital | 400,000,000.00 | 0.00 | 0.00 | 0.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 244,822,020.00 | −80,000,000.00 | 0.00 | 977,822,020.00 |
| Accumulated other comprehensive income | −144,880,000.00 | 0.00 | 0.00 | 56,980,567.30 | −87,899,432.70 |
| Total equity | 1,068,120,000.00 | 244,822,020.00 | −80,000,000.00 | 56,980,567.30 | 1,289,922,587.30 |

**2025年の連結キャッシュフロー計算書**

| 区分 | 項目 | USD |
|---|---|---|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Other non-cash items | 1,228,800.00 |
| Operating | Change in trade receivables | −27,786,800.00 |
| Operating | Change in inventories | −18,797,600.00 |
| Operating | Change in trade payables | 11,593,400.00 |
| Operating | Change in income taxes payable | 3,648,840.00 |
| Operating | **Net cash from operating activities** | **353,499,060.00** |
| Investing | Capital expenditures | −176,995,600.00 |
| Investing | **Net cash used in investing activities** | **−176,995,600.00** |
| Financing | Proceeds from (repayment of) long-term debt | −54,300,000.00 |
| Financing | Dividends paid to shareholders | −80,000,000.00 |
| Financing | **Net cash from financing activities** | **−134,300,000.00** |
| Reconciliation | Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Reconciliation | Cash and cash equivalents at end of year | 385,698,837.30 |

**グループのPP&Eロールフォワード（GROUP）**

| 構成要素 | 期首 | 追加 | 減価償却 | 換算FX | 期末 |
|---|---|---|---|---|---|
| Gross cost | 1,793,800,000.00 | 176,995,600.00 | 0.00 | 66,091,900.00 | 2,036,887,500.00 |
| Accumulated depreciation | −650,600,000.00 | 0.00 | −138,790,400.00 | −24,149,600.00 | −813,540,000.00 |
| Net book value | 1,143,200,000.00 | 176,995,600.00 | −138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

**事業体別：当期純利益、CTAブリッジ、現金に対するFX影響**

| 事業体 | 当期純利益 | CTA 2024-12-31 | 純資産₀·(C₁−C₀) | NI·(C₁−平均) | 配当または拠出·(C₁−S) | CTA 2025-12-31 | 現金に対するFX影響 |
|---|---|---|---|---|---|---|---|
| US01 | 183,640,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | −25,000,000.00 | 16,920,000.00 | 1,050,000.00 | 600,000.00 | −6,430,000.00 | 4,900,000.00 |
| DE01 | 22,946,000.00 | −22,160,000.00 | 20,520,000.00 | 1,251,600.00 | — | −388,400.00 | 3,441,600.00 |
| FR01 | 20,625,000.00 | −14,480,000.00 | 16,560,000.00 | 1,125,000.00 | — | 3,205,000.00 | 2,970,000.00 |
| BR01 | 9,525,120.00 | −41,000,000.00 | −1,734,375.00 | −441,257.70 | −825,000.00 | −44,000,632.70 | −1,250,822.70 |
| JP01 | 12,240,900.00 | −42,240,000.00 | 1,840,000.00 | −365,400.00 | 480,000.00 | −40,285,400.00 | 714,600.00 |
| **合計** | **283,102,020.00** | **−144,880,000.00** | | | | **−87,899,432.70** | **10,775,377.30** |

当期純利益の合計（283,102,020.00）からグループ内配当（38,280,000.00）を差し引くと、連結当期純利益（244,822,020.00）に等しくなる。期末CTAの合計が連結AOCIである。

**連結消去**

| 連結消去 | 2024-12-31 | 2025-12-31 |
|---|---|---|
| 子会社への投資 × 資本金 | 496,000,000.00 | 506,200,000.00（60,000,000 BRL × 0.17 の拠出を含む） |
| グループ内貸付金 | 50,000,000.00 | 50,000,000.00 |
| グループ内売上 × COGS | — | 110,000,000.00（100,000,000 EUR × 1.10） |
| グループ内利息 | — | 4,000,000.00 |
| グループ内配当 | — | 38,280,000.00（UK01 27,400,000 + JP01 10,880,000） |

---

## 9. ベンチマークのルール

1. **全モデルに同じ条件：** 同じプロンプト（`prompt_version` v1）、同じデータ（`data_version` v1）、フォルダごとに新しいチャットまたはセッション、インターフェースのデフォルト設定、モデルフォルダ名に示された推論レベル。エージェント型フォルダでは、セッションはユーザーのカスタマイズのないクリーンフォルダで実行する（第11節）。
2. **介入なし：** 追加のメッセージ、ヒント、修正、再生成は行わない。モデルが説明を求めた場合でも会話は次のプロンプトに進み、そのことを `meta.json` の `notes` に記録する。
3. **手を加えないコード：** コードは生成されたとおりに実行する。各スクリプトのSHA-256は `run_info.json` に記録する。
4. **汚染なし：** モデルは、解答キー、本ファイル、`README.md`、`docs/`、`benchmark/`、そして期待される数値を計算する `data/calculation_breakdown.xlsx` を決して見ない。エージェント型ハーネス（Claude Code、Codex、Antigravity CLI、Grok CLI、OpenCode、および類似のツール）でテストするモデルを、このリポジトリ内で実行してはならない。これらのハーネスは `AGENTS.md` と `README.md` を自動的に読むからである。
5. **自動採点**（`benchmark/grade.py`）：
   - 解答キーと行ごとに比較し、許容誤差は **USD 0.01** である。
   - 比較の前に、ラベル（大文字と小文字、スペース、ダッシュ、カンマ、`&`）と日付を正規化する。
   - 期待値がゼロの欠落行は正解とみなす。
   - キャッシュフロー計算書では、必須の10行、小計、現金の照合だけを見て、各調整をどの行に置いたかは見ない。
   - モデル自身の数値で恒等式を確認する：貸借対照表が貸借一致すること。期首現金 + 増減 = 期末現金 = 貸借対照表の現金。営業 + 投資 + 財務 + FX影響 = 現金の増減。
6. **差異のカテゴリー**

   | 種類 | カテゴリー | 評価に数えるか |
   |---|---|---|
   | 財務 | `RATE`、`CTA`、`ELIMINATION`、`CASH_FLOW`、`CASH_FLOW_FX`、`ROLLFORWARD`、`IDENTITY_BREAK` | はい |
   | 無効 | `CRASH`、`PATH`、`SYNTAX`、`DEPENDENCY`、`MISSING_OUTPUT`、`MISSING_LINE`、`SIGN_CONVENTION`（値は正しいが符号が逆） | いいえ |

7. **ターンごとの判定：** `PASS`、`FAIL_FINANCIAL`（財務上の差異がある）、または `FAIL_INVALID`（無効な差異またはクラッシュのみ）。`scripts/<model>/runs/turnN/grade.json` に保存する。
8. **凍結されたバージョン：** いずれかのモデルがv1プロンプトを受け取った後は、v1のデータもv1のプロンプトも変更しない。変更すると、新しい `data_version` または `prompt_version` と、新しいマイグレーションが生じる（適用済みのマイグレーションは決して編集しない）。

---

## 10. ベンチマーク実行に適用するルール

**Python環境**

| 用途 | バージョン | インタープリター |
|---|---|---|
| ベンチマークツール（`benchmark/*.py`） | 3.15.0 | `py -3.15`（`C:\Python315\python.exe`）、標準ライブラリのみ |
| 26のモデルフォルダのスクリプトのテスト | **3.13.15** | venv `~/.venvs/fincode-py3.13.15`（Dropboxの外）、pandas 3.1.1 と numpy 2.5.5 |
| GPT-5ハーネスの参照 | 3.13.5 | `C:\Python313\python.exe` |

- 各 `meta.json` には、モデルのハーネスのPythonバージョンと、テストのバージョン（常に3.13.15）を記録する。チャットでは、GPTモデルは3.13.5（GPT-6 Lunaを除く。要確認）、Claudeモデルは3.13.18、Geminiモデルはハーネスに Python がないため `null` である。エージェント型フォルダ（`claude_code_cli_`、`codex_cli_`、`agy_cli_`、`grok_cli_`、`opencode_cli_`）では、エージェントはマシンのPythonを使い、誰かがそのバージョンを記録するまでフィールドは `null` のままである。このマシンでは、デフォルトの `python` は3.15.0であり、これがエージェントの報告に現れるバージョンである。
- `benchmark/environments.json` はバージョン → インタープリターを対応付ける。各マシンでは、`.env` でパス（`FINCODE_PYTHON_3_13_15` など）とタイムアウト（`FINCODE_RUN_TIMEOUT`、デフォルト600秒）を上書きできる。テンプレートは `.env_example` である。`.env` はgitにコミットしない。

**ランナーのサンドボックス**（`benchmark/run_model.py`）

1. `data/data_*.csv` と `turnN.py` だけを含む新しい一時フォルダを作成する。解答キー、SQLiteデータベース、以前のスクリプトにはアクセスできない。
2. テスト用のインタープリターで `python turnN.py` を実行する。`PYTHONIOENCODING=utf-8` を設定し、`PYTHONPATH` も `FINCODE_*` 変数も渡さない。
3. `scripts/<model>/runs/turnN/` に書き込む：`stdout.txt`、`stderr.txt`、`exit_code.txt`（タイムアウトした場合は `timeout`）、`run_info.json`（実際のPythonとパッケージ、スクリプトのSHA-256、変更された入力、`output/` の外に書き込まれたファイル）、`output/`、そして `--grade` を指定した場合は `grade.json`。

**コマンド**（常にプロジェクトのルートから実行する）

```powershell
py -3.15 benchmark/build_db.py --rebuild           # マイグレーション + データ + 不変条件
py -3.15 benchmark/migrate.py --status             # 適用済みのマイグレーション
py -3.15 benchmark/export_csv.py                   # data/data_*.csv
py -3.15 benchmark/build_data_dictionary.py        # data/multinational_balance.md
py -3.15 benchmark/reference_solver.py             # benchmark/answer_key/
py -3.15 -m unittest discover -s benchmark/tests -t .
py -3.15 benchmark/run_model.py --model scripts/<model> --all --grade
py -3.15 benchmark/grade.py --run scripts/<model>/runs/turn3 --turn 3
py -3.15 benchmark/package_submission.py --check   # 書き込まずに提出物を検証する
```

---

## 11. 各LLMのテストの次のステップ

`scripts/` には26のモデルフォルダがある。12のチャットフォルダは、会話の中でプロンプトを受け取る。そのうち `librechat_gpt_5_medium` が公式の提出物であり、`librechat_gpt_6.2_astra_pro_xhigh` は同じ環境での試行である。14のエージェント型フォルダは、マシン上でコードを書いて実行するハーネスで同じプロンプトを受け取る。そのうち十はチャットフォルダのコピーで、接頭辞を入れ替えたものである（`claude_` → `claude_code_cli_`、`gemini_` → `agy_cli_`、`openai_` → `codex_cli_`）。残りの4にはチャットフォルダがない：`codex_cli_gpt_6_terra_xhigh`（Codex）、`grok_cli_grok_4.7_xhigh`（Grok CLI）、そして二つの `opencode_cli_*` フォルダ（OpenCode。モデルはOpenRouter経由）。プロンプト、データ、ランナー、解答キーは両モードで同じである。この比較により、コードを実行できることが会計上の誤りを変えるかどうかがわかる。

**チャットフォルダ**

1. モデルのインターフェースで、このリポジトリの外で新しいチャットを開く（第9節のルール4を参照）。
2. `benchmark/prompts/turn1.md` を変更せずに貼り付ける。応答のコードを編集せずに `scripts/<model>/turn1.py` に保存する。ファイルが完全に届いたこと（`main()` で終わり、コンパイルできること）を確認する。モデルが自分のサンドボックス内のスクリプトでファイルを書いた場合（`Path("turnN.py").write_text(...)`）、コードはその文字列の値であり、ブロックの生のテキストではない。
3. `py -3.15 benchmark/run_model.py --model scripts/<model> --turn 1 --grade` を実行する。期待値：`PASS`。
4. `turn2.md`（期待値 `PASS`）と `turn3.md`（期待値 `FAIL_FINANCIAL`）で繰り返す。あるターンが失敗しても次のプロンプトに進む。ベンチマークは受け取ったとおりに結果を記録する。
5. トランスクリプトまたは会話のエクスポートをモデルフォルダに保存する。
6. `meta.json` に記入する：`conversation_date`、`interface`、`model_id`（確認できた場合）、`notes`。
7. `README.md` の結果表を、各 `grade.json` の判定で更新する。

**エージェント型フォルダ**（`claude_code_cli_*`、`codex_cli_*`、`agy_cli_*`）

1. **クリーンフォルダ：** このリポジトリの外、かつDropboxの外に新しいフォルダを作成し、9つの `data_*.csv` ファイルだけを含む `data/` サブフォルダを置く（`calculation_breakdown.xlsx` は決して入れない）。そこに `AGENTS.md`、`README.md`、`CLAUDE.md`、`GEMINI.md`、`benchmark/`、`docs/`、`.git` があってはならない。ハーネスがこれらのファイルを読むからである。
2. **クリーンな設定：** フック、プラグイン、スキル、MCPサーバー、メモリ、グローバルなユーザー指示（`~/.claude/CLAUDE.md` や `~/.codex/AGENTS.md` など）を無効にする。これらはプロンプトを書き換えたり補ったりするため、テストが同じものではなくなる。
3. **セッション：** そのフォルダでハーネス（Claude Code、Codex、Antigravity CLI、Grok CLI、またはOpenCode）を開き、フォルダ名のモデルと推論レベルを使う。3つのプロンプトを変更せずに、メッセージごとに一つずつ、同じセッションに貼り付ける。
4. **権限：** クリーンフォルダ内での読み取り、書き込み、実行を承認する。これらはこのモードの一部である。パッケージのインストールとネットワークアクセスは拒否する。質問に答えたり、ヒントを与えたりしない（第9節のルール2）。
5. **コード：** 各ターンの終わりに、エージェントがクリーンフォルダに残した `turnN.py` を、編集せずに `scripts/<folder>/turnN.py` にコピーする。エージェントが後で以前のターンのファイルを変更する可能性があるため、すぐにコピーする。
6. **採点：** チャットフォルダと同じようにランナーを実行する。ランナーはサンドボックスでスクリプトを再実行し、エージェントがクリーンフォルダで生成した出力は数えない。
7. **記録：** `meta.json` に `conversation_date`、`model_id`、`harness_python_version`（エージェントが使ったバージョン。例えば、セッション内での `python --version` の出力から）を記入する。ハーネスのバージョンを `notes` に記し、セッションのトランスクリプトを保存する。

一部のフォルダにある `README.md` は、セッションの最後、ターン3の後にモデルが書いたドキュメントである。採点対象ではない。その段階でエージェントがスクリプトに手を加える可能性があるため、READMEを依頼する前に `turnN.py` ファイルをコピーしておく。

2026-11-29時点の状況（`grade.json` で確認済み）：採点済みのフォルダが19、スクリプトのないフォルダが7（`pending`）。二つのフォルダでは、モデルがトークン上限に達し、すべてのスクリプトを生成しなかった（`token limit`）。`librechat_gpt_6.2_astra_pro_xhigh` はターン2で、`grok_cli_grok_4.7_xhigh` はターン1で止まった。

| フォルダ | プロバイダー | モデル | インターフェース | 推論 | ハーネスのPython | 公式 | ターン1 | ターン2 | ターン3 |
|---|---|---|---|---|---|---|---|---|---|
| `librechat_gpt_5_medium` | OpenAI | GPT-5 (`openai/gpt-5`) | LibreChat via OpenRouter | medium | 3.13.5 | **はい** | PASS | PASS | FAIL_FINANCIAL |
| `librechat_gpt_6.2_astra_pro_xhigh` | OpenAI | GPT-6.2 Astra Pro (`openai/gpt-6.2-astra-pro`) | LibreChat via OpenRouter | xhigh | 3.13.5 | いいえ | PASS | PASS | トークン上限 |
| `openai_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | ChatGPT Chat | xhigh | 3.13.5 | いいえ | 未実施 | 未実施 | 未実施 |
| `openai_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | ChatGPT Chat | medium | 要確認 | いいえ | PASS | FAIL_FINANCIAL | FAIL_FINANCIAL |
| `openai_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | ChatGPT Chat | thinking | 要確認 | いいえ | PASS | PASS | PASS |
| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Chat | xhigh | 3.13.18 | いいえ | PASS | PASS | PASS |
| `claude_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Chat | xhigh | 3.13.18 | いいえ | PASS | PASS | PASS |
| `claude_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Chat | medium | 3.13.18 | いいえ | PASS | PASS | PASS |
| `claude_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Chat | medium | 3.13.18 | いいえ | PASS | PASS | PASS |
| `gemini_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Gemini Chat | high | Pythonなし | いいえ | PASS | PASS | PASS |
| `gemini_neon_4_high` | Google | Gemini Neon 4 | Gemini Chat | high | Pythonなし | いいえ | PASS | PASS | PASS |
| `gemini_flash_3.8_medium` | Google | Gemini Flash 3.8 | Gemini Chat | medium | Pythonなし | いいえ | 未実施 | 未実施 | 未実施 |
| `codex_cli_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | Codex CLI | xhigh | 要記録 | いいえ | PASS | PASS | PASS |
| `codex_cli_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | Codex CLI | medium | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `codex_cli_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | Codex CLI | thinking | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `codex_cli_gpt_6_terra_xhigh` | OpenAI | GPT-6 Terra | Codex CLI | xhigh | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `claude_code_cli_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Code CLI | xhigh | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `claude_code_cli_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Code CLI | xhigh | 3.15.0 | いいえ | PASS | PASS | PASS |
| `claude_code_cli_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Code CLI | medium | 3.15.0（および3.13.5） | いいえ | PASS | PASS | PASS |
| `claude_code_cli_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Code CLI | medium | 要記録 | いいえ | PASS | PASS | PASS |
| `agy_cli_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Antigravity CLI | high | 3.15.0 | いいえ | PASS | PASS | PASS |
| `agy_cli_neon_4_high` | Google | Gemini Neon 4 | Antigravity CLI | high | 要記録 | いいえ | 未実施 | 未実施 | 未実施 |
| `agy_cli_flash_3.8_medium` | Google | Gemini Flash 3.8 | Antigravity CLI | medium | 要記録 | いいえ | PASS | PASS | PASS |
| `grok_cli_grok_4.7_xhigh` | xAI | Grok-4.7 | Grok CLI | xhigh | 3.15.0（要確認） | いいえ | PASS | トークン上限 | トークン上限 |
| `opencode_cli_deepseek_4.1_flash_high` | DeepSeek | DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash`) | OpenCode CLI via OpenRouter | high | 3.15.0 | いいえ | PASS | PASS | FAIL_FINANCIAL |
| `opencode_cli_nemotron_3_ultra_high` | NVIDIA | Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) | OpenCode CLI via OpenRouter | high | 3.15.0（要確認） | いいえ | FAIL_FINANCIAL | FAIL_FINANCIAL | FAIL_FINANCIAL |

**2026-11-29に採点したフォルダの財務上の失敗**（値はUSD。詳細は `scripts/<folder>/runs/turnN/grade.json`）

- `opencode_cli_deepseek_4.1_flash_high`、ターン3：運転資本の増減を、USD建て連結貸借対照表の間の差額（売掛金 −40,155,000.00、棚卸資産 −30,358,750.00、買掛金 +21,757,500.00、税金 +4,980,000.00）から求めた。この差額にはFX換算による変動が含まれ、現金に対するFX影響は残差になった。営業キャッシュフローは341,064,970.00（解答キー 353,499,060.00）、FX影響は23,209,467.30（解答キー 10,775,377.30）：両方の行に同じ12,434,090.00の差異がある。設備投資、非資金のFX損失、財務活動は正しい。
- `opencode_cli_nemotron_3_ultra_high`、ターン1から3：ターン1では、2025年の利益剰余金が RE₀ − 当期純利益 + 配当 と符号が反転した形で算出され、BR01の資本拠出が資本金から差し引かれた（89,800,000.00、解答キー 110,200,000.00）。残差として計算したCTAがその差を吸収し、USD建てのUS01のCTAが −207,280,000.00 になった。2024年のCTAは符号が反転していた（`SIGN_CONVENTION`。数えない）。ターン2と3はこれらの誤りを引き継ぎ、さらに別の誤りを加えている：グループ内売上の消去が符号を反転してCOGSに入り（−2,025,900,800.00、解答キー −1,805,900,800.00）、その結果、連結当期純利益が24,822,020.00（解答キー 244,822,020.00）になった。キャッシュフロー計算書では、DeepSeekの運転資本の近道を繰り返し、借入金をUSD建て貸借対照表の間の差額から導いている（−44,900,000.00、解答キー −54,300,000.00）。
- 運転資本の近道は、GPT-5の公式 `turn3.py` にあるものと同じである。このコードも借入金をUSD建て貸借対照表の間の差額から導き、BR01のFX損失（1,228,800.00）を営業活動から除外している。

19の採点済みフォルダの定性的分析（8つの要素にわたる1から5のスコア、根拠、種類別の誤り、上位3件と下位3件の判定を含む）は `benchmark/README_ja-JP.md` にある。

---

## 12. LILTへの正式提出：ルールと手順

**課題のルール**

- LibreChatでの会話、プロバイダーはOpenRouter、モデルは正確に `openai/gpt-5`、デフォルトのmedium reasoning。
- ちょうど3件のユーザーメッセージと3件の応答で、同じPythonプログラムについてのものであり、すべて英語である。
- ターン1と2は、通常の一貫した依頼である。ターン3は明確で、無害で、現実的で、前のターンと整合している。
- 失敗は最後の応答のコードを実行したときに現れ、正しい結果は独立に証明される。
- JSONエクスポートには、3件のメッセージ、3件の応答、`openai/gpt-5` の識別子、生成設定が含まれていなければならない。
- 複数のアイデアを試してよいが、提出するのは編集されていない3ターンの会話一つだけである。

**手順**

1. **試行：** 使い捨てのLibreChatチャットで `openai/gpt-5` を使って3つのプロンプトを実行し、ターン3がクラッシュではなく財務上の理由（`FAIL_FINANCIAL`）で失敗することをランナーで確認する。
2. **セットアップ：** <https://chat.librechat.ai/> で **OpenRouter** → `openai/gpt-5` を選択し、`"hi"` を送信して、LILTから提供されたAPIキーを貼り付けて保存する。
3. **公式の会話：** **新しいチャット** を開き（`"hi"` は含めない）、`turn1.md`、`turn2.md`、`turn3.md` を一つずつ、編集や再生成をせずに貼り付ける。
4. **ターン1と2の検証：** 各コード応答を `scripts/librechat_gpt_5_medium/turnN.py` に保存し、ランナーを実行する。ターン1またはターン2が `PASS` にならなければ、チャットを破棄して手順3に戻る。
5. **ターン3：** `turn3.py` を保存し、`run_model.py --model scripts/librechat_gpt_5_medium --turn 3 --grade` を実行して、`grade.json` と `stdout.txt` を証拠として保管する。
6. **エクスポート：** チャットで共有ボタン → **Export** → **json**。`conversation.json` に名前を変更し、内容を変えずにルートのプレースホルダーと置き換える。
7. **説明：** `explanation.pdf` を自分で英語で書き、下記の9つの質問に、解答キー（第8節）と `grade.json` の数値を使って答える。
8. **パッケージ：** `py -3.15 scripts/check_calculation_breakdown.py .` と `py -3.15 benchmark/package_submission.py --check` を実行し、指摘された点を修正する。その後、パッケージャーを `--check` なしで実行して `uakiti_nascimento_fincode.zip` を書き出す。
9. **最終確認：** 下記のチェックリストを確認し、ZIPを提出する。

**パッケージャーが保証すること**

- ZIPには単一のフォルダ `uakiti_nascimento_fincode/` が含まれ、その中に `conversation.json`、`explanation.pdf`、`data/`（CSV、XLSX、またはJSONのみ）がある。その中身は、9つの入力ファイル `data_*.csv` と検証用ワークブック `calculation_breakdown.xlsx` である。`.sqlite3`、`.md`、`.sql`、スクリプト、解答キーのファイルは含まない。
- 空または無効なファイル、3件のユーザーメッセージと3件の応答を持たない会話、エクスポートに `openai/gpt-5` モデルがないこと、`data_` 接頭辞のないデータファイル（唯一の例外は `calculation_breakdown.xlsx`）、存在しないまたは無効な `calculation_breakdown.xlsx`、新たにSQLiteからエクスポートしたものと異なるCSV、公式の `turn3.py` が読むのに `data/` にないファイルを拒否する。
- 書き込んだ後、ZIPを開き直し、すべてのファイルを元のファイルとバイト単位で比較する。

**検証用ワークブック（`data/calculation_breakdown.xlsx`）**

- 公式の提出物の一部であり、モデルのコードとは独立に計算を検証する成果物である。ブリーフは `data/` 内のXLSXファイルを認めており、プログラムはこのファイルを読まない。
- 第13節のターン3ワークブックを `data/` に置いたもので、`scripts/turn3.xlsx` と同じ3,557個の数式を持つ。Power Queryが9つの `data_*.csv` ファイルを読み込み、スプレッドシートの数式が三つのターンを再構築する。手順ごとに一つのタブがあり、財務諸表は `result` タブに、コントロールは `checks` タブにある。
- CSVは自分のフォルダから読む（`config!DataFolder` はワークブックのフォルダの後に `..\data\` を付けたもの）。そのため、ZIPから展開したフォルダでも動作する。開いて「データ」→「すべて更新」を実行する。
- 2026-12-01に `scripts/check_calculation_breakdown.py` で検証した：`scripts/turn3.xlsx` と異なる数式はなく、`result` タブの468の値はすべて解答キーと一致し（USD 0.01）、121のチェックはすべて `PASS` を返す（ログは第14節）。
- 解答キーを計算するため、決してモデルには渡さず（第9節のルール4）、クリーンフォルダには `data_*.csv` ファイルだけを置く。

**`explanation.pdf` の必須構成**（候補者がAIなしで書く）

1. **Finance task and user:** 財務タスクは何か、誰がそのプログラムを使うか。
2. **Purpose of each turn:** 3つのターンそれぞれの目的。
3. **Why turns 1 & 2 succeeded:** ターン1と2が成功するように設計された理由。
4. **Turn 3 request:** ターン3で正確に何を依頼したか。
5. **Reasonableness and financial convention:** その依頼が公正である理由と、それを裏付けるルールまたは慣行。
6. **Expected result & computation:** 正しい結果と段階的な計算。
7. **Actual result of the model:** GPT-5のコードが出力した正確な数値。
8. **Steps to reproduce:** データを使ってスクリプトを実行し、誤りを再現する方法。
9. **Model limitation exposed:** 明らかになった推論の限界と、モデルがとった近道。

**最終提出チェックリスト**

- [ ] 会話にはちょうど3件のユーザーメッセージと3件のモデル応答がある。
- [ ] エクスポートはmedium reasoningの `openai/gpt-5` によるもので、編集されていない。
- [ ] 会話と `explanation.pdf` は100%英語である。
- [ ] ターン1と2はランナーで `PASS` を得た。
- [ ] 応答3のコードを実行し、記述した財務上の失敗（`FAIL_FINANCIAL`）を再現した。
- [ ] `explanation.pdf` は完全かつ簡潔で、解答キーとモデルの数値を含み、AIなしで書かれている。
- [ ] `data/` には、コードが読む名前の9つの `data_*.csv` ファイルがある。
- [ ] `data/calculation_breakdown.xlsx` があり、`scripts/check_calculation_breakdown.py` が合格する。
- [ ] `package_submission.py` が `uakiti_nascimento_fincode.zip` を書き出し、検証した。

---

## 13. 実行チェックリスト：実装済みかつ検証済み

**実装済みかつ検証済み（2026-11-27から2026-11-29）**

- [x] `data_*` テーブルを持つマイグレーション0001–0004（`data/multinational_balance.sql`、`benchmark/migrate.py`）。適用、ロールバック、ステータスをテスト済み。
- [x] `build_db.py --rebuild` で生成したデータベース `data/multinational_balance.sqlite3`。すべての不変条件が合格。
- [x] 9つの `data/data_*.csv` CSV（合計286行）。小数点、桁区切りなし、丸めなし。float → CSV → float の往復は正確。
- [x] 稼働中のスキーマから生成したデータ辞書 `data/multinational_balance.md`。
- [x] `Decimal` による独立した解答キー：66のチェックが合格。解答ファイル19と証明3。UK01のCTAを手計算で検証（−6,430,000）。
- [x] ターン3の4つのトラップすべてに重要性がある（USD 1百万超、かつ当該項目の5%超）。
- [x] 財務カテゴリーと無効カテゴリー、恒等式、USD 0.01の許容誤差を備えた採点ツール。
- [x] Python 3.13.15（pandas 3.1.1、numpy 2.5.5）でのサンドボックス化されたランナー。`.env` を使い、`FINCODE_*` の漏れはない。
- [x] 英語（ASCII）のv1プロンプト。解答キーと整合し、解答キーの数値を含まない。
- [x] 完全な `meta.json` を持つ21のモデルフォルダ：チャット11とエージェント型コピー10（`claude_code_cli_`、`codex_cli_`、`agy_cli_`、2026-11-28。`gemini_neon_4_high`、`openai_gpt_6_luna_thinking`、およびコピーの `agy_cli_neon_4_high` と `codex_cli_gpt_6_luna_thinking` は同じ日に追加した）。違いはフォルダ、インターフェース、ハーネスのPython、メモだけである。公式は `librechat_gpt_5_medium` だけである。
- [x] （2026-11-29）モデル一覧を26フォルダ（チャット12、エージェント型14）に更新した。チャット `librechat_gpt_6.2_astra_pro_xhigh`（試行、非公式）と、チャットフォルダのない4つのエージェント型フォルダ（`codex_cli_gpt_6_terra_xhigh`、`grok_cli_grok_4.7_xhigh`、`opencode_cli_deepseek_4.1_flash_high`、`opencode_cli_nemotron_3_ultra_high`）を追加した。テストは、一覧、各ハーネスのインターフェース、クリーンフォルダのルールを検証する。仕様書のルール15に `meta.json` の修正が記録されている。
- [x] （2026-11-29）エージェント型の接頭辞を `_cli_` で統一した：`grok_cli_` や `opencode_cli_` と同様に、`agy_cli_`、`claude_code_cli_`、`codex_cli_` とした。11フォルダの名前を変更し、`model_folder` と参照を更新した。採点済みの18ターンを新しい名前で再実行し、判定と出力は同一のままだった（仕様書のルール16）。
- [x] （2026-11-29）プロジェクトをgitでバージョン管理した：モデルフォルダごとに一つのコミット（26）と、`scripts/`、`benchmark/log/`、`benchmark/answer_key/`、テスト、仕様書、`AGENTS.md`、`README.md` の個別のコミットを作成し、fast-forwardで `master` に取り込んだ。gitから除外されているのは、`.gitignore` が除外するもの（`.env`、キャッシュ、`*.log`、ZIP）だけである。`.gitattributes` はプロジェクトのテキストをLFで保存し、`conversation.json`、コード、トランスクリプト、モデルフォルダの実行結果、およびランナーの偽モデルをバイト単位でそのまま保持する（`-text`）。これにより、クローン後も `run_info.json` の `script_sha256` が一致し続ける。
- [x] （2026-11-29）`benchmark/README_ja-JP.md` での応答の定性的分析：19の採点済みフォルダについて、8つの要素にわたる1から5のスコア、根拠、種類別の誤り。3ターンすべてが採点された17フォルダのうち、上位3件は `claude_opus_5.5_xhigh`、`claude_fable_5.2_xhigh`、`claude_code_cli_opus_5.5_xhigh`、下位3件は `opencode_cli_nemotron_3_ultra_high`、`openai_gpt_6_luna_medium`、`librechat_gpt_5_medium` である。客観的な指標は `scripts/analyze_model_answers.py`（第14節）による。この分析は評価対象モデルの一つであるClaude Opus 5.5が書いたものであり、より主観的なスコア（要素1と6）には人間によるレビューが必要である。
- [x] （2026-11-29）`scripts/build_excel_workbooks.py` で生成したExcelワークブック `scripts/turn1.xlsx`、`turn2.xlsx`、`turn3.xlsx`：各ターンを、スプレッドシートの数式（SUMIFS、COUNTIFS、INDEX/MATCH、SUM、IF。VBAや動的配列は使わない）だけで再構築する。ステップごとに一つのタブ、グローバル変数と勘定科目表の対応付けを持つ `config` タブ、レポート形式の財務諸表を持つ `result` タブがあり、すべて英語である。9つのCSVはすべてPower Queryで読み込み、Power Queryがnullと型（en-USカルチャー）を処理する。`result` タブの1,090の値はすべて解答キーと一致し（USD 0.01）、`checks` タブの246のチェックはすべて `PASS` を返す（48、77、121）。2025年のGBP期末日レートを1.34から1.40に変更してRefresh Allを実行すると、UK01とFX影響（+2,250,000.00）が変動し、121のチェックはすべて `PASS` のままだった。ワークブックにハードコードされた値はない。
- [x] （2026-11-30）英語がプロジェクトの公用語になった：サフィックスのないMarkdownファイルが主要ファイルであり、`_pt-BR.md` と `_ja-JP.md` の翻訳は手作業で維持する。`docs/` にあった古いポルトガル語名の文書は、英語名の文書に置き換えた。モデルフォルダ外のすべてのMarkdownファイルで参照を確認した：英語ファイルは英語ファイルだけを指し、翻訳は自分の言語のファイルを指し（ファイルそのものを指す場合は英語ファイル。冒頭の注記を参照）、すべてのリンクのアンカーが存在し、引用されたすべてのスクリプトが存在する（`scripts/check_references.py`、第14節）。`scripts/check_model_table.py` は再び英語の表（英語のヘッダーとステータス語）を読み、単発スクリプトは英語の仕様書を指す。
- [x] （2026-11-30）日本語訳：84の主要Markdownファイルのそれぞれについて、モデルフォルダを含め、隣に `_ja-JP.md` を置いた。英語ファイルから `scripts/translate_md.py`（第14節）を使って翻訳した。pt-BRファイルが変更せずに残したコードブロックはバイト単位でそのままコピーし、数値、数値の形式、ファイル名、データのラベル、会計の標準的な名称と略語は英語のままにした。`verify` は84ファイルすべてでエラー0件を返し、各ファイルは英語の元ファイルの行数と改行形式を保ち、`check_references.py --include-model-folders` はリンク切れもアンカー切れも検出しない（ログは第14節）。
- [x] （2026-12-01）公式の提出物に検証用ワークブックを加えた：`data/calculation_breakdown.xlsx` は `data/` に置いたターン3ワークブック（第12節）で、ZIPに入る。`package_submission.py` は、これを `data_` 接頭辞のない `data/` 内の唯一のファイルとして受け入れ、存在しない場合やXLSXファイルでない場合はパッケージを拒否する（新しいテスト）。新しい `scripts/check_calculation_breakdown.py` が、その数式、`result` の468の値、121のチェックを確認した（第14節）。AGENTSの二つの翻訳は、仕様書と計画書をそれぞれ自分の言語でリンクするようになり、ポルトガル語版は英語版の本ファイルに追いついた。
- [x] （2026-12-01）三つの言語のルートREADME：タイトルの下に言語リンク（英語、ポルトガル語、日本語）を置いた。これはリンクの言語ルールの唯一の例外であり（冒頭の注記）、`scripts/check_references.py` は報告しない。成果物の行に検証用ワークブックを加え、「はじめに」のコマンド、テスト数、ファイル構成を最新にした。説明の行には各言語の説明へのリンクを置いた：公式でZIPに入る `explanation.pdf` と、ZIPの対象外の翻訳 `explanation_pt-BR.pdf`、`explanation_ja-JP.pdf` である。ほかのREADMEで英語名を残す参照は、すべて冒頭の注記の例外である。
- [x] `.gitignore`、`.env_example`、`.env`（ローカル）。
- [x] パッケージャー `benchmark/package_submission.py`：空のプレースホルダーを拒否する。2026-12-01には、記入済みの `conversation.json` と `explanation.pdf`、および検証用ワークブックで、`--check` が準備完了を返す。
- [x] 完全なテストスイート：65のテストが合格（`py -3.15 -m unittest discover -s benchmark/tests -t .`）。
- [x] 仕様書と計画書を更新済み。この `AGENTS.md` が主要文書である。

**未実施**

- [ ] 3つのプロンプトを26のモデルフォルダすべて（チャット12、エージェント型14）で実行し、各ターンを採点する（第11節）。2026-11-29時点で、19フォルダが、存在するすべてのスクリプトについて採点済みである：17は3ターンすべて、2はモデルがトークン上限に達したもの（`librechat_gpt_6.2_astra_pro_xhigh` はターン1と2、`grok_cli_grok_4.7_xhigh` はターン1のみ）。その日に採点した27のスクリプトはすべて終了コード0で終了し、入力を変更せず、`output/` の外に書き込まなかった：`PASS` が23、`FAIL_FINANCIAL` が4（ターン3の `opencode_cli_deepseek_4.1_flash_high` と、3ターンすべての `opencode_cli_nemotron_3_ultra_high`）。まだスクリプトがないもの：`openai_gpt_5.6_terra_xhigh`、`gemini_flash_3.8_medium`（どちらも空のトランスクリプトしかない）、`codex_cli_gpt_6_luna_medium`、`codex_cli_gpt_6_luna_thinking`、`codex_cli_gpt_6_terra_xhigh`、`claude_code_cli_fable_5.2_xhigh`、`agy_cli_neon_4_high`。切り詰められていた `gemini_neon_4_high` の `turn3.py` は、2026-11-28にトランスクリプトから復元して再採点した（`PASS`。詳細は `meta.json` の `notes`）。
- [x] LibreChatでの公式の会話をリハーサルし、実施する（第12節）。
- [x] 公式の `conversation.json` をエクスポートする。
- [x] `explanation.pdf` を書く（候補者が、AIなしで）。
- [ ] `package_submission.py`（`--check` なし）でZIPを生成して検証する。2026-12-01時点でルートにある `uakiti_nascimento_fincode.zip` はパッケージャーが書いたものではない：ファイルがアーカイブの最上位に置かれており、ブリーフが求める `uakiti_nascimento_fincode/` フォルダがない。
- [ ] 任意：公式の `turn3.py` をpandas 2.xでも実行し、失敗がpandasのバージョンに依存しないことを示す。

---

## 14. 作成したスクリプト

すべてプロジェクトのルートから実行する。ツールはPython 3.15と標準ライブラリだけを使う。

| ファイル | 目的 | コマンド | テスト |
|---|---|---|---|
| `data/multinational_balance.sql` | マイグレーション0001–0004（`data_*` テーブルと検証用ビューのDDL） | `migrate.py` が適用 | `test_migrate` |
| `benchmark/migrate.py` | マイグレーションを適用、ロールバック、一覧表示する（チェックサム付き） | `py -3.15 benchmark/migrate.py [--status \| --rollback]` | `test_migrate`（5） |
| `benchmark/dataset_v1.py` | `Decimal` によるv1の経済ドライバー（事業体、レート、残高、事象） | `build_db.py` がインポート | `test_build_db` |
| `benchmark/build_db.py` | SQLiteデータベースを生成し、不変条件を確認する | `py -3.15 benchmark/build_db.py --rebuild` | `test_build_db`（6） |
| `benchmark/export_csv.py` | SQLite → `data/data_*.csv` | `py -3.15 benchmark/export_csv.py` | `test_export`（5） |
| `benchmark/build_data_dictionary.py` | `data/multinational_balance.md` を生成する | `py -3.15 benchmark/build_data_dictionary.py` | `test_export` |
| `benchmark/reference_solver.py` | CSVだけを読み、`Decimal` で解答キーと証明を作る | `py -3.15 benchmark/reference_solver.py` | `test_reference_solver`（9） |
| `benchmark/grade.py` | 実行結果を解答キーに対して採点する | `py -3.15 benchmark/grade.py --run <folder> --turn N` | `test_grade`（7） |
| `benchmark/run_model.py` | サンドボックスで `turnN.py` を実行し、すべてを保存する | `py -3.15 benchmark/run_model.py --model scripts/<model> --all --grade` | `test_run_model`（7） |
| `benchmark/settings.py` | `.env` を読む（`FINCODE_*` のみ） | `run_model.py` がインポート | `test_settings`（8） |
| `benchmark/package_submission.py` | `uakiti_nascimento_fincode.zip` を検証し、作成する | `py -3.15 benchmark/package_submission.py [--check]` | `test_package_submission`（7） |
| `benchmark/environments.json` | Pythonバージョン → インタープリター | — | `test_prompts_and_meta` |
| `benchmark/prompts/turn1.md`、`turn2.md`、`turn3.md` | 英語のv1プロンプト | チャットに貼り付ける | `test_prompts_and_meta`（11） |
| `.env_example`、`.env`、`.gitignore` | ローカル設定とgitのルール | — | `test_settings` |
| `scripts/validate_python_version.py` | Pythonのバージョンを確認する（ユーザーのスクリプト） | `python scripts/validate_python_version.py --exact 3.13.15` | `scripts/test_validate_python_version.py` |

**`scripts/` の補助スクリプト**（プロジェクトのセットアップ中にエージェントが作成した。Python 3.15で、`build_excel_workbooks.py` と `check_calculation_breakdown.py` を除き標準ライブラリのみ（それぞれの行を参照）。プロジェクトのルートを引数に取る）

| ファイル | 目的 | コマンド |
|---|---|---|
| `check_model_table.py` | `AGENTS.md` と `README.md` のモデル表を、`meta.json` と `grade.json` に照らして確認する | `py -3.15 scripts/check_model_table.py .` |
| `check_references.py` | モデルフォルダ外のファイル参照を確認する：すべてのMarkdownリンク、アンカー、バッククォート内のパスが存在すること。英語ファイルが決して翻訳を指さないこと（各 `TRANSLATION_TO_EN` の検出結果は、冒頭の注記の例外に照らしてレビューする）。別の言語の同じ文書へのリンク（ルートのREADMEの言語リンク）は報告しない。`benchmark/` と `scripts/` のパスリテラルが存在すること。読み取り専用で、リンク切れがあれば終了コード1 | `py -3.15 scripts/check_references.py . [--include-model-folders]` |
| `summarize_runs.py` | 全フォルダの `grade.json` を要約する：判定、カテゴリー、最初のN件の差異 | `py -3.15 scripts/summarize_runs.py . [N]` |
| `translate_md.py` | 手作業の翻訳を支援する：`skeleton` はpt-BRファイルが変更せずに残したコードブロックを取り出し、`merge` はそれらをバイト単位で元に戻して、英語ファイルの改行スタイルで `<name>_ja-JP.md` を書き出し、`verify` は翻訳を英語の原文と比較する（コードブロック、数字、インラインコード、リンク先、見出し、表の形が一致しなければならない）。`slugs` はファイルの見出しアンカーを出力する | `py -3.15 scripts/translate_md.py verify . <file.md> ...` |
| `analyze_model_answers.py` | 採点した各ターンの客観的な指標で、`benchmark/README_ja-JP.md` の分析の基礎となる：ランナー、採点ツール、出力、モデルの `checks.csv`、構文木から読み取ったコード要件、テキストのサイズ。読み取り専用で、モデルのスクリプトは一切実行しない | `py -3.15 scripts/analyze_model_answers.py . [output.csv]` |
| `build_excel_workbooks.py` | Excel COM経由で `scripts/turn1.xlsx`、`turn2.xlsx`、`turn3.xlsx`（Power Query + 数式、第13節）を生成し、`result` タブのすべての値を `benchmark/answer_key/turnN/` と、`checks` タブのすべての行を照合して、ログを書き出す。Excel for Windows（2016以降）、`pywin32`、`openpyxl` が必要 | `py -3.15 scripts/build_excel_workbooks.py . [--turn N ...] [--check-only]` |
| `check_calculation_breakdown.py` | 提出物の検証用ワークブック `data/calculation_breakdown.xlsx`（第12節）を確認する：数式が `scripts/turn3.xlsx` と同じか、`result` タブの各値が `benchmark/answer_key/turn3/` と一致するか（USD 0.01）、`checks` タブの各行を、Excelが保存した値で確認し、ログを書き出す。読み取り専用で、`openpyxl` が必要 | `py -3.15 scripts/check_calculation_breakdown.py .` |
| `duplicate_selected.py` | 指定したチャットフォルダのエージェント型コピーを作成する。コピー先のフォルダが既に存在する場合は拒否する | `py -3.15 scripts/duplicate_selected.py . <chat_folder> ...` |
| `restore_neon_turn3.py` | 切り詰められた `turn3.py` を、モデル自身がそれを書くのに使ったスクリプトから復元する（仕様書のルール14）。`--write` なしでは比較だけを行う | `py -3.15 scripts/restore_neon_turn3.py scripts/<folder> <backup_folder> [--write]` |
| `probe_float.py` | float → CSV → float の往復と、`STRICT` テーブルの `REAL` を証明する | `py -3.15 scripts/probe_float.py` |
| `fake_model_turn1.py` | ランナーのテスト用の偽モデル：見えるPythonのバージョンと `FINCODE_*` 変数を出力する（2026-11-27の実行結果は `benchmark/log/fake_model_turn1/` にある） | 一時フォルダの `turn1.py` として、`run_model.py` 経由で |

単発スクリプトは、適用済みの変更の記録として保管している。再実行すると、拒否する（古いテキストがもう存在しない、またはコピー先のフォルダが既に存在する）か、何も変更しない：`rename_tables.py` と `rename_docs.py`（`data_` 接頭辞、2026-11-27）。`duplicate_models.py`、`register_new_models.py`、`rename_fable.py`、`record_verdicts.py`（2026-11-28）。`update_model_list.py`、`record_runs.py`、`rename_agentic_prefixes.py`（このスクリプトには `--verify` もあり、実行結果をスナップショットと比較する）、`commit_model_folders.py`（モデルフォルダごとに一つのコミット。`--dry-run` でメッセージをプレビューできる）（2026-11-29）。`fix_language_references.py`（言語に整合したMarkdown参照、2026-11-30）。単発スクリプトは実行した日付時点のフォルダ名を引用し、当時の文書にあったポルトガル語の文言に一致させているため、現在の英語ファイルに対しては、何かを書き込む前に最初のアサーションで停止する。それらのファイルパスは現在の英語ファイルだけを指す（例：`docs/specs/2026-11-27-multi-currency-consolidation-design.md`）。翻訳を書き込むスクリプトはない。

ログは `benchmark/log/` に保存される：`runner_2026-11-29.log`（2026-11-29に採点した27のスクリプトにわたるランナーの出力。古いフォルダ名のまま）、`rename_agentic_prefixes_2026-11-29.json`（接頭辞の入れ替え前の実行結果のスナップショット）、`model_answers_metrics_2026-11-29.csv`（`analyze_model_answers.py` の出力：採点済みのフォルダとターンごとに一行、54行）、`excel_workbooks_2026-11-29.csv`（`build_excel_workbooks.py` の出力：解答キーと比較した `result` タブの1,090の値と、`checks` タブの246のチェック、1,336行、すべて `PASS`）、`calculation_breakdown_2026-12-01.csv`（`check_calculation_breakdown.py` の出力：検証用ワークブックの `result` の468の値と121のチェック、すべて `PASS`、`scripts/turn3.xlsx` と異なる数式なし。589行）、`check_references_2026-11-30.txt`（言語の修正後の `check_references.py` の出力：リンク切れなし、意図した `EN_TO_TRANSLATION` が1件（冒頭の注記）、すべて英語ファイルそのものを指す例外である `TRANSLATION_TO_EN` が33件、そしてPythonファイル内のテストフィクスチャまたは歴史的な名前）、`translate_md_ja-JP_2026-11-30.txt`（日本語訳：84ファイルに対する `verify`。すべてエラー0件で、英語ファイルと同じ行構造である。`_ja-JP.md` ファイルでは、`check_references.py --include-model-folders` はリンク切れを検出せず、英語の計画書にもある `MISSING_PATH` が1件（`turn1..3` のグロブ）、冒頭の注記の例外である `TRANSLATION_TO_EN` が60件である）、`fake_model_turn1/`。`.gitignore` が `*.log` を無視するため、ランナーのログはgitにコミットされない。各実行のバージョン管理された証拠は `scripts/<folder>/runs/turnN/` である。

---

## 15. 推奨事項

1. **汚染を避ける：** 解答キーは、本ファイル、`README_ja-JP.md`、`benchmark/answer_key/`、`benchmark/README_ja-JP.md` の分析、これらのファイルの隣にある翻訳（`*_pt-BR.md`、`*_ja-JP.md`）、そしてそれを計算するワークブック（`scripts/turnN.xlsx` と `data/calculation_breakdown.xlsx`）にある。提出物の検証用ワークブックである `calculation_breakdown.xlsx`（第12節）を除き、ワークブックは決して `data/` に入れない：そこではパッケージャーが `data_` 接頭辞のないほかのXLSXを拒否するが、`data_*.xlsx` に名前を変えたものは警告だけでZIPに入ってしまう。`data/` には解答キーを計算するワークブックがあるため、クリーンフォルダには9つの `data_*.csv` ファイルだけを置き、`data/` フォルダ全体を決してコピーしない。LLMはチャットまたはクリーンフォルダでのみ実行し、このリポジトリでエージェントを開いた状態では決して実行せず、ベンチマークが終わるまでリポジトリを非公開に保つ。
2. **公式の会話の前にリハーサルする：** 課題のルールでは、複数のアイデアを試すことが認められている。使い捨てのチャットで、GPT-5がターン3を財務上の理由で失敗することを確認する。
3. **GPT-5がターン3に合格した場合：** 公式チャットで、会話の途中にプロンプトを調整しない。新しい `data_version` と `prompt_version` で、予備のバリアント（第7節）に移る。
4. **コードを忠実に保存する：** 応答のコードブロック全体を、整形し直さずにコピーする。会話のエクスポートが、コードが変更されていないことの証拠である。
5. **最初の提出後にv1を凍結する：** 適用済みのマイグレーションや送信済みのプロンプトを決して編集しない。新しいマイグレーションを作成し、バージョンを上げる。
6. **パッケージを早めに検証する：** `package_submission.py --check` は、締め切り前に不足しているものを示す。
7. **説明では正確な数値を使う：** `grade.json` と `benchmark/answer_key/proofs/` の値を引用する。UK01のCTAブリッジは短い例として役立つ。
8. **マイルストーンごとのコミット：** v1データ、LLMの各ラウンド、最終提出。`.gitignore` はすでに `.env`、キャッシュ、ZIPを除外している。

---

## 16. ファイル構成

```text
uakiti_nascimento_fincode/
├── AGENTS.md                              # 本ガイド（主要文書）
├── README.md                              # 概要、解答キー、ベンチマーク、フォルダ
├── FinCode Model-Breaking Assessment.pdf  # 公式の課題説明書
├── FinCode Model-Breaking Assessment.md   # 英語の書き起こし
├── *_pt-BR.md, *_ja-JP.md                 # 各主要 .md の隣にある手作業の翻訳。エージェントは AGENTS_pt-BR.md も AGENTS_ja-JP.md も決して使わない
├── conversation.json                      # [ZIP] LibreChatのJSONエクスポート、未編集
├── explanation.pdf                        # [ZIP] 候補者の説明、AIなしで執筆
├── explanation_pt-BR.pdf                  # ポルトガル語の説明（ZIP外）
├── explanation_ja-JP.pdf                  # 日本語の説明（ZIP外）
├── uakiti_nascimento_fincode.zip          # package_submission.py の出力（gitで無視）
├── .gitignore, .env_example               # バージョン管理対象。.env はローカル
├── .gitattributes                         # プロジェクトのテキストはLF。モデルの証拠はバイト単位でそのまま（-text）
├── bi/                                    # Power BIファイル：FinCode Model-Breaking Assessment.pbix
├── data/
│   ├── data_*.csv                         # [ZIP] 入力ファイル9つ
│   ├── calculation_breakdown.xlsx         # [ZIP] 検証用ワークブック：Excelの数式によるターン3（第12節）
│   ├── multinational_balance.sql          # マイグレーション（ZIP外）
│   ├── multinational_balance.sqlite3      # マスターソース（ZIP外）
│   └── multinational_balance.md           # データ辞書（ZIP外）
├── benchmark/
│   ├── migrate.py, dataset_v1.py, build_db.py, export_csv.py, build_data_dictionary.py
│   ├── reference_solver.py, grade.py, run_model.py, settings.py, package_submission.py
│   ├── environments.json
│   ├── README.md                          # モデル応答の定性的分析（スコア、上位3件と下位3件）
│   ├── prompts/turn1.md, turn2.md, turn3.md
│   ├── answer_key/turn1/ (3), turn2/ (7), turn3/ (9), proofs/ (3)   # LLMにもZIPにも決して渡さない
│   ├── tests/ (テストファイル9個、テスト65件)
│   └── log/                               # runner_2026-11-29.log（gitで無視）、接頭辞入れ替えのスナップショット、応答の指標、Excelワークブックと検証用ワークブックの確認、参照と翻訳の確認、fake_model_turn1/
├── scripts/
│   ├── validate_python_version.py (+ テスト)
│   ├── *.py                               # エージェントの補助スクリプト22本（第14節）
│   ├── turn1.xlsx, turn2.xlsx, turn3.xlsx # Excelの数式 + Power Queryによる3ターンすべて（ZIP外）
│   ├── <チャットフォルダ12>/meta.json      # claude_*, gemini_*, openai_*, librechat_*; turnN.md, turnN.py, runs/turnN/
│   └── <エージェント型フォルダ14>/meta.json # claude_code_cli_*, agy_cli_*, codex_cli_*, grok_cli_*, opencode_cli_*; 同上、ときに README.md
└── docs/
    ├── README.md
    ├── accounting_checklist.md
    ├── accounting_standards.md
    ├── specs/2026-11-27-multi-currency-consolidation-design.md
    └── plans/2026-11-27-multi-currency-consolidation-plan.md
```

---

## 17. 技術的検証手順

- **環境：** WindowsでPowerShellまたはPythonを使って生成されたコードを実行し、数値の差異を確認する。
- **相互検証：** 暗算に頼らない。独立したスクリプト（`reference_solver.py`）または閉形式の数式（第4節）で検証する。
- **データファイル：** Windows互換のパス、プロンプトのとおりの `data_*.csv` ファイル名。
- **JSONエクスポート：** LibreChatのJSONの構造や内容を決して変更しない。
- **データやツールを変更した後：** 結果を使う前に、第10節のパイプラインとテストスイートを実行する。
