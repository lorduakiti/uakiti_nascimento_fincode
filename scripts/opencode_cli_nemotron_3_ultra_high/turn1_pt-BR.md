# Turno 1: Conversão por Entidade para USD (ASC 830-30)

## Objetivo
Converter os balancetes de cada entidade para USD utilizando o método da taxa corrente para o encerramento do exercício FY2025.

## Entidades
| Entidade | País | Moeda Funcional | Participação |
|----------|------|-----------------|--------------|
| US01 | Estados Unidos | USD | Controladora |
| UK01 | Reino Unido | GBP | 100% |
| DE01 | Alemanha | EUR | 100% |
| FR01 | França | EUR | 100% |
| BR01 | Brasil | BRL | 100% |
| JP01 | Japão | JPY | 100% |

## Método de Conversão (Método da Taxa Corrente)
- **Ativos e Passivos**: Taxa de fechamento na data do balanço patrimonial
- **Demonstração do Resultado**: Taxa média de 2025
- **Capital Social**: USD histórico de `data_opening_translated_equity.csv`; aportes de 2025 à taxa spot
- **Dividendos**: Taxa spot na data de declaração
- **Lucros Acumulados**: RE de abertura (histórico) + Lucro líquido (USD) - Dividendos (USD)
- **CTA**: Ajuste (plug) para fazer patrimônio líquido convertido = ativos líquidos convertidos

## Taxas FX Utilizadas
| Moeda | Fechamento 2024-12-31 | Fechamento 2025-12-31 | Média 2025 | Spot (Datas dos Eventos) |
|-------|-----------------------|-----------------------|------------|--------------------------|
| GBP | 1.25 | 1.34 | 1.30 | 1.37 (Jun 30) |
| EUR | 1.04 | 1.16 | 1.10 | — |
| BRL | 0.16 | 0.15625 | 0.16384 | 0.17 (Jun 30) |
| JPY | 0.0064 | 0.0065 | 0.0067 | 0.0068 (Sep 30) |

## Arquivos de Saída
- `entity_balance_sheet_usd.csv` — 204 linhas (6 entidades × 2 datas × 17 itens de linha)
- `entity_income_statement_usd.csv` — 72 linhas (6 entidades × 12 linhas de DRE)
- `checks.csv` — 36 verificações de validação

## Principais Resultados

### Lucro Líquido de 2025 (USD)
| Entidade | Net Income |
|----------|------------|
| US01 | $183,640,000 |
| UK01 | $34,125,000 |
| DE01 | $22,946,000 |
| FR01 | $20,625,000 |
| BR01 | $9,525,120 |
| JP01 | $12,240,900 |

### CTA em 2025-12-31 (Ajuste de Conversão)
| Entidade | CTA |
|----------|-----|
| US01 | -$207,280,000 (débito/perda) |
| UK01 | -$7,020,000 |
| DE01 | -$45,503,600 |
| FR01 | -$44,455,000 |
| BR01 | +$4,550,393 |
| JP01 | +$37,563,600 |

### Verificações de Validação (Todas PASS)
1. ✅ Todos os 12 balancetes somam zero (em moeda local)
2. ✅ Todos os 12 balanços patrimoniais convertidos fecham (Ativo = Passivo + Patrimônio Líquido)
3. ✅ O CTA de 2024-12-31 confere com `data_opening_translated_equity.csv` para todas as 6 entidades
4. ✅ Todas as 6 demonstrações do resultado fecham para o Net Income reportado

## Notas
- US01 é a controladora em USD, portanto não necessita de conversão (taxa = 1.0)
- As contas de patrimônio líquido usam taxas históricas em USD do patrimônio líquido reportado no ano anterior
- O CTA é calculado como o ajuste (plug): CTA = -Assets - Liabilities - Share Capital - Retained Earnings (usando a convenção de sinal do balancete)
- Formato de apresentação: ativos, passivos e patrimônio líquido exibidos como números positivos; o CTA mantém o sinal (débito/perda = negativo)
