Baixar turn1.py

O programa implementa:

- Conversão pela taxa corrente segundo ASC 830-30.
- Taxas de fechamento para ativos e passivos.
- Taxas médias para contas da demonstração de resultado.
- Capital social histórico e aportes à taxa spot.
- Dividendos à taxa spot.
- Fechamento de lucros acumulados e cálculo de CTA.
- Balanços patrimoniais convertidos de 2024 e 2025.
- Demonstrações de resultado convertidas de 2025.
- Verificações de validação do balancete, do balanço patrimonial e do CTA de abertura.

**Diretório de saída:** `output/turn1/`

O script teve a sintaxe verificada e foi testado usando uma base de teste temporária.

**Limitação de execução:** Três arquivos de origem obrigatórios não foram incluídos nos envios:

1. `data/data_entities.csv`
2. `data/data_fx_rates.csv`
3. `data/data_equity_events.csv`

Coloque esses arquivos ao lado dos demais CSVs na pasta `data/` do seu projeto antes de executar:

```
python turn1.py
```

O programa gerará então as três saídas CSV solicitadas usando os dados de origem reais.
