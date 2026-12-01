# ドキュメント（`docs/`）

このフォルダには、`uakiti_nascimento_fincode` の技術ドキュメント、意思決定の履歴、および会計の参考資料を収める。

> **隔離ルール：** `AGENTS_ja-JP.md`（第9節、ルール4）と提出物のパッケージングルール（第12節）に従い、`docs/` はエージェント型ハーネスでテストされるLLMに一切公開せず、`uakiti_nascimento_fincode.zip` にも含めない。
>
> ドキュメント間で矛盾がある場合は、英語版の [`../AGENTS.md`](../AGENTS.md) が優先する。

## ドキュメント

| ドキュメント | 目的 |
|---|---|
| [`accounting_checklist_ja-JP.md`](accounting_checklist_ja-JP.md) | 多国籍企業の決算と連結の8段階にわたり避けるべき61の誤りをまとめたチェックリスト。技術的注記、フローの要約、出典付き |
| [`accounting_standards_ja-JP.md`](accounting_standards_ja-JP.md) | チェックリストで引用する会計・規制基準を、出所となる基準体系（ブラジル CPC/CVM、IFRS/IAS、US GAAP、その他の各国GAAP）ごとに整理したもの |
| [`specs/2026-11-27-multi-currency-consolidation-design_ja-JP.md`](specs/2026-11-27-multi-currency-consolidation-design_ja-JP.md) | v1 多通貨決算・連結ベンチマークの設計仕様書（Meridian Table Foods グループ、SQLite スキーマ、CSV エクスポート、プロンプトの取り決め、ターン3のトラップ、解答キー／採点、実行手順） |
| [`plans/2026-11-27-multi-currency-consolidation-plan_ja-JP.md`](plans/2026-11-27-multi-currency-consolidation-plan_ja-JP.md) | 実装計画書（Tasks 1–8）。マイグレーション、v1 データセットの構築、CSV エクスポート、データ辞書、独立した解答キー、採点ツール、隔離されたランナー、v1 プロンプト、`meta.json` を扱う |

## フォルダ構成

各ドキュメントの隣には、言語接尾辞（`_pt-BR.md` と `_ja-JP.md`）を付けた手作業の翻訳を置いている。英語のファイルが正本である。

```text
docs/
├── README.md
├── accounting_checklist.md
├── accounting_standards.md
├── specs/
│   └── 2026-11-27-multi-currency-consolidation-design.md
└── plans/
    └── 2026-11-27-multi-currency-consolidation-plan.md
```

関連ドキュメント：

- [`../AGENTS_ja-JP.md`](../AGENTS_ja-JP.md)：現行のルール、解答キー、トラップ、手順をまとめた主要な運用ガイド。
- [`../README_ja-JP.md`](../README_ja-JP.md)：プロジェクトの概要、最初に実行するコマンド、リポジトリの要約。
