# Checklist consolidado — Erros a evitar no fechamento e consolidação multinacional

Nov 28, 2026 · @Uakiti Pires do Nascimento

## Como ler

Os dois anexos somam 65 itens; fundidos os 8 equivalentes, restam 57 erros distintos, mais 4 acréscimos sinalizados — 61 itens em 8 etapas, na ordem do fechamento.

- **A** — anexo de 5 blocos e 20 itens (IS, RF, CFS, FX, IC). Ex.: A-FX3 = bloco FX, item 3.
- **B** — anexo de 7 blocos e 45 itens. Ex.: B21 = item 21.
- **+** — acréscimo do especialista, ausente nos dois anexos.
- Itens fundidos trazem as duas origens (ex.: B27 + A-IC3). Ressalvas técnicas ficam nas Notas técnicas, citadas como "nota n".

**Princípio de sequência:** tudo o que é mensurado — ajustes de GAAP, DFC e roll-forwards — é feito na moeda funcional de cada entidade e só depois convertido. Por isso a padronização (B24–B25) vem antes da conversão, ao contrário da ordem do anexo B (nota 1).

**Normas de referência** aparecem em cada etapa: primeiro a brasileira (CPC), depois IFRS e US GAAP.

## Etapa 1 — Apuração local da DRE (moeda funcional)

Cada entidade fecha sua DRE local por competência antes de qualquer ajuste de grupo; um erro aqui distorce lucro, margens e EBITDA e contamina todas as etapas seguintes.

Normas: CPC 47, CPC 25, CPC 16 (R1), CPC 27, CPC 01 (R1), CPC 32 · IFRS 15, IAS 37, IAS 2, IAS 16, IAS 36, IAS 12 · ASC 606, 450, 330, 360, 740.

| Nº | Tema | Erro a evitar | Origem |
| --- | --- | --- | --- |
| 1 | Competência | Reconhecer receitas e despesas fora do período em que são realizadas ou incorridas. | B1 |
| 2 | Reconhecimento de receita | Usar a emissão da nota fiscal ou o recebimento como único critério, em vez da satisfação das obrigações de desempenho. | B2 |
| 3 | Provisões | Deixar de provisionar férias, bônus, comissões, serviços recebidos e outras obrigações. | B3 |
| 4 | Custos e estoques | Não reconhecer corretamente CMV, perdas, obsolescência e ajustes de estoque. | B4 |
| 5 | CAPEX × OPEX | Classificar investimentos como despesas operacionais, ou o inverso. | B5 |
| 6 | Depreciação e impairment | Usar vidas úteis inadequadas ou deixar de reconhecer perdas por recuperabilidade. | B6 |
| 7 | Tributos | Calcular incorretamente tributos correntes, diferidos e suas provisões. | B7 |

## Etapa 2 — Padronização ao GAAP e ao plano de contas do grupo (moeda funcional)

Cada entidade é ajustada às políticas e ao plano de contas da controladora antes da conversão, para que os ajustes sejam medidos na moeda em que os fatos ocorreram (nota 1).

Normas: CPC 36 (R3), CPC 26 (R1) / CPC 51 a partir de 2027, CPC 16 (R1), CPC 15 (R1) · IFRS 10 (B87), IAS 1 / IFRS 18, IAS 2, IFRS 3 · ASC 810, 330, 350.

| Nº | Tema | Erro a evitar | Origem |
| --- | --- | --- | --- |
| 8 | Plano de contas | Consolidar com classificações contábeis incompatíveis entre matriz e subsidiárias. | B24 |
| 9 | Políticas contábeis | Consolidar entidades com critérios de reconhecimento e mensuração diferentes sem os ajustes de uniformização. | B25 |
| 10 | Formato da DRE | Deixar de harmonizar DREs por natureza (comuns na França e na Alemanha) ao formato de apresentação do grupo, quando este for por função (nota 7). | A-IS1 |
| 11 | Estoques LIFO | Esquecer de reverter a reserva LIFO de subsidiárias sob US GAAP quando a controladora reporta em IFRS, que proíbe o LIFO. | A-IS3 |
| 12 | Itens extraordinários | Manter itens extraordinários do GAAP local (ex.: J-GAAP) sem reclassificá-los para as linhas do grupo (IFRS e US GAAP não admitem essa categoria) e sem estorná-los do resultado operacional na preparação da DFC (nota 7). | A-IS4 |
| 13 | Ágio (goodwill) | Amortizar ágio em modelos IFRS ou US GAAP de companhias abertas, ou deixar de amortizá-lo em modelos J-GAAP e HGB; companhias fechadas sob US GAAP podem optar por amortizar (nota 3). | A-RF3 |

