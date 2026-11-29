# Meridian Table Foods: fechamento e consolidação FY2025 (US GAAP, em USD)

Programa em Python para o fechamento anual de 2025 do grupo Meridian Table Foods. O grupo reporta em US GAAP, com moeda de apresentação USD, e tem seis entidades: a controladora US01 e as subsidiárias integrais UK01, DE01, FR01, BR01 e JP01.

O programa foi construído em três etapas incrementais. Cada script é independente e contém tudo o que as etapas anteriores fazem. **`turn3.py` é o programa completo.**

## O que foi feito

| Etapa | Script | Norma | O que faz | Verificações |
|---|---|---|---|---|
| 1 | `turn1.py` | ASC 830-30 | Converte para USD os balancetes em moeda local de cada entidade, pelo método da taxa corrente. Gera o balanço patrimonial em 31/12/2024 e em 31/12/2025 (este após o encerramento do resultado) e a DRE de 2025. | 60 (todas aprovadas) |
| 2 | `turn2.py` | ASC 810 | Consolida as seis entidades convertidas e elimina o empréstimo intercompany, os juros intercompany, as vendas intercompany contra o CPV dos compradores, os dividendos intragrupo e o investimento em subsidiárias contra o capital social. Gera o balanço e a DRE consolidados e a mutação do patrimônio líquido, com o CTA apresentado como AOCI. | 86 (todas aprovadas) |
| 3 | `turn3.py` | ASC 230 e ASC 830-230 | Gera a demonstração dos fluxos de caixa consolidada pelo método indireto, com a linha separada "Effect of exchange rate changes on cash and cash equivalents", e a movimentação do imobilizado em USD por entidade e do grupo. Tudo concilia com o balanço consolidado. | 117 (todas aprovadas) |

### Regras de conversão (etapa 1)
- **Ativos e passivos:** taxa de fechamento da data do balanço.
- **Contas de resultado:** taxa média de 2025.
- **Capital social:** USD histórico do ano anterior; aportes de 2025 pela taxa à vista da data do aporte.
- **Dividendos:** taxa à vista da data da declaração.
- **Lucros acumulados:** saldo inicial em USD + lucro líquido − dividendos.
- **Ajuste acumulado de conversão (CTA):** valor de equilíbrio que iguala o patrimônio líquido convertido ao ativo líquido convertido.

## Como executar

Coloque o script na raiz do projeto, ao lado da pasta `data/`, e execute:

```bash
python turn3.py
```

- **Requisitos:** Python 3.13 ou superior, pandas e numpy. Nenhum outro pacote é necessário; o programa não usa `to_markdown()`.
- **Ambiente onde foi testado:** Python 3.15.0, pandas 3.1.0 e numpy 2.5.4.
- **Saída no terminal:** tabelas com títulos e, por último, a tabela de verificações (PASS/FAIL).
- **Arquivos gravados:** em `output/turnN/`, onde N é o número da etapa.

## Entradas (`data/`)

Os programas leem apenas os CSVs originais abaixo. Nenhum saldo, taxa ou valor de evento está fixo no código.

| Arquivo | Conteúdo |
|---|---|
| `data_entities.csv` | as seis entidades, moeda funcional e participação |
| `data_chart_of_accounts.csv` | plano de contas do grupo (25 contas) |
| `data_trial_balances.csv` | balancetes em moeda local em 31/12/2024 (pós-encerramento) e 31/12/2025 (pré-encerramento) |
| `data_fx_rates.csv` | taxas de fechamento, média de 2025 e à vista |
| `data_opening_translated_equity.csv` | patrimônio líquido em USD reportado em 31/12/2024 |
| `data_equity_events.csv` | dividendos e aportes de capital de 2025 |
| `data_intercompany_balances.csv` | saldos intercompany nas duas datas |
| `data_intercompany_transactions.csv` | vendas e juros intercompany de 2025 |
| `data_ppe_rollforward_lc.csv` | razão auxiliar do imobilizado em moeda local |

## Saídas

