# Avaliação FinCode Model-Breaking (Quebra de Modelo)

## Objetivo

Criar uma conversa de exatamente três turnos com o GPT-5 utilizando raciocínio médio (*medium reasoning*), na qual o modelo desenvolve um programa em Python para uma tarefa financeira. (Em inglês)

Os dois primeiros turnos devem apresentar um progresso normal e construtivo. No terceiro turno, introduza um requisito financeiro claro e realista que exponha uma limitação significativa do modelo. O programa resultante do modelo deve falhar materialmente em atender a esse requisito — por exemplo, produzindo resultados financeiramente incorretos, aplicando uma convenção ou regra de forma errada, ou tratando inadequadamente um caso considerado padrão por profissionais da área.

O objetivo é demonstrar sua capacidade de projetar um desafio legítimo de quebra de modelo utilizando sua expertise no domínio financeiro — e não confundir o modelo com contradições, requisitos impossíveis ou linguagem capciosa.

## Para Quem É Esta Avaliação

Esta avaliação destina-se a profissionais de finanças que escrevem código como parte de seu trabalho — contadores, analistas financeiros, banqueiros de investimento, gestores de portfólio, analistas de risco, *quants* e funções semelhantes. Você não precisa ser um engenheiro de software. As melhores submissões decorrem do conhecimento sobre onde o trabalho financeiro real é sutil e de solicitar as coisas da mesma forma que um colega de trabalho solicitaria.

## Limite de Tempo

Estimamos que a avaliação leve cerca de 2 horas.

Você pode explorar ideias diferentes durante esse período, mas deve enviar apenas uma conversa final de três turnos.

## Configuração (Setup)

