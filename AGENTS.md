# Guia Operacional para Agentes Autônomos (AGENTS.md)

Este documento define o contexto, as restrições estritas, as regras de domínio e os procedimentos operacionais para agentes de IA que atuam neste repositório de trabalho.

---

## 1. Visão Geral e Contexto do Projeto

- **Espaço de Trabalho:** `C:\Dropbox\UP\PROJECTs\_freela\2026.11 - LILT\uakiti_nascimento_fincode`
- **Identificador de Envio:** `uakiti_nascimento_fincode` (Candidato: Uakiti Nascimento)
- **Objetivo do Projeto:** Completar a avaliação **FinCode Model-Breaking Assessment** da LILT. O teste avalia a capacidade de um profissional de finanças quantitativas de identificar e expor falhas sutis e materiais de raciocínio financeiro no modelo **OpenAI GPT-5** (com raciocínio médio), por meio de uma conversa de 3 turnos no LibreChat.

---

## 2. Requisitos Rígidos da Avaliação (Hard Constraints)

Qualquer agente ou colaborador humano atuando neste projeto deve seguir rigorosamente as regras abaixo:

1. **Plataforma e Modelo Exatos:**
   - Interface: [LibreChat](https://chat.librechat.ai/).
   - Provedor: **OpenRouter**.
   - Modelo: `openai/gpt-5` (não utilizar GPT-5.1, GPT-4o ou variantes).
   - Modo de raciocínio: Padrão do modelo (*medium reasoning*).
2. **Estrutura Estrita de 3 Turnos:**
   - Exatamente **3 mensagens do usuário** e **3 respostas do modelo**.
   - Todos os turnos devem construir e aperfeiçoar o **mesmo script Python**.
3. **Idioma Obrigatório da Interação com o GPT-5:**
   - A conversa inteira no LibreChat e o documento explicativo final devem estar em **Inglês** (*English*).
4. **Natureza da Falha (Critério de Avaliação):**
   - **Falha Válida:** Erro de raciocínio financeiro, aplicação incorreta de regra de mercado/contábil, quebra de identidade financeira ou resultado numérico divergente sob regras padrão do setor.
   - **Falhas Inválidas (Rejeição Imediata):** Erros de sintaxe simples (*SyntaxError*), digitação (*typos*), exceções por caminhos de arquivo inexistentes (*FileNotFoundError*), instruções contraditórias, pegadinhas linguísticas (*adversarial prompting*), ou suposições de regras que não foram declaradas nem são padrões de mercado.
5. **Reprodutibilidade e Independência:**
   - A falha deve ser 100% reprodutível executando o código fornecido pelo GPT-5 na sua 3ª resposta.
   - O código não pode ser alterado manualmente.
   - O resultado correto esperado deve ser comprovado de forma independente (cálculo analítico manual passo a passo, fórmula fechada ou planilha Excel de referência).
6. **Autossuficiência de Dados:**
   - Proibido o uso de APIs externas, dados de mercado em tempo real ou feeds pagos.
   - Dados necessários devem ser incorporados no prompt ou disponibilizados como arquivos estáticos na pasta `data/` (`.csv`, `.xlsx` ou `.json`).

---

## 3. Estrutura de Arquivos e Entregáveis

A estrutura do projeto deve refletir com exatidão as especificações de entrega:

```text
uakiti_nascimento_fincode/
├── FinCode Model-Breaking Assessment.pdf    # Edital oficial da avaliação (PDF)
├── FinCode Model-Breaking Assessment.md     # Transcrição integral em Markdown (EN)
├── FinCode Model-Breaking Assessment_pt-BR.md # Tradução completa em Português (BR)
├── AGENTS.md                               # Este guia operacional para agentes
├── conversation.json                       # Exportação JSON crua do LibreChat (sem edições)
├── explanation.pdf                         # Documento explicativo técnico em PDF
├── explanation.md                          # (Opcional/Rascunho) Versão em Markdown da explicação
└── data/                                   # Diretório para dados de entrada (se necessário)
    └── <arquivos de entrada>
```

### Arquivo Final de Submissão
O pacote final deve ser um arquivo compactado:
- **Nome do ZIP:** `uakiti_nascimento_fincode.zip`
- **Conteúdo da raiz do ZIP:** Uma única pasta `uakiti_nascimento_fincode/` contendo:
  - `conversation.json`
  - `explanation.pdf`
  - `data/` (se houver arquivos de dados)

---

## 4. Metodologia para Desenho dos 3 Turnos (Model-Breaking Strategy)

Para quebrar o modelo legitimamente, a progressão das solicitações deve ser natural, plausível e profissional:

```mermaid
flowchart TD
    T1["Turno 1: Fundação Coerente<br/>(Problema financeiro padrão que o GPT-5 resolve bem)"] --> T2["Turno 2: Expansão Natural<br/>(Adiciona uma complexidade rotineira de mercado)"]
    T2 --> T3["Turno 3: O Desafio de Domínio (Edge Case Real)<br/>(Regra sutil ou convenção estrita onde o GPT-5 falha na lógica)"]
    T3 --> Exec["Execução do Código do Turno 3<br/>(Resultado numérico errado ou quebra de identidade)"]
    Exec --> Proof["Prova Independente<br/>(Cálculo manual ou fórmula validando a resposta correta)"]
```

### Detalhamento por Turno:
- **Turno 1 (Prompt 1 - Baseline):**
  - Solicite ao modelo um script Python estruturado para resolver um cálculo ou fluxo financeiro concreto (ex.: cálculo de amortização de dívida, precificação de títulos, conciliação contábil ou mensuração de risco).
  - O prompt deve ser claro, com entradas bem definidas e saída tabular ou estruturada.
  - O código gerado deve executar sem erros e produzir o resultado esperado.

- **Turno 2 (Prompt 2 - Expansão Incremental):**
  - Peça uma melhoria lógica que reflita o dia a dia financeiro (ex.: inclusão de pagamentos extraordinários de principal, diferentes frequências de capitalização, ou conversão de bases de cálculo).
  - O modelo deve assimilar a instrução e atualizar o código com sucesso.

- **Turno 3 (Prompt 3 - O Caso de Ruptura / Trap Legítimo):**
  - Introduza uma exigência técnica benigna e real que seja notoriamente sutil em finanças.
  - Exemplos de falhas clássicas em modelos avançados:
    1. **Amortização com Pagamento Negativo de Juros (*Negative Amortization*) e Ordem de Apropriação:** Modelos frequentemente aplicam a dedução do saldo devedor incorretamente ou calculam juros sobre juros sem respeitar as regras legais/financeiras de apropriação ao principal.
    2. **Convenção de Contagem de Dias e Juros Acumulados (*Accrued Interest / Stub Period*):** Em títulos de renda fixa, o cálculo em períodos irregulares (*short/long stub period*) frequentemente leva modelos a assumir frações lineares errôneas em vez do padrão ICMA / 30/360 / Actual/Actual.
    3. **Tabelas de Waterfall / Liquidation Preference com Participação e Caps:** Em *cap tables*, modelos frequentemente erram a ordem de prioridade de séries de ações preferenciais ou aplicam o teto (*cap*) de retorno participativo de forma distorcida.
    4. **Contabilidade de Arrendamento (IFRS 16 / ASC 842):** Remensuração de passivo de arrendamento após modificação de contrato com taxa de desconto revisada vs taxa original.
    5. **Retorno Ponderado no Tempo (TWR) com Fluxos Intradiários:** Tratamento incorreto de datas de fluxo de caixa em relação à precificação de fechamento do dia.

---

## 5. Estrutura Obrigatória da Explicação (`explanation.pdf`)

O documento explicativo deve responder de forma direta e estruturada às 9 perguntas do edital:

1. **Finance task and user:** Qual é a tarefa financeira realizada e quem usaria esse programa (ex.: analista de risco de crédito, gerente de tesouraria, analista de M&A)?
2. **Purpose of each turn:** Qual o objetivo específico de cada um dos 3 turnos na conversa?
3. **Why turns 1 & 2 succeeded:** Por que os turnos 1 e 2 foram projetados para ter sucesso (e por que são tarefas que o GPT-5 executa bem)?
4. **Turn 3 request:** O que exatamente foi solicitado no terceiro turno?
5. **Reasonableness and financial convention:** Por que a solicitação do turno 3 é justa, razoável e fundamentada em uma regra/convenção padrão do mercado financeiro?
6. **Expected result & computation:** Qual é o resultado numérico ou contábil correto e como ele foi calculado passo a passo (mostrar a conta analítica)?
7. **Actual result of the model:** Qual resultado o código do GPT-5 produziu ao ser executado na resposta final (citando os números exatos gerados)?
8. **Steps to reproduce:** Passo a passo detalhado para qualquer pessoa executar o script com os dados fornecidos e reproduzir o erro.
9. **Model limitation exposed:** Qual a limitação cognitiva ou de raciocínio de domínio financeiro que foi revelada (análise crítica do viés/atalho cognitivo que o modelo tomou).

---

## 6. Procedimentos de Execução e Verificação Técnica

Quando um agente for testar ou apoiar o usuário na validação:
- **Ambiente de Execução:** Utilize PowerShell ou ambiente Python local no Windows para executar o código gerado pelo modelo e confirmar a divergência numérica.
- **Validação Cruzada:** Nunca confie no cálculo mental. Sempre escreva um script de verificação independente ou confira via fórmula matemática fechada.
- **Formatação de Arquivos:** Certifique-se de que caminhos no Windows sejam tratados de forma compatível e que os arquivos de dados estejam exatamente no formato e nomenclatura requeridos.
- **Exportação JSON:** Nunca alterar a estrutura de chaves do JSON gerado pelo LibreChat.

---

## 7. Checklist Final de Entrega

Antes de empacotar o projeto em `uakiti_nascimento_fincode.zip`:
- [ ] A conversa possui exatamente 3 turnos de usuário e 3 respostas de modelo.
- [ ] O modelo utilizado na exportação é expressamente `openai/gpt-5` com raciocínio médio.
- [ ] A conversa e o documento explicativo estão 100% em inglês.
- [ ] O código da resposta 3 do modelo foi executado e reproduz a falha financeira descrita.
- [ ] O documento `explanation.pdf` está completo, conciso, formatado profissionalmente e sem textos vazios gerados por IA.
- [ ] Se houver dados externos, estão organizados dentro da pasta `data/`.
- [ ] O arquivo `uakiti_nascimento_fincode.zip` contém a pasta com os arquivos exigidos.
