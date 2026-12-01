Abaixo está o `turn1.py` completo. Não pude executá-lo nesta conversa, portanto ele ainda não foi rodado. Verifiquei a lógica manualmente: todos os seis balancetes de 2025 que somei (UK01, DE01, BR01, JP01 e o CTA de 2024 de UK01) fecham. O CTA de 2025 de UK01 resultante da conversão (−6.43m) também concorda com um roll-forward independente.


**Notas de design**
- **Datas** são derivadas do balancete (mais antiga = abertura, mais recente = fechamento), não fixadas no código.
- **Lucros acumulados e CTA:** os lucros acumulados de 2025 equivalem ao saldo de abertura em USD mais o lucro líquido convertido menos os dividendos. Os dividendos são convertidos à taxa spot da data do evento. O CTA é o valor de equilíbrio, apresentado como débito (perda) quando negativo.
- **Tabelas de mapeamento:** o mapeamento de contas para linhas (por ex., PP&E líquido = 1500 + 1510) é configuração estrutural, não dado de entrada.
- **Verificações além do mínimo solicitado:**
  - CTA de 2025 contra um roll-forward independente.
  - CTA zero para entidades com moeda funcional USD.
  - Arquivos de eventos contra as contas 3150 e 3000 do balancete.
  - Sub-razão de PP&E contra o balancete.
  - Saldos de empréstimo intercompany contra ambos os balanços convertidos.
  - Moeda do balancete contra a moeda funcional.
- **Verificação de equilíbrio do balanço:** como o CTA é um plug, "o balanço fecha" é verdadeiro por construção. Os testes reais são a conciliação do CTA de 2024 e o roll-forward.
- **Precisão da saída:** os CSVs são gravados com 6 casas decimais, com os zeros negativos removidos.