## Etapa 3 — Integração das três demonstrações (moeda funcional)

DRE, balanço e DFC precisam fechar entre si ainda na moeda funcional; o risco central são demonstrações corretas isoladamente, mas incompatíveis entre si.

Normas: CPC 03 (R2) · IAS 7 · ASC 230.

| Nº | Tema | Erro a evitar | Origem |
| --- | --- | --- | --- |
| 14 | Integração contábil | Não conectar lucro, PL, caixa, imobilizado, dívida e capital de giro entre as demonstrações, nem alimentar D&A e ganhos/perdas não caixa por um bloco único usado por DRE, roll-forwards e DFC. | B8 + A-CFS3 |
| 15 | D&A em duplicidade | Subtrair D&A duas vezes em DREs por função, em que o valor já está embutido no CPV ou nas despesas gerais, de vendas e administrativas. | A-IS2 |
| 16 | Lucro × caixa | Tratar o lucro líquido como geração de caixa, ignorando receitas e despesas sem efeito financeiro. | B9 |
| 17 | Capital de giro | Omitir variações de clientes, fornecedores e estoques, ou inverter sinais: aumento de ativo operacional é saída de caixa; aumento de passivo operacional é entrada. | B10 + A-CFS2 |
| 18 | DFC na moeda funcional | Calcular a DFC pela variação do balanço já convertido, misturando efeito cambial fictício ao caixa real. | A-CFS1 |
| 19 | Dívidas | Lançar amortização de principal como despesa na DRE, em vez de movimento de financiamento. | B11 |
| 20 | Conciliação patrimonial | Aceitar divergências entre ativo, passivo e PL sem identificar a origem. | B12 |

## Etapa 4 — Roll-forwards (projeções em cascata)

Cada saldo deve se explicar como saldo inicial + movimentos = saldo final, e o saldo final de um período é o inicial do seguinte.

Normas: CPC 06 (R2), CPC 27, CPC 04 (R1) · IFRS 16, IAS 16, IAS 38 · ASC 842, 360, 350.

| Nº | Tema | Erro a evitar | Origem |
| --- | --- | --- | --- |
| 21 | Saldo inicial | Usar saldo inicial diferente do fechamento contábil do período anterior. | B13 |
| 22 | Movimentações | Omitir CAPEX, depreciação, baixas, novos empréstimos, amortizações ou dividendos. | B14 |
| 23 | Duplicidade | Contabilizar de novo movimentos já incorporados aos saldos anteriores. | B15 |
| 24 | Arrendamentos | Não criar roll-forwards separados para ativo de direito de uso e passivo de arrendamento sob IFRS 16, CPC 06, ASC 842 (US GAAP, inclusive arrendamentos operacionais) e novo UK GAAP (FRS 102, desde 2026) (nota 2). | A-RF2 |
| 25 | Juros e circularidade | Calcular juros de dívida e de caixa sobre saldo médio sem chave de proteção (circuit breaker) contra circularidade. | A-RF4 |
| 26 | Consistência das projeções | Projetar saldos sem premissas coerentes ou relações matemáticas verificáveis. | B16 |
| 27 | Conta de ajuste | Usar contas de ajuste, sobretudo caixa, apenas para forçar o equilíbrio do balanço. | B17 |

## Etapa 5 — Conversão cambial para a moeda de apresentação

A conversão aplica taxa de fechamento a ativos e passivos, taxa da transação (ou média representativa) a DRE e DFC e taxa histórica ao PL; a diferença vai para o CTA, em ORA, nunca para o resultado.

Normas: CPC 02 (R2), CPC 42 · IAS 21, IAS 29 · ASC 830.

