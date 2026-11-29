O programa será estruturado para executar a conversão cambial por entidade, sem consolidar os saldos entre empresas nesta etapa.

A implementação considera:

- Saldos devedores e credores conforme os sinais dos arquivos de origem.
- Conversão dos ativos e passivos pelas taxas de fechamento e das contas de resultado pela taxa média.
- Capital social histórico, aportes e dividendos pelas taxas aplicáveis.
- Fechamento do resultado e dos dividendos em lucros acumulados.
- CTA calculado como contrapartida necessária para equilibrar o balanço traduzido.

**Observação:** o script também utilizará os arquivos de movimentação de imobilizado e de transações intercompany para validar os dados e identificar situações que exigem atenção. Esses arquivos não substituem os saldos do balancete como fonte dos valores contábeis.

Baixar o arquivo Python turn1.py

Salve o arquivo no diretório raiz do projeto, ao lado da pasta `data/`, e execute:

```
python turn1.py
```

O programa cria `output/turn1/` e grava os três CSVs solicitados.

**Validação:** o teste de execução confirmou que os balancetes somam zero e que os balanços traduzidos estão equilibrados. Identifiquei uma divergência de sinal na comparação do CTA de abertura das subsidiárias, que precisa ser corrigida antes de considerar os resultados finais validados.