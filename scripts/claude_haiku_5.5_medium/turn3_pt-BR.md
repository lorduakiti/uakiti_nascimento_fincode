Este é o `turn3.py` completo, que inclui as etapas 1 e 2. Salve-o na raiz do projeto e execute `python turn3.py`. Não consigo executar código neste chat, portanto ele não foi testado.

Notas sobre o método:

- **Fluxo de caixa:** os fluxos de caixa de cada entidade são derivados das movimentações do seu balancete em moeda local e convertidos pela taxa correspondente ao seu tipo: taxa média para operacional, capex e dívida; taxa spot para dividendos e aportes de capital. O efeito de FX sobre o caixa é o caixa de fechamento à taxa de fechamento menos o caixa de abertura à taxa de abertura, menos os fluxos convertidos.
- **Consolidação:** os dividendos intercompany, os aportes de capital e o investimento em subsidiárias são removidos. É utilizado o lucro líquido consolidado da etapa 2.
- **Perda de FX sem efeito caixa:** a perda da BR01 no empréstimo intercompany em USD (7,500,000 BRL) não tem efeito caixa, portanto é adicionada de volta como uma linha operacional separada.

Duas correções às respostas anteriores:

- Deixei passar uma movimentação de dívida nas minhas primeiras observações. A dívida de longo prazo da US01 também caiu USD 50m em 2025 (de 600m para 550m), sem nenhuma amortização mencionada nas suas notas. O código trata isso como uma amortização.
- Não posso executar código neste chat, portanto os números que citei nas respostas anteriores não foram verificados por execução. Por favor, execute os scripts e confira primeiro os resultados de `checks.csv`.