| Nº | Tema | Erro a evitar | Origem |
| --- | --- | --- | --- |
| 28 | Moeda funcional | Confundir a moeda funcional da subsidiária com a moeda local ou com a moeda de apresentação da matriz. | B18 |
| 29 | Taxas por conta | Aplicar a taxa de fechamento a todas as contas da DRE e do balanço. | B19 |
| 30 | Taxa média | Usar médias que não representem as taxas das transações do período (ex.: média simples em período de forte volatilidade). | B20 |
| 31 | PL histórico | Converter capital social e PL histórico pela taxa de fechamento: a taxa histórica é exigida no US GAAP e é a prática dominante em IFRS, onde a escolha deve ser política documentada e consistente (nota 4). | A-FX3 |
| 32 | Transação × conversão | Confundir variação cambial de transação (itens monetários em moeda estrangeira, no resultado) com diferença de conversão (operação no exterior, em ORA), lançando esta no resultado operacional. | A-FX2 + B22 |
| 33 | Classificação da variação cambial | Classificar incorretamente ganhos e perdas cambiais de dívidas e recebíveis monetários. | B21 |
| 34 | Roll-forwards convertidos | Omitir a linha de efeito cambial nos roll-forwards convertidos, de modo que saldo inicial + movimentos não iguala o saldo final. | A-RF1 |
| 35 | Governança das taxas | Usar taxas inconsistentes entre subsidiárias, períodos, sistemas ou bases de dados. | B23 |
| 36 | Depuração em camadas | Depurar erros cambiais e contábeis locais ao mesmo tempo, sem antes validar o balanço com taxa de câmbio constante. | A-FX4 |
| 37 | Hiperinflação | Converter operação em economia hiperinflacionária pela regra geral: sob IAS 21/CPC 02, primeiro reexpressa-se (IAS 29/CPC 42) e depois converte-se tudo pela taxa de fechamento; sob US GAAP, remensura-se como se a moeda funcional fosse a de reporte (ASC 830). | + |
| 38 | Ágio e mais-valias de controlada estrangeira | Manter na taxa histórica o ágio e os ajustes a valor justo da aquisição: são ativos da operação no exterior e convertem-se pela taxa de fechamento (IAS 21.47; ASC 830). | + |

## Etapa 6 — Consolidação e eliminações intercompany

Somar balancetes convertidos não é consolidar: o grupo deve aparecer como uma única entidade econômica, com as operações internas anuladas em partidas dobradas.

Normas: CPC 36 (R3), CPC 15 (R1), CPC 32, CPC 45 · IFRS 10, IFRS 3, IAS 12, IFRS 12 · ASC 810, 740.

| Nº | Tema | Erro a evitar | Origem |
| --- | --- | --- | --- |
| 39 | Perímetro de consolidação | Incluir ou excluir empresas sem avaliar controle, participação societária e não controladores. | B26 |
| 40 | Datas-base | Consolidar controladas com data-base diferente da controladora sem demonstrações adicionais ou ajustes; a defasagem máxima admitida é de três meses (IFRS 10.B92–B93). | + |
| 41 | Saldos intercompany | Deixar sem conciliação e eliminação contas a receber e a pagar, empréstimos e juros entre empresas do grupo, sobretudo entre países diferentes. | B27 + A-IC3 |
| 42 | Transações intercompany | Manter receitas e custos de vendas internas como se fossem com terceiros, inflando o faturamento consolidado. | B28 + A-IC1 |
| 43 | Lucro não realizado | Não eliminar margens em estoques ou ativos ainda não vendidos a terceiros, ou eliminá-las sem o efeito tributário: em IFRS, diferido pela alíquota do comprador; em US GAAP, para estoques, diferimento do imposto pago pelo vendedor (nota 5). | B29 + A-IC2 |
| 44 | Eliminação do investimento | Não eliminar o investimento da controladora contra o PL correspondente das controladas. | B30 |
| 45 | Câmbio intercompany | Presumir que eliminar saldos recíprocos elimina seus efeitos cambiais: a variação de itens monetários intragrupo permanece no resultado consolidado, salvo se integrar investimento líquido (item 52). | B31 |
| 46 | Aportes e dividendos | Não conciliar aportes, distribuições e lucros acumulados das controladas. | B32 |
| 47 | Não controladores | Não segregar o lucro líquido e o PL atribuíveis aos acionistas não controladores. | A-IC4 |

