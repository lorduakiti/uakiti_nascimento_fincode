# Etapa 1: conversão dos balancetes das entidades para USD (`turn1.py`)

Escrevi `turn1.py` na raiz do projeto e o executei com `python turn1.py`. Todas as 60 verificações passaram, e os três arquivos de saída estão em `output/turn1/`.

**Resultados (USD)**

| Entidade | Lucro líquido 2025 | CTA em 2024-12-31 | CTA em 2025-12-31 |
|---|---|---|---|
| US01 | 183,640,000.00 | 0.00 | 0.00 |
| UK01 | 34,125,000.00 | −25,000,000.00 | −6,430,000.00 |
| DE01 | 22,946,000.00 | −22,160,000.00 | −388,400.00 |
| FR01 | 20,625,000.00 | −14,480,000.00 | 3,205,000.00 |
| BR01 | 9,525,120.00 | −41,000,000.00 | −44,000,632.70 |
| JP01 | 12,240,900.00 | −42,240,000.00 | −40,285,400.00 |

O CTA de 2024-12-31 que calculo corresponde ao CTA reportado do ano anterior para cada entidade. Também recalculei manualmente o CTA de fechamento para UK01, DE01, BR01 e US01, e os valores do programa conferem.

**Como funciona a conversão**
- **Taxas:** cada conta recebe sua taxa por tipo. Ativos e passivos (incluindo a conta retificadora 1510) usam a taxa de fechamento, as contas de resultado usam a taxa média, e as contas 3000, 3100 e 3150 usam taxas históricas conforme especificado.
- **CTA:** é o negativo da soma do balancete convertido. Isso equivale ao valor que faz o patrimônio líquido convertido ser igual aos ativos líquidos convertidos.
- **Balanço patrimonial de 2025-12-31:** é apresentado após o encerramento. Os lucros acumulados correspondem à conta 3100 mais a conta 3150 mais todas as contas de resultado.
- **Datas:** as datas de abertura e fechamento vêm dos estágios do balancete (pós-encerramento e pré-encerramento), e o início do período da taxa média é derivado delas. Nenhuma data, saldo ou taxa está fixo no código.

**Verificações em `checks.csv`**
- **As três que você solicitou:**
  - cada balancete soma zero;
  - cada balanço patrimonial fecha em ambas as datas;
  - o CTA de abertura calculado é igual ao CTA reportado.
- **As que adicionei:**
  - capital social em moeda local = saldo de abertura + aportes;
  - a conta 3150 concorda com os eventos de dividendos;
  - a conta 3100 no balancete pré-encerramento é igual ao saldo de fechamento de 2024;
  - lucros acumulados em USD = abertura + lucro líquido − dividendos;
  - o CTA de fechamento concorda com um recálculo separado a partir dos dados em moeda local: ativos líquidos de abertura × variação da taxa de fechamento, mais lucro líquido × (fechamento − média), mais aportes e dividendos × (fechamento − spot).

A verificação do balanço patrimonial passa automaticamente, porque o CTA é calculado como o valor de equilíbrio. O recálculo do CTA é a verificação que detectaria uma taxa errada no patrimônio líquido, dividendos ou aportes.

**Comportamento importante a saber**
- **O programa interrompe a execução com uma mensagem explícita em vez de produzir números** caso ocorra qualquer um destes casos:
  - uma taxa estiver ausente ou aparecer duplicada;
  - uma conta do balancete não estiver no plano de contas;
  - um balancete ou evento de patrimônio líquido não estiver na moeda funcional da entidade;
  - uma conta de balanço não tiver linha associada;
  - o balancete pós-encerramento contiver contas de resultado.
- **Arredondamento:** os valores são mantidos com precisão total para o cálculo e gravados com exatamente 2 casas decimais. Por exemplo, o caixa de 2025 da BR01 de 25,255,737.3046875 é gravado como 25,255,737.30. As tabelas no terminal mostram separadores de milhar; os arquivos CSV não.
- **Linhas zeradas:** a demonstração de resultado possui todas as contas de resultado do plano de contas para cada entidade, com 0.00 onde uma entidade não tem saldo. O balanço patrimonial igualmente possui todas as 17 linhas. Isso mantém o layout idêntico entre entidades para as etapas de consolidação.

Executei em Python 3.15 com pandas 3.1 e numpy 2.5. Ele utiliza apenas recursos disponíveis no Python 3.13.
