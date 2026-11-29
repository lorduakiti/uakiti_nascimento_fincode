# Fechamento e consolidação do exercício de 2025 – Meridian Table Foods

Programa em Python para o fechamento e a consolidação do exercício de 2025 de um grupo de alimentos que reporta em US GAAP, em dólares (USD). O grupo tem a controladora nos EUA (US01) e cinco controladas integrais: Reino Unido (UK01), Alemanha (DE01), França (FR01), Brasil (BR01) e Japão (JP01).

## Modelo LLM e configuração

| Item | Valor |
|---|---|
| Modelo | Claude Sonnet 5.5 (`claude-sonnet-5-5`) |
| Configuração de esforço | `medium` (médio), definida com o comando `/effort` |
| Ferramenta | Claude Code |
| Estilo de saída | *Explanatory*, ativado somente depois das três etapas de código, na geração da documentação |
| Data do registro | 29/11/2026 |

## O que foi feito

O trabalho foi desenvolvido em três etapas incrementais. Cada script é autônomo e inclui tudo o que as etapas anteriores fazem.

| Etapa | Script | Resumo | O que foi entregue | Verificações |
|---|---|---|---|---|
| 1 | [`turn1.py`](turn1.py) | [`turn1.md`](turn1.md) | Conversão dos balancetes de cada entidade para USD pelo método da taxa corrente (ASC 830-30), com o ajuste acumulado de conversão (CTA) | 54 de 54 aprovadas |
| 2 | [`turn2.py`](turn2.py) | [`turn2.md`](turn2.md) | Consolidação (ASC 810) com eliminações intercompany, DRE e balanço consolidados e movimentação do patrimônio líquido | 81 de 81 aprovadas |
| 3 | [`turn3.py`](turn3.py) | [`turn3.md`](turn3.md) | Demonstração dos fluxos de caixa pelo método indireto (ASC 230 e ASC 830-230) e movimentação do imobilizado em USD | 168 de 168 aprovadas |

Também foram criados os resumos `turn1.md`, `turn2.md` e `turn3.md` (em inglês) e este README.

## Principais resultados de 2025 (USD)

| Indicador | Valor |
|---|---:|
| Receita consolidada | 2.894.144.000,00 |
| Lucro líquido consolidado | 244.822.020,00 |
| Ativo total em 31/12/2025 | 2.293.110.087,30 |
| Patrimônio líquido em 31/12/2025 | 1.289.922.587,30 |
| Caixa líquido das atividades operacionais | 353.499.060,00 |
| Caixa e equivalentes em 31/12/2025 | 385.698.837,30 |

## Como executar

Requisitos: Python 3.13 ou superior, `pandas` e `numpy`.

Na raiz do projeto, ao lado da pasta `data/`:

```bash
python turn3.py
```

O `turn3.py` executa o processo completo. Os scripts `turn1.py` e `turn2.py` reproduzem as etapas anteriores.

Os três scripts foram testados no Python 3.13.5 (pandas 2.3.1, numpy 2.2.6) e no Python 3.15.0 (pandas 3.1.0, numpy 2.5.4), com arquivos de saída idênticos.

## Estrutura do projeto

```text
.
├── data/                 # arquivos CSV de entrada (somente leitura)
├── output/
│   ├── turn1/            # 3 arquivos CSV
│   ├── turn2/            # 7 arquivos CSV
│   └── turn3/            # 9 arquivos CSV
├── turn1.py  turn1.md
├── turn2.py  turn2.md
├── turn3.py  turn3.md
└── README.md
```

## Arquivos de saída da etapa 3 (`output/turn3/`)

| Arquivo | Conteúdo |
|---|---|
| `entity_balance_sheet_usd.csv` | Balanço de cada entidade em USD |
| `entity_income_statement_usd.csv` | DRE de cada entidade em USD |
| `eliminations.csv` | Lançamentos de eliminação |
| `consolidated_income_statement.csv` | DRE consolidada |
| `consolidated_balance_sheet.csv` | Balanço consolidado |
| `equity_rollforward.csv` | Movimentação do patrimônio líquido |
| `consolidated_cash_flow.csv` | Fluxos de caixa consolidados |
| `ppe_rollforward_usd.csv` | Movimentação do imobilizado |
| `checks.csv` | Resultado das verificações |

## Padrões de código

- Funções pequenas em estilo funcional, sem classes e sem estado global mutável.
- Apenas biblioteca padrão, `pandas` e `numpy`.
- Dados lidos somente dos CSVs originais em `data/`. Saldos, taxas e valores de eventos não são fixados no código.
- O mapeamento de contas para as linhas das demonstrações e as datas de referência estão definidos no código.

## Pontos de atenção

- **Verificações:** a aprovação mostra consistência entre os cálculos e os dados de entrada. Não substitui a revisão contábil nem a auditoria.
- **Empréstimos:** os dados trazem apenas saldos da dívida, por isso captações e amortizações representam a variação líquida de cada entidade.
- **Informações suplementares:** juros e impostos sobre o lucro pagos aparecem somente no terminal. O valor de juros pagos pressupõe que não há juros provisionados. Confirme no seu checklist de divulgação se é preciso detalhar mais os impostos.
- **Casos não suportados:** o `turn3.py` interrompe a execução se houver baixas de imobilizado, aportes de capital de acionistas externos ou movimentação do principal do empréstimo intercompany.