## Etapa 7 — CTA e patrimônio líquido consolidado

O CTA deve ser apurado analiticamente e conciliado; usado como resíduo, ele esconde erros de fórmula e de taxa.

Normas: CPC 02 (R2) · IAS 21 (par. 32, 39, 41, 48) · ASC 830-30.

| Nº | Tema | Erro a evitar | Origem |
| --- | --- | --- | --- |
| 48 | Apuração do CTA | Usar o CTA como "tapa-buraco" para zerar o balanço, calculando-o por resíduo e sem considerar as movimentações do PL. | B33 + A-FX1 |
| 49 | Reserva de conversão | Registrar diferenças de conversão em contas inadequadas do PL, fora do ajuste acumulado de conversão em ORA. | B34 |
| 50 | Conciliação do PL | Não conciliar PL inicial, lucro convertido, aportes, dividendos, CTA e PL final. | B35 |
| 51 | CTA dos não controladores | Atribuir todo o CTA à controladora: a parcela dos não controladores é alocada a eles (IAS 21.41). | + |
| 52 | Investimento líquido no exterior | Classificar incorretamente a variação cambial de itens monetários que integram investimento líquido no exterior; no consolidado, ela vai para ORA (IAS 21.32). | B36 |
| 53 | Alienação de controlada | Não reclassificar o CTA acumulado para o resultado na alienação ou perda de controle da operação no exterior (IAS 21.48). | B37 |

## Etapa 8 — Validação, fechamento e publicação

A etapa final confirma que os números publicados fecham entre si, têm comparativos e deixam trilha para a auditoria.

Normas: CPC 21 (R1), CPC 23, CPC 25, Res. CVM 156/2022 (até 2026) e CPC 51 (a partir de 2027) · IAS 34, IAS 8, IAS 37, IFRS 18 · ASC 270, Regulation G (SEC).

| Nº | Tema | Erro a evitar | Origem |
| --- | --- | --- | --- |
| 54 | Fechamento trimestral | Apresentar só o trimestre corrente, sem o acumulado do exercício e seus comparativos. | B38 |
| 55 | Fechamento anual | Somar quatro DREs trimestrais sem revisar estimativas e ajustes de encerramento. | B39 |
| 56 | Provisões de encerramento | Não revisar obrigações trabalhistas, fiscais, judiciais e demais estimativas anuais. | B40 |
| 57 | Conciliação de caixa | Não conciliar o caixa final da DFC com o caixa do balanço convertido, omitindo a linha "efeito da variação cambial sobre o caixa". | B41 + A-CFS4 |
| 58 | Análise horizontal | Não investigar variações relevantes entre períodos, exercícios ou subsidiárias. | B42 |
| 59 | Análise vertical | Não avaliar a representatividade de custos e despesas sobre a receita líquida. | B43 |
| 60 | Indicadores gerenciais | Divulgar EBITDA e outros indicadores ajustados sem critério consistente e sem conciliação com as demonstrações contábeis, hoje pela Res. CVM 156 e, a partir de 2027, como medidas de desempenho definidas pela administração (CPC 51) (nota 6). | B44 |
| 61 | Rastreabilidade | Não manter histórico de premissas, taxas, lançamentos de ajuste, eliminações e responsáveis pelo fechamento. | B45 |

## Notas técnicas

Sete pontos dos anexos pedem correção ou ressalva; a correção já está no texto de cada item citado, e a nota traz o fundamento.

