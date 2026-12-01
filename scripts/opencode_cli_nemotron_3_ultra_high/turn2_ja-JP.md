# ターン2：USD でのグループの連結（ASC 810）

## 目的
換算後の六つの事業体を US GAAP（ASC 810）に基づいて連結し、グループ内項目を消去して、連結財務諸表を表示します。

## 実施した消去

### 1. グループ内貸付金
- **US01** の intercompany loan receivable 対 **BR01** の intercompany loan payable
- 金額：2024-12-31 と 2025-12-31 の両方で $50,000,000
- USD 建て、満期 2028-12-31、2025年に元本の返済なし

### 2. グループ内利息
- **US01** の受取利息（勘定 7000）対 **BR01** の支払利息（勘定 7110）
- 金額：2025年について $4,000,000
- `data_intercompany_transactions.csv` より：US01 → BR01、INTEREST、USD 4,000,000

### 3. グループ内の商品売上
- **US01** のグループ内収益（勘定 4100）対 **DE01**/**FR01** の COGS（勘定 5000）
- US01 → DE01：EUR 60,000,000 @ 期中平均 1.1 = $66,000,000
- US01 → FR01：EUR 40,000,000 @ 期中平均 1.1 = $44,000,000
- 合計：$110,000,000
- 棚卸資産はすべて第三者に再販売 → 未実現利益なし

### 4. グループ内配当
- **US01** の受取配当金（勘定 7300）対 **UK01**/**JP01** が宣言した配当（勘定 3150）
- UK01：GBP 20,000,000 @ 直物 1.37 = $27,400,000
- JP01：JPY 1,600,000,000 @ 直物 0.0068 = $10,880,000
- 合計：$38,280,000
- 連結損益計算書から消去し、子会社が宣言した配当は RE に戻し入れ

### 5. 子会社への投資
- **US01** の子会社への投資（勘定 1600）対 子会社の資本金（勘定 3000、取得日レートによる USD）
- 2024-12-31：$496,000,000
- 2025-12-31：$506,200,000（BR01 への BRL 60M の資本拠出 @ 直物 0.17 = $10.2M を含む）

## 2025年の連結損益計算書

| 表示科目 | 金額（USD） |
|-----------|-------------|
| Revenue (third-party only) | 2,894,144,000 |
| Cost of goods sold | (2,025,900,800) |
| Selling general and administrative expenses | (592,402,000) |
| Depreciation expense | (138,790,400) |
| Interest expense (external only) | (34,123,000) |
| Foreign exchange transaction loss | (1,228,800) |
| Income tax expense | (76,876,980) |
| **Net income** | **24,822,020** |

## 連結貸借対照表

### 2024-12-31
| 表示科目 | 金額（USD） |
|-----------|-------------|
| Cash and cash equivalents | 332,720,000 |
| Trade receivables | 332,550,000 |
| Inventories | 281,000,000 |
| Property plant and equipment - net | 1,143,200,000 |
| **Total assets** | **2,089,470,000** |
| Trade payables | 259,980,000 |
| Income taxes payable | 39,770,000 |
| Long-term debt | 721,600,000 |
| **Total liabilities** | **1,021,350,000** |
| Share capital | 298,400,000 |
| Retained earnings | 769,720,000 |
| Accumulated other comprehensive income | 0 |
| **Total equity** | **1,068,120,000** |
| **Total liabilities and equity** | **2,089,470,000** ✓ |

### 2025-12-31
| 表示科目 | 金額（USD） |
|-----------|-------------|
| Cash and cash equivalents | 385,698,837 |
| Trade receivables | 372,705,000 |
| Inventories | 311,358,750 |
| Property plant and equipment - net | 1,223,347,500 |
| **Total assets** | **2,293,110,087** |
| Trade payables | 281,737,500 |
| Income taxes payable | 44,750,000 |
| Long-term debt | 676,700,000 |
| **Total liabilities** | **1,003,187,500** |
| Share capital | 323,475,000 |
| Retained earnings | 642,445,625 |
| Accumulated other comprehensive income | (324,001,962) |
| **Total equity** | **1,289,922,587** |
| **Total liabilities and equity** | **2,293,110,087** ✓ |

## 2025年の純資産ロールフォワード

| 構成要素 | 期首 | 当期純利益 | 配当 | OCI | 期末 |
|-----------|---------|------------|-----------|-----|---------|
| Share capital | 298,400,000 | — | — | — | 323,475,000 |
| Retained earnings | 769,720,000 | 24,822,020 | (80,000,000) | — | 642,445,625 |
| Accumulated OCI | 0 | — | — | (324,001,962) | (324,001,962) |
| **Total equity** | **1,068,120,000** | **24,822,020** | **(80,000,000)** | **(324,001,962)** | **1,289,922,587** |

## 出力ファイル
- `eliminations.csv` — 20行（各消去の両側）
- `consolidated_income_statement.csv` — 8行
- `consolidated_balance_sheet.csv` — 28行（2日付 × 14表示科目）
- `equity_rollforward.csv` — 20行（4構成要素 × 5表示科目）
- 加えてステップ1のファイル

## 検証チェック（すべて PASS）
- 7つの消去仕訳が相殺されてゼロ
- 2つの連結貸借対照表が一致
- 純資産ロールフォワードの4つの期末残高が連結 BS と一致
- ステップ1のすべてのチェックが引き続き合格

## 要点
- 連結における CTA は**プラグ**として計算しています（事業体からの合算ではありません）
- 外部への配当は、US01 から外部株主への $80M の配当のみです
- BR01 への資本拠出により、連結の資本金が $10.2M 増加します
- Accumulated OCI = グループレベルの cumulative translation adjustment（CTA）です