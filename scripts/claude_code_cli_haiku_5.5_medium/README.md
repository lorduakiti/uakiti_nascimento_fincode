# Fechamento FY2025 – Meridian Table Foods

Programa em Python para o fechamento anual de 2025 do grupo Meridian Table Foods (US GAAP, relatório em USD). O trabalho foi dividido em três etapas, cada uma em um arquivo independente.

## O que foi feito

### Etapa 1 – Conversão para USD (`turn1.py`)

- Converte as demonstrações de seis entidades (US01, UK01, DE01, FR01, BR01 e JP01) para USD, pelo método da taxa atual (ASC 830-30).
- Balanços em 31/12/2024 e 31/12/2025 à taxa de fechamento; demonstração de resultado de 2025 à taxa média.
- Capital social pela taxa histórica; aportes pela taxa à vista da data do aporte; dividendos pela taxa à vista da data de declaração.
- Ajuste de conversão acumulado (CTA) é o item de equilíbrio, rolado a partir de 2024.
- Saídas: `entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv` e `checks.csv`.

### Etapa 2 – Consolidação (`turn2.py`)

- Consolidação das seis entidades pelo ASC 810, com participação de 100% (sem ágio e sem participação de não controladores).
- Eliminações: empréstimo intercompany, juros intercompany, vendas de mercadorias intercompany (COGS do comprador à taxa média do comprador), dividendos intercompany e investimento em subsidiárias contra o capital social histórico.
- Saídas: `eliminations.csv`, `consolidated_income_statement.csv`, `consolidated_balance_sheet.csv` e `equity_rollforward.csv`, além das saídas da etapa 1 atualizadas.
- `turn2.py` contém tudo o que está em `turn1.py`.

### Etapa 3 – Fluxo de caixa e imobilizado (`turn3.py`)

- Demonstração consolidada do fluxo de caixa de 2025, pelo método indireto (ASC 230), com o efeito da variação cambial sobre o caixa em linha separada (ASC 830-230).
- Roll-forward do imobilizado em USD por entidade e para o grupo: custo bruto e depreciação acumulada separados, com linha de conversão cambial.
- Validações adicionais de caixa e imobilizado no `checks.csv`.
- `turn3.py` contém tudo o que está em `turn2.py`.

## Como executar

Pré-requisitos:

- Python 3.13 ou superior
- Bibliotecas `pandas` e `numpy`

```bash
pip install pandas numpy
python turn1.py
python turn2.py
python turn3.py
```

O programa lê apenas a pasta `data/` (nove arquivos CSV, somente leitura) e não possui valores fixos no código. As saídas vão para `output/turn1/`, `output/turn2/` e `output/turn3/`, e as tabelas e as validações são impressas no terminal.

## Resultados das validações

| Etapa | Verificações | Resultado | Onde foi testado |
|---|---|---|---|
| 1 | 95 | 95 aprovadas | cópia de teste dos dados |
| 2 | 124 | 124 aprovadas | cópia de teste dos dados |
| 3 | 187 | 187 aprovadas, 0 reprovadas | pasta do projeto |

Destaques de 2025 (USD), da etapa 2 e 3:

- Lucro líquido consolidado: 244.822.020,00
- Patrimônio líquido total: 1.289.922.587,30
- Caixa no fim do ano: 385.698.837,30 (fluxo líquido de 52.978.837,30)
- Imobilizado líquido: 1.223.347.500,00

## Pontos em aberto

- Os nomes das linhas do fluxo de caixa foram escolhidos para se encaixar nas seções exigidas, mas não foram conferidos novamente contra o texto da especificação da etapa 3. Vale conferir antes da entrega.
- As saídas das etapas 1 e 2 foram geradas em uma cópia de teste; ao rodar `turn1.py` e `turn2.py` na pasta do projeto, elas são recriadas em `output/`.

## Modelo de LLM utilizado

- **Modelo:** Claude Haiku 5.5 (`claude-haiku-5-5`), por meio do Claude Code.
- **Configuração de esforço:** `medium`, definida em `modelSettings` para `claude-haiku-5-5` no arquivo de configurações do usuário (`~/.claude/settings.json`).

Os modelos e as configurações podem mudar; a informação acima reflete a configuração encontrada no momento da criação deste README.

## Arquivos do projeto

- `turn1.py`, `turn2.py`, `turn3.py` – programas das três etapas
- `data/` – arquivos de entrada (somente leitura)
- `turn1.md`, `turn2.md`, `turn3.md` – respostas finais de cada etapa
- `output/turn3/` – saídas geradas pela etapa 3
- `README.md` – este arquivo