1. **Sequência (itens 8–13).** O anexo B põe a padronização (bloco 5) depois da conversão (bloco 4). Os ajustes de mensuração ao GAAP do grupo são feitos na moeda funcional, antes de converter, porque as políticas uniformes (IFRS 10.B87; CPC 36) se aplicam às demonstrações que depois são convertidas. O mapeamento de contas pode ocorrer em qualquer ponto; os ajustes de mensuração, não.
2. **Arrendamentos (item 24).** O anexo A omite o US GAAP: sob ASC 842, arrendamentos operacionais e financeiros também geram direito de uso e passivo no balanço; muda o padrão da despesa (linear única nos operacionais). No novo UK GAAP, o modelo no balanço vale para períodos iniciados a partir de 1/1/2026, com isenções para curto prazo e baixo valor ([FRC](https://media.frc.org.uk/documents/FRS_102_updates_explainer_June_2026.pdf)).
3. **Ágio (item 13).** Sob US GAAP, a vedação à amortização vale para companhias abertas; empresas de capital fechado podem optar por amortizar o ágio em até 10 anos (alternativa do ASU 2014-02).
4. **PL histórico (item 31).** A IAS 21 não fixa a taxa para o PL. Manter capital e reservas na taxa histórica é a prática dominante e a regra do US GAAP (ASC 830); sob IFRS/CPC 02, é escolha de política a aplicar de forma consistente.
5. **Efeito tributário do lucro não realizado (item 43).** Sob IAS 12/CPC 32, reconhece-se tributo diferido sobre a diferença temporária, em regra pela alíquota do comprador. Sob US GAAP, para estoques, o imposto pago pelo vendedor é diferido e é vedado reconhecer diferido no comprador (ASC 740-10-25-3(e) e 810-10-45-8, exceção mantida pelo ASU 2016-16) ([Deloitte](https://dart.deloitte.com/USDART/home/codification/expenses/asc740-10/deloitte-s-roadmap-income-taxes/appendix-e-differences-between-us-gaap/e-6-tax-consequences-intra-entity)). O "ativo fiscal diferido do imposto já pago" do anexo A descreve a lógica US GAAP.
6. **EBITDA e CPC 51 (item 60).** Hoje, a [Res. CVM 156/2022](https://conteudo.cvm.gov.br/cvm_institucional/export/sites/cvm/legislacao/resolucoes/anexos/100/resol156.pdf) exige conciliar o LAJIDA com as demonstrações. A [Res. CVM 237](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol237.pdf) aprova o CPC 51 (IFRS 18) para exercícios iniciados a partir de 1/1/2027 e revoga a 156 nessa data. Indicadores ajustados que se enquadrem passam a ser medidas de desempenho definidas pela administração, conciliadas em nota; como 2026 será o comparativo reapresentado, o fechamento de 2026 já deve prever essa reclassificação.
7. **Formato da DRE e itens extraordinários (itens 10 e 12).** A IFRS não obriga o formato por função: o grupo escolhe natureza, função ou misto, e quem usa função divulga em nota valores por natureza, como depreciação e benefícios a empregados (IAS 1; IFRS 18). O erro é não harmonizar ao formato do grupo. Itens extraordinários são vedados na IFRS e foram eliminados do US GAAP (ASU 2015-01).

## Resumo do fluxo

&#91;embedded content: fluxo de fechamento · 8 etapas em 2 zonas de moeda\]

A fronteira é a conversão: as etapas 1 a 4 rodam em cada entidade, na moeda funcional; as etapas 6 a 8 rodam no grupo, já na moeda de apresentação.

## Fontes

- [Resolução CVM 237 — aprova o CPC 51 (IFRS 18)](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol237.pdf)
- [Resolução CVM 156/2022 — LAJIDA e LAJIR](https://conteudo.cvm.gov.br/cvm_institucional/export/sites/cvm/legislacao/resolucoes/anexos/100/resol156.pdf)
- [Contábeis — IFRS 18/CPC 51 e o comparativo de 2026](https://www.contabeis.com.br/artigos/77236/ifrs-18-como-ela-redefine-as-demonstracoes-financeiras/)
- [Deloitte DART — E.6 Tax Consequences of Intra-Entity Inventory Sales](https://dart.deloitte.com/USDART/home/codification/expenses/asc740-10/deloitte-s-roadmap-income-taxes/appendix-e-differences-between-us-gaap/e-6-tax-consequences-intra-entity)
- [FRC — FRS 102 Explainer, Periodic Review 2024 (jun. 2026)](https://media.frc.org.uk/documents/FRS_102_updates_explainer_June_2026.pdf)
