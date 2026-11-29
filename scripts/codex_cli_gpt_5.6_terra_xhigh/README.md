# Modelo de fechamento e consolidação FY2025

Este projeto implementa, em Python, um modelo de fechamento anual e consolidação para o grupo Meridian Table Foods. O modelo usa USD como moeda de apresentação e produz demonstrações individuais, consolidadas, fluxo de caixa e roll-forwards de imobilizado.

## O que foi feito

### Etapa 1 — Tradução das entidades (`turn1.py`)

- Tradução das balanças de cada entidade funcional para USD conforme ASC 830-30;
- Balanços patrimoniais individuais em 31/12/2024 e 31/12/2025;
- Demonstrações de resultado individuais de 2025;
- Cálculo de lucros acumulados, dividendos, capital social histórico e CTA;
- Validações de balanças, balanços patrimoniais e CTA de abertura.

Os arquivos são gravados em `output/turn1/`.

### Etapa 2 — Consolidação (`turn2.py`)

- Consolidação integral das seis entidades conforme ASC 810;
- Eliminação de empréstimo, juros, vendas de mercadorias, dividendos e investimentos intragrupo;
- Demonstrações consolidadas de resultado e posição financeira;
- Roll-forward do patrimônio líquido consolidado;
- Lançamentos de eliminação e validações adicionais.

Os arquivos são gravados em `output/turn2/`.

### Etapa 3 — Modelo de três demonstrações (`turn3.py`)

- Demonstração consolidada dos fluxos de caixa pelo método indireto, conforme ASC 230 e ASC 830-230;
- Linha separada para o efeito das variações cambiais sobre caixa e equivalentes de caixa;
- Roll-forward de ativo imobilizado em USD por entidade e para o grupo, com custo bruto, depreciação acumulada, adições, depreciação e diferença de conversão cambial;
- Validações de caixa, balanço patrimonial e valor contábil líquido do imobilizado.

Os arquivos são gravados em `output/turn3/`.

## Como executar

Execute a etapa desejada na raiz do projeto, que contém a pasta `data/`:

```powershell
python turn1.py
python turn2.py
python turn3.py
```

Cada programa é independente, lê exclusivamente os CSVs originais de `data/` e imprime as tabelas e verificações no terminal.

## Modelo LLM e configuração de esforço

- **Modelo LLM:** Codex, baseado em GPT-5.6 Terra.
- **Configuração de esforço:** xHigh (Extra).

