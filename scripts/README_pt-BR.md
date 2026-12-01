# Meridian Table Foods – Fechamento de exercício (FY) em fórmulas do Excel:
Etapa 3, demonstração de fluxo de caixa e movimentação do imobilizado (PP&E) (normas ASC 230, ASC 830-230)
> Gerado pelos scripts em `scripts/build_excel_workbooks.py` a partir dos prompts de cada etapa, localizados em `benchmark/prompts/`.


## O que o arquivo faz
A Etapa 1 converte os balancetes de cada entidade para USD (norma ASC 830-30, método da taxa de câmbio corrente): balanços patrimoniais (nas datas de referência) e demonstração de resultados do exercício (DRE), utilizando o ajuste de conversão (CTA) como elemento de equilíbrio.  

A Etapa 2 realiza a consolidação das seis entidades (norma ASC 810), aplicando as cinco eliminações especificadas no prompt: demonstração de resultados consolidada, balanços patrimoniais consolidados e movimentação do patrimônio líquido.  

A Etapa 3 adiciona a demonstração de fluxo de caixa consolidada (método indireto, normas ASC 230 e ASC 830-230, com o efeito cambial sobre o caixa apresentado em uma linha específica) e a movimentação do imobilizado (PP&E) em USD, por entidade e para o grupo consolidado.  


## Como atualizar
1. Mantenha a pasta `data` no mesmo nível da pasta `scripts` (../data/), ou especifique outro caminho na célula `B7` da aba `config` (certificando-se de que termine com uma barra invertida `\`).  
2. Vá em **Dados > Atualizar Tudo** (Data > Refresh All). O Power Query recarregará os nove arquivos `data_*.csv`; todos os demais valores são calculados automaticamente por meio de fórmulas nas planilhas.  
3. Verifique a aba `checks` (validações): cada item é marcado como "PASS" (aprovado) quando o valor absoluto da diferença é menor ou igual à tolerância definida na aba `config`.  
  
  
## Estrutura do arquivo
**config:** contém o caminho da pasta de dados, as datas de referência dos balanços (extraídas dos balancetes), a tolerância e o mapeamento de contas.
**data_*:** cada arquivo CSV corresponde a uma tabela no Power Query. As colunas adicionadas após as colunas originais do CSV (identificadas por um cabeçalho em verde-claro) contêm fórmulas de planilha, incluindo taxas de câmbio (pontuais e médias) e valores em USD referentes a eventos e transações entre empresas do grupo (intercompany).  
**1_ a 6_:** contêm taxas de câmbio, balancetes locais, demonstrações de resultados, patrimônio líquido, balanços patrimoniais e a conciliação do ajuste de conversão (CTA).  
**7 a 10:** Eliminações, planilhas de consolidação da demonstração do resultado e do balanço patrimonial, projeção do patrimônio líquido.  
**11 a 13:** Fluxos de caixa por entidade com o efeito cambial sobre o caixa, demonstração consolidada dos fluxos de caixa, projeção do ativo imobilizado.  
**Verificações:** Cada controle com valores esperados, reais, diferença e APROVADO/REPROVADO.  
**Resultado:** As demonstrações deste relatório são apresentadas no formato correto.  


## Convenções
**Entradas:** Balancetes, patrimônio líquido inicial e o razão auxiliar do ativo imobilizado são débitos positivos e créditos negativos; eventos e arquivos entre companhias apresentam valores positivos.  
**Demonstrações:** Ativos, passivos e patrimônio líquido positivos; débito (perda) no ativo imobilizado negativo; receitas e ganhos positivos, despesas e perdas negativas; entradas de caixa positivas.  
**Taxas de câmbio em USD por unidade monetária:** Valor na moeda local x taxa = USD.  