| Arquivo | Etapa | Conteúdo |
|---|---|---|
| `entity_balance_sheet_usd.csv` | 1 | balanço convertido de cada entidade nas duas datas |
| `entity_income_statement_usd.csv` | 1 | DRE convertida de cada entidade |
| `eliminations.csv` | 2 | lançamentos de eliminação, uma linha por lado (débito positivo, crédito negativo) |
| `consolidated_income_statement.csv` | 2 | DRE consolidada |
| `consolidated_balance_sheet.csv` | 2 | balanço consolidado nas duas datas |
| `equity_rollforward.csv` | 2 | mutação do patrimônio líquido consolidado |
| `consolidated_cash_flow.csv` | 3 | demonstração dos fluxos de caixa consolidada |
| `ppe_rollforward_usd.csv` | 3 | movimentação do imobilizado por entidade e do grupo (`GROUP`) |
| `checks.csv` | 1 a 3 | todas as verificações: esperado, obtido, diferença e status |

Os valores são gravados em USD, sem separador de milhar e com 2 casas decimais. Cada pasta `output/turnN/` contém todos os arquivos da sua etapa e das etapas anteriores.

## Principais resultados consolidados (USD)

| Item | Valor |
|---|---|
| Lucro líquido 2025 | 244.822.020,00 |
| Ativo total em 31/12/2024 | 2.089.470.000,00 |
| Ativo total em 31/12/2025 | 2.293.110.087,30 |
| Lucros acumulados em 31/12/2025 | 977.822.020,00 |
| AOCI em 31/12/2025 | −87.899.432,70 |
| Caixa líquido das atividades operacionais | 353.499.060,00 |
| Efeito da variação cambial sobre o caixa | 10.775.377,30 |
| Caixa em 31/12/2025 (igual ao do balanço) | 385.698.837,30 |
| Imobilizado líquido em 31/12/2025 (igual ao do balanço) | 1.223.347.500,00 |

## Decisões e convenções relevantes

- **Sinais:**
  - Internamente, débito é positivo e crédito é negativo. O arquivo `eliminations.csv` segue a mesma convenção, para que cada lançamento some zero.
  - Nas demonstrações, ativos, passivos e patrimônio líquido são positivos (um CTA devedor é negativo). Receitas e entradas de caixa são positivas; despesas e saídas de caixa, negativas.
- **CTA:** é tratado como pseudoconta de equilíbrio. Uma verificação o recalcula analiticamente a partir dos dados em moeda local e das taxas.
- **Eliminações:** sempre que possível, cada lado vem dos livros da própria entidade. Assim, a verificação de que o lançamento soma zero testa de fato a concordância entre as entidades.
- **Mutação do patrimônio:** os outros resultados abrangentes (OCI) são recalculados a partir dos fluxos, e não obtidos pela diferença entre os balanços.
- **Fluxo de caixa:**
  - É montado por entidade, em moeda local. Cada fluxo é convertido pela taxa da data em que ocorreu: a média do ano, ou a taxa à vista para dividendos e aportes.
  - Os fluxos intercompany são eliminados.
  - O efeito cambial sobre o caixa é recalculado por entidade.
  - A perda cambial da BR01 (conta 7200) corresponde à reavaliação do empréstimo em USD e é estornada como item sem efeito caixa.
- **Dívida de longo prazo:** captações e amortizações são apresentadas pela variação líquida de cada entidade, porque os dados não trazem valores brutos.
- **Validações que interrompem o programa** com uma mensagem clara:
  - taxa ausente ou duplicada;
  - conta fora do plano de contas;
  - moeda divergente da moeda funcional;
  - participação inferior a 100%;
  - baixas de imobilizado;
  - alteração do principal de empréstimo intercompany;
  - aporte de capital vindo de fora do grupo.

## Arquivos de respostas

`turn1.md`, `turn2.md` e `turn3.md` contêm, em inglês, a resposta final de cada etapa: o resumo dos resultados, as escolhas feitas e as verificações.

## Modelo de LLM e configuração de esforço

| Item | Valor |
|---|---|
| Ferramenta | Claude Code (CLI) |
| Modelo | **Claude Opus 5.5**, ID `claude-opus-5-5`, selecionado por `"model": "opus"` em `~/.claude/settings.json` |
| Esforço (effort) | **`xhigh`**, definido em `modelSettings.claude-opus-5-5.effortLevel` em `~/.claude/settings.json` e na variável de ambiente `CLAUDE_EFFORT=xhigh` |
| Fast mode | `"fastMode": true` em `~/.claude/settings.json` |

O código, as verificações e esta documentação foram gerados pelo modelo acima durante a sessão do Claude Code, em novembro de 2026.
