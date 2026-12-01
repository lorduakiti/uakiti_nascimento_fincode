Abaixo está o `turn3.py` completo. Ele contém todo o programa: as etapas 1 e 2 permanecem inalteradas, e a etapa 3 é adicionada. Não pude executá-lo aqui, portanto ele ainda não foi rodado. Verifiquei a lógica manualmente em relação aos dados (veja os principais números após o código).


**Principais números calculados manualmente (não produzidos pela execução do script)**

| Item | Aprox. USD m |
|---|---|
| Net cash from operating activities | 353.50 |
| Net cash used in investing activities | (177.00) |
| Net cash from financing activities | (134.30) |
| Effect of exchange rate changes on cash | 10.78 |
| Net change in cash | 52.98 |
| Cash at beginning / end of year | 332.72 / 385.70 |
| Valor contábil líquido de PP&E do grupo em 2025-12-31 | 1,223.35 |

**Notas de design**
- **Método:** o fluxo de caixa é construído entidade por entidade em moeda local, convertido e depois consolidado. Os fluxos que ocorrem uniformemente são convertidos à taxa média de 2025. Dividendos e aportes de capital são convertidos às respectivas taxas spot.
- **Linhas de capital de giro:** são variações de saldo em moeda local à taxa média, portanto não equivalem à diferença entre os balanços em USD. O restante é o efeito da taxa de câmbio.
- **Efeito da taxa de câmbio sobre caixa:** é calculado de baixo para cima por entidade a partir do caixa de abertura, dos fluxos à taxa média e dos eventos datados. Não é um plug. A conciliação com o caixa do balanço patrimonial é, portanto, um teste real.
- **Empréstimo intercompany:**
  - A perda de remensuração de BR01 sobre o empréstimo em USD permanece no lucro líquido, então a demonstração a adiciona de volta como "Unrealized foreign exchange loss on intercompany loan".
  - Uma verificação confirma que o principal do empréstimo não teve movimentação em 2025.
- **Eliminações no fluxo de caixa:**
  - O lucro líquido é o valor consolidado, portanto a receita de dividendos intragrupo já está excluída.
  - Dividendos intragrupo pagos, o investimento de US01 em BR01 e o aporte de capital de BR01 são excluídos das linhas consolidadas.
  - Verificações confirmam que cada um desses itens zera na soma líquida.
- **Dívida:** captações e amortizações são classificadas a partir da movimentação líquida em moeda local da conta 2500 por entidade (JP01 tomou empréstimo; US01 e DE01 amortizaram).
- **PP&E:**
  - O saldo de abertura é convertido à taxa de fechamento de 2024, e as adições e a depreciação à taxa média.
  - A diferença de conversão é apurada de forma independente, e o saldo de fechamento é a soma das linhas.
  - Os saldos de fechamento são amarrados aos balancetes convertidos e ao PP&E líquido do balanço patrimonial para cada entidade e para o grupo, em ambas as datas.
- **Não incluído:** divulgações suplementares de juros e impostos sobre a renda pagos (ASC 230) não fazem parte dos arquivos solicitados, portanto não são produzidas.