Conduza a conversa no LibreChat (https://chat.librechat.ai/):

1. Cadastre-se em https://chat.librechat.ai/ e faça login.
2. No seletor de modelos no topo, escolha **OpenRouter** e, em seguida, selecione exatamente **openai/gpt-5** (não escolha gpt-5.1 ou qualquer outra variante). Ele usa raciocínio médio (*medium reasoning*) por padrão, portanto não há mais nada a configurar.
3. Digite `"hi"` e envie. Será solicitada uma chave de API; cole a chave compartilhada com você e salve.
4. Inicie um **novo chat** (*new chat*) com o mesmo modelo e faça a avaliação nele, para que o `"hi"` não faça parte da sua conversa.

## Requisitos

- A conversa deve ser realizada no LibreChat usando **openai/gpt-5**, configurado conforme descrito acima. Conversas executadas por meio de qualquer outra ferramenta, modelo ou variante não serão aceitas.
- A conversa deve conter exatamente **três turnos do usuário e três respostas correspondentes do modelo**.
- Todos os turnos devem ter como objetivo a construção ou o aprimoramento do mesmo programa Python.
- O programa deve ser escrito em Python. Bibliotecas comuns (ex.: pandas, numpy, scipy, openpyxl) são permitidas.
- As duas primeiras solicitações devem ser pedidos comuns e coerentes de programação financeira.
- A terceira solicitação deve permanecer clara, benigna, realista e consistente com a conversa anterior.
- Qualquer tópico financeiro é permitido.
- A falha final deve ser observável executando o código da resposta final do modelo — por exemplo, uma saída que difira do valor correto, um relatório que quebre uma identidade contábil ou um cálculo que ignore uma regra declarada.
- Você deve ser capaz de demonstrar o resultado correto, calculado de forma independente (manualmente, no Excel ou a partir de uma fonte oficial/confiável), para que a falha possa ser verificada.
- Todos os dados necessários para o programa devem ser fornecidos na conversa ou como arquivos de entrada incluídos na submissão. Não dependa de dados de mercado em tempo real, serviços pagos de dados ou APIs externas.
- Não altere nem corrija manualmente o código gerado pelo modelo.
- Não utilize requisitos contraditórios, tarefas impossíveis, informações ocultas, *prompt injection* ou redação intencionalmente ambígua.
- Qualquer convenção da qual dependa a resposta correta (base de contagem de dias, frequência de capitalização, norma contábil, jurisdição fiscal, ano fiscal, etc.) deve ser explicitada na conversa ou constituir o padrão inequívoco de mercado/indústria para o caso descrito.
- Toda a conversa e toda a documentação devem ser escritas em **inglês**.

Um modelo que gera código imperfeito não é considerado automaticamente uma falha relevante. Um erro de execução (*crash*), erro de digitação (*typo*) ou caminho de arquivo não tratado não é o que estamos procurando. Buscamos uma limitação específica — tipicamente uma lacuna no raciocínio financeiro ou na aplicação correta de regras de domínio — demonstrada por meio de um design cuidadoso da conversa.

Submissões podem ser rejeitadas se a falha decorrer primariamente de instruções contraditórias, irrealistas, ambíguas ou adversariais, ou se a resposta "correta" depender de uma convenção que não foi declarada nem é padrão de mercado.

Você pode testar várias ideias dentro do limite de tempo, mas deve enviar apenas uma única conversa de três turnos sem edição.

## Tópicos de Exemplo

Os tópicos abaixo são apenas exemplos oferecidos como sugestões para ajudar no início. Não são uma lista obrigatória, e você é encorajado a escolher qualquer área financeira que conheça bem, esteja ou não listada aqui.

- Amortização de empréstimos, incluindo pagamentos antecipados, repactuação de taxas ou períodos irregulares
- Precificação de títulos de renda fixa (*bonds*), juros acumulados (*accrued interest*), *yield-to-maturity* (YTM), duração (*duration*)
- Avaliação por Fluxo de Caixa Descontado (DCF) e Custo Médio Ponderado de Capital (WACC)
- Modelos de três demonstrações financeiras (*three-statement models*) e projeções em cascata (*roll-forwards*)
- Contabilidade de arrendamento (*lease accounting*), cronogramas de depreciação, reconhecimento de receita
- Retornos de carteira (ponderado no tempo vs. ponderado pelo dinheiro), atribuição de desempenho (*performance attribution*)
- Conversão cambial (FX) e consolidação em múltiplas moedas
- Precificação de opções e gregas (*Greeks*)
- Métricas de risco, como VaR (*Value at Risk*) ou *Expected Shortfall*
- Conciliação bancária, apropriações contábeis (*accruals*), automação de fechamento de fim de mês
- Tabelas de capitalização (*cap tables*), diluição e distribuições em cascata (*waterfall*)

## Entregáveis

### 1. Histórico da Conversa (*Conversation History*)

A conversa exportada do LibreChat no formato JSON: clique no botão de compartilhamento no topo do chat, escolha **Export** e selecione **json**. Envie o arquivo exportado como está; não o edite nem o recrie manualmente.

A exportação deve incluir:
- todas as três mensagens do usuário;
- todas as três respostas do modelo;
- o identificador do modelo (`openai/gpt-5`);
- as configurações de geração, incluindo o raciocínio médio (*medium reasoning*).

### 2. Explicação Escrita por Humano (*Human-Written Explanation*)

Escreva um documento conciso e específico, sem assistência de IA, explicando:
- a tarefa financeira e quem utilizaria o programa;
- o propósito de cada turno;
- por que os dois primeiros turnos deveriam ter êxito;
- o que foi solicitado no terceiro turno;
- por que a terceira solicitação foi razoável e consistente, incluindo a convenção ou regra financeira em que se baseia;
- o resultado esperado, com os valores corretos e como você os calculou (um exemplo curto e calculado no próprio documento é suficiente);
- o resultado real obtido ao executar o código da resposta final do modelo, citando os valores ou saídas relevantes;
- os passos necessários para reproduzir a falha (quais dados de entrada utilizar e como executar o código);
- a limitação do modelo exposta pela interação.

Comentários genéricos ou textos de preenchimento gerados por LLM não serão aceitos. Baseie a explicação em detalhes concretos da conversa enviada, do código e dos resultados executados.

## Estrutura de Envio

Envie um único arquivo compactado ZIP com a estrutura abaixo. Substitua `firstname_lastname` pelo seu próprio nome e sobrenome em letras minúsculas (por exemplo, `jane_doe`).

```text
firstname_lastname_fincode.zip
└── firstname_lastname_fincode/
    ├── conversation.json
    ├── explanation.pdf
    └── data/ (opcional)
        └── <arquivos de entrada>
```

| Caminho | Obrigatório | Formato | Conteúdo |
| :--- | :--- | :--- | :--- |
| `conversation.json` | Sim | JSON | A conversa exportada do LibreChat, sem edições. Renomeie o arquivo exportado para `conversation.json`; não altere o seu conteúdo. |
| `explanation.pdf` | Sim | PDF | A explicação escrita por humano (Entregável 2). Escrever no Word ou Google Docs e exportar para PDF é aceitável. |
| `data/` | Apenas se o programa ler arquivos de entrada que não estejam na conversa | CSV, XLSX ou JSON | Todos os arquivos de entrada de que o programa necessita, com os nomes exatos esperados pelo código. |
