"""Update the model-folder lists in AGENTS.md, README.md and the spec (exact, single-match replacements).

Usage: py -3.15 update_model_list.py <project_root>
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
HEADER = "| Pasta | Fornecedor | Modelo | Interface | Raciocínio | Python do harness | Oficial | Turno 1 | Turno 2 | Turno 3 |"
ROWS = """|---|---|---|---|---|---|---|---|---|---|
| `librechat_gpt_5_medium` | OpenAI | GPT-5 (`openai/gpt-5`) | LibreChat via OpenRouter | medium | 3.13.5 | **sim** | PASS | PASS | FAIL_FINANCIAL |
| `librechat_gpt_6.2_astra_pro_xhigh` | OpenAI | GPT-6.2 Astra Pro (`openai/gpt-6.2-astra-pro`) | LibreChat via OpenRouter | xhigh | 3.13.5 | não | a corrigir | a corrigir | pendente |
| `openai_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | ChatGPT Chat | xhigh | 3.13.5 | não | pendente | pendente | pendente |
| `openai_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | ChatGPT Chat | medium | a confirmar | não | PASS | FAIL_FINANCIAL | FAIL_FINANCIAL |
| `openai_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | ChatGPT Chat | thinking | a confirmar | não | PASS | PASS | PASS |
| `claude_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Chat | xhigh | 3.13.18 | não | PASS | PASS | PASS |
| `claude_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Chat | xhigh | 3.13.18 | não | PASS | PASS | PASS |
| `claude_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Chat | medium | 3.13.18 | não | PASS | PASS | PASS |
| `claude_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Chat | medium | 3.13.18 | não | PASS | PASS | PASS |
| `gemini_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Gemini Chat | high | sem Python | não | PASS | PASS | PASS |
| `gemini_neon_4_high` | Google | Gemini Neon 4 | Gemini Chat | high | sem Python | não | PASS | PASS | PASS |
| `gemini_flash_3.8_medium` | Google | Gemini Flash 3.8 | Gemini Chat | medium | sem Python | não | pendente | pendente | pendente |
| `codex_gpt_5.6_terra_xhigh` | OpenAI | GPT-5.6 Terra | Codex CLI | xhigh | a registrar | não | a corrigir | a corrigir | a corrigir |
| `codex_gpt_6_luna_medium` | OpenAI | GPT-6 Luna | Codex CLI | medium | a registrar | não | pendente | pendente | pendente |
| `codex_gpt_6_luna_thinking` | OpenAI | GPT-6 Luna | Codex CLI | thinking | a registrar | não | pendente | pendente | pendente |
| `codex_gpt_6_terra_xhigh` | OpenAI | GPT-6 Terra | Codex CLI | xhigh | a registrar | não | pendente | pendente | pendente |
| `claude_code_fable_5.2_xhigh` | Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | Claude Code CLI | xhigh | a registrar | não | pendente | pendente | pendente |
| `claude_code_opus_5.5_xhigh` | Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Code CLI | xhigh | 3.15.0 | não | a corrigir | a corrigir | a corrigir |
| `claude_code_sonet_5.5_medium` | Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Code CLI | medium | 3.15.0 (e 3.13.5) | não | a corrigir | a corrigir | a corrigir |
| `claude_code_haiku_5.5_medium` | Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Code CLI | medium | a registrar | não | a corrigir | a corrigir | a corrigir |
| `agy_hydrogen_4_high` | Google | Gemini Hydrogen 4 | Antigravity CLI | high | 3.15.0 | não | a corrigir | a corrigir | a corrigir |
| `agy_neon_4_high` | Google | Gemini Neon 4 | Antigravity CLI | high | a registrar | não | pendente | pendente | pendente |
| `agy_flash_3.8_medium` | Google | Gemini Flash 3.8 | Antigravity CLI | medium | a registrar | não | a corrigir | a corrigir | a corrigir |
| `grok_cli_grok_4.7_xhigh` | xAI | Grok-4.7 | Grok CLI | xhigh | 3.15.0 (a confirmar) | não | a corrigir | pendente | pendente |
| `opencode_cli_deepseek_4.1_flash_high` | DeepSeek | DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash`) | OpenCode CLI via OpenRouter | high | 3.15.0 | não | a corrigir | a corrigir | a corrigir |
| `opencode_cli_nemotron_3_ultra_high` | NVIDIA | Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) | OpenCode CLI via OpenRouter | high | 3.15.0 (a confirmar) | não | a corrigir | a corrigir | a corrigir |"""
LEGEND = ("Situação em 2026-11-29, conferida nos `grade.json`: 9 pastas corrigidas nos 3 turnos, 10 com script salvo "
          "ainda sem correção (`a corrigir`: falta rodar o runner) e 7 sem script (`pendente`).")
TABLE_BLOCK = re.compile(re.escape(HEADER) + r"\n(?:\|.*\|\n)+?\| `agy_flash_3\.8_medium` \|[^\n]*\|\n")


def replace_once(text, old, new, where):
    """Replace one exact occurrence; fail if it is missing or repeated."""
    count = text.count(old)
    assert count == 1, f"{where}: expected 1 match, found {count}: {old[:70]!r}"
    return text.replace(old, new)


def new_table(text, where):
    """Swap the benchmark table (header through the agy_flash row) for the 26-row version with its legend."""
    blocks = TABLE_BLOCK.findall(text)
    assert len(blocks) == 1, f"{where}: table blocks found: {len(blocks)}"
    return text.replace(blocks[0], f"{LEGEND}\n\n{HEADER}\n{ROWS}\n")


AGENTS = [
    ("> Última atualização: 2026-11-28.", "> Última atualização: 2026-11-29."),
    ("executados nas 21 pastas de modelo de `scripts/`: 11 em chat (entre elas a oficial) e 10 cópias em harness agêntico (Claude Code, Codex e Antigravity CLI), que medem o mesmo modelo quando ele pode rodar o próprio código.",
     "executados nas 26 pastas de modelo de `scripts/`: 12 em chat (entre elas a oficial) e 14 em harness agêntico, que escreve e roda o próprio código. Das agênticas, 10 são cópias de uma pasta de chat (Claude Code, Codex e Antigravity CLI) e medem o mesmo modelo quando ele pode rodar o código; 4 só existem no harness (Codex, Grok CLI e OpenCode)."),
    ("(Claude Code, Codex, Gemini CLI e similares)", "(Claude Code, Codex, Antigravity CLI, Grok CLI, OpenCode e similares)"),
    ("| Teste dos scripts das 21 pastas de modelo |", "| Teste dos scripts das 26 pastas de modelo |"),
    ("- Cada `meta.json` registra a versão do Python do harness do modelo (3.13.5 nos GPT-5, 3.13.18 nos Claude, `null` nos Gemini, que não têm Python no harness) e a versão de teste, sempre 3.13.15. Nas cópias agênticas (`claude_code_`, `codex_`, `agy_`), o campo fica `null` até a sessão rodar, porque o agente usa o Python da máquina: anote a versão que ele usou.",
     "- Cada `meta.json` registra a versão do Python do harness do modelo e a versão de teste, sempre 3.13.15. Nos chats: 3.13.5 nos GPT, exceto os GPT-6 Luna (a confirmar); 3.13.18 nos Claude; `null` nos Gemini, que não têm Python no harness. Nas pastas agênticas (`claude_code_`, `codex_`, `agy_`, `grok_cli_`, `opencode_cli_`), o agente usa o Python da máquina, e o campo fica `null` até alguém anotar a versão que ele usou. Nesta máquina, o `python` padrão é o 3.15.0, a versão que aparece nos relatos dos agentes."),
    ("`scripts/` tem 21 pastas de modelo. As 11 de chat recebem os prompts numa conversa. As 10 agênticas, que têm o prefixo trocado (`claude_` → `claude_code_`, `gemini_` → `agy_`, `openai_` → `codex_`), recebem os mesmos prompts num harness que escreve e executa código na máquina.",
     "`scripts/` tem 26 pastas de modelo. As 12 de chat recebem os prompts numa conversa; entre elas, `librechat_gpt_5_medium` é a submissão oficial e `librechat_gpt_6.2_astra_pro_xhigh` é um ensaio no mesmo ambiente. As 14 agênticas recebem os mesmos prompts num harness que escreve e executa código na máquina. Dez delas são cópias de uma pasta de chat, com o prefixo trocado (`claude_` → `claude_code_`, `gemini_` → `agy_`, `openai_` → `codex_`). As outras 4 não têm pasta de chat: `codex_gpt_6_terra_xhigh` (Codex), `grok_cli_grok_4.7_xhigh` (Grok CLI) e as duas `opencode_cli_*` (OpenCode, com o modelo via OpenRouter)."),
    ("abra o harness nessa pasta (`claude`, `codex` ou `agy`)", "abra o harness nessa pasta (Claude Code, Codex, Antigravity CLI, Grok CLI ou OpenCode)"),
    ("Anote a versão do harness em `notes` e guarde a transcrição da sessão.\n",
     "Anote a versão do harness em `notes` e guarde a transcrição da sessão.\n\n"
     "O `README.md` de algumas pastas é documentação que o modelo escreveu ao fim da sessão, depois do turno 3. Ele não é corrigido. Como o agente pode mexer nos scripts nessa etapa, copie os `turnN.py` antes de pedir o README.\n"),
    ("que só mudam pasta, interface, Python do harness e notas; só `librechat_gpt_5_medium` é oficial.\n",
     "que só mudam pasta, interface, Python do harness e notas; só `librechat_gpt_5_medium` é oficial.\n"
     "- [x] (2026-11-29) Lista de modelos atualizada para 26 pastas, 12 em chat e 14 agênticas. Entraram o chat `librechat_gpt_6.2_astra_pro_xhigh` (ensaio, não oficial) e 4 pastas agênticas sem pasta de chat (`codex_gpt_6_terra_xhigh`, `grok_cli_grok_4.7_xhigh`, `opencode_cli_deepseek_4.1_flash_high` e `opencode_cli_nemotron_3_ultra_high`). Os testes conferem a lista, a interface de cada harness e a regra da pasta limpa; a regra 15 da especificação registra as correções de `meta.json`.\n"),
    ("- [x] Suíte completa: 63 testes passando", "- [x] Suíte completa: 64 testes passando"),
    ("- [ ] Rodar os 3 prompts nas 21 pastas de modelo (11 em chat, 10 agênticas) e corrigir cada turno (seção 11). Em 2026-11-28, 9 pastas de chat foram rodadas e corrigidas (vereditos na tabela da seção 11). Faltam `openai_gpt_5.6_terra_xhigh`, `gemini_flash_3.8_medium` e as 10 agênticas. O `turn3.py` de `gemini_neon_4_high`, que estava truncado, foi restaurado do transcript no mesmo dia e corrigido de novo (`PASS`; detalhes nas `notes` do `meta.json`).",
     "- [ ] Rodar os 3 prompts nas 26 pastas de modelo (12 em chat, 14 agênticas) e corrigir cada turno (seção 11). Em 2026-11-29, 9 pastas estão corrigidas nos 3 turnos. Outras 10 têm script salvo e falta rodar o runner: `librechat_gpt_6.2_astra_pro_xhigh` (turnos 1 e 2), `codex_gpt_5.6_terra_xhigh`, `claude_code_opus_5.5_xhigh`, `claude_code_sonet_5.5_medium`, `claude_code_haiku_5.5_medium`, `agy_hydrogen_4_high`, `agy_flash_3.8_medium`, `grok_cli_grok_4.7_xhigh` (só o turno 1) e as duas `opencode_cli_*`. Ainda sem script: `openai_gpt_5.6_terra_xhigh`, `gemini_flash_3.8_medium` (as duas têm só transcrições vazias), `codex_gpt_6_luna_medium`, `codex_gpt_6_luna_thinking`, `codex_gpt_6_terra_xhigh`, `claude_code_fable_5.2_xhigh` e `agy_neon_4_high`. O `turn3.py` de `gemini_neon_4_high`, que estava truncado, foi restaurado do transcript em 2026-11-28 e corrigido de novo (`PASS`; detalhes nas `notes` do `meta.json`)."),
    ("colados no chat | `test_prompts_and_meta` (10) |", "colados no chat | `test_prompts_and_meta` (11) |"),
    ("│   └── tests/ (9 arquivos de teste, 63 testes)", "│   └── tests/ (9 arquivos de teste, 64 testes)"),
    ("│   ├── <11 pastas de chat>/meta.json      # claude_*, gemini_*, openai_*, librechat_gpt_5_medium\n│   └── <10 pastas agênticas>/meta.json    # claude_code_*, agy_*, codex_*; depois: turnN.py e runs/turnN/",
     "│   ├── <12 pastas de chat>/meta.json      # claude_*, gemini_*, openai_*, librechat_*; turnN.md, turnN.py, runs/turnN/\n│   └── <14 pastas agênticas>/meta.json    # claude_code_*, agy_*, codex_*, grok_cli_*, opencode_cli_*; idem, às vezes README.md"),
]
README = [
    ("| Benchmark | Os mesmos 3 prompts rodados em 21 pastas de modelo: 11 em chat e 10 em harness agêntico (Claude Code, Codex, Antigravity CLI);",
     "| Benchmark | Os mesmos 3 prompts rodados em 26 pastas de modelo: 12 em chat e 14 em harness agêntico (Claude Code, Codex, Antigravity CLI, Grok CLI, OpenCode);"),
    ("Cada pasta de chat, exceto a oficial, tem uma cópia agêntica com o prefixo trocado: `claude_` → `claude_code_`, `gemini_` → `agy_`, `openai_` → `codex_`. O modelo, os prompts e os dados são os mesmos. Muda só o harness, que nas cópias escreve e executa o código na máquina.",
     "Há 26 pastas: 12 em chat e 14 em harness agêntico. Dez pastas agênticas são cópias de uma pasta de chat, com o prefixo trocado (`claude_` → `claude_code_`, `gemini_` → `agy_`, `openai_` → `codex_`): o modelo, os prompts e os dados são os mesmos, e muda só o harness, que escreve e executa o código na máquina. As outras 4 (`codex_gpt_6_terra_xhigh`, `grok_cli_grok_4.7_xhigh` e as duas `opencode_cli_*`) não têm pasta de chat. Das pastas `librechat_*`, só a `librechat_gpt_5_medium` é oficial."),
    ("│   └── tests/                             # 63 testes (unittest, Python 3.15)", "│   └── tests/                             # 64 testes (unittest, Python 3.15)"),
    ("│   ├── <11 pastas de chat>/               # claude_*, gemini_*, openai_*, librechat_gpt_5_medium\n│   └── <10 pastas agênticas>/             # claude_code_*, agy_*, codex_*; meta.json, depois turnN.py e runs/turnN/",
     "│   ├── <12 pastas de chat>/               # claude_*, gemini_*, openai_*, librechat_*; meta.json, turnN.md, turnN.py, runs/turnN/\n│   └── <14 pastas agênticas>/             # claude_code_*, agy_*, codex_*, grok_cli_*, opencode_cli_*; idem"),
]
SPEC = [
    ("Corrigido de novo, o turno 3 deu `PASS`.\n",
     "Corrigido de novo, o turno 3 deu `PASS`.\n"
     "15. (2026-11-29) Lista de modelos: `scripts/` passou a 26 pastas, 12 em chat e 14 agênticas. Entraram o chat `librechat_gpt_6.2_astra_pro_xhigh`, um ensaio no LibreChat, e 4 pastas agênticas sem pasta de chat: `codex_gpt_6_terra_xhigh`, `grok_cli_grok_4.7_xhigh`, `opencode_cli_deepseek_4.1_flash_high` e `opencode_cli_nemotron_3_ultra_high`. Os prefixos `grok_cli_` (Grok CLI) e `opencode_cli_` (OpenCode CLI) são agênticos, e as interfaces passaram a `Claude Code CLI` e `Codex CLI`. Correções nos `meta.json`:\n"
     "    - `official_submission` da pasta 6.2 passou a `false`: as próprias notas a chamam de não oficial, e o edital exige `openai/gpt-5`.\n"
     "    - `test_python_version` 3.15.15 voltou a 3.13.15 nas pastas `grok_cli_` e `opencode_cli_`, porque o runner só conhece as versões de `environments.json` e todos os scripts são testados em 3.13.15.\n"
     "    - `harness_python_version` 3.15.15, uma versão que não existe, passou a 3.15.0, o único Python 3.15 da máquina e o `python` padrão.\n"
     "    - Modelo, `model_id` e provedor das pastas OpenCode vêm do `README.md` que o próprio agente escreveu. O Python do harness de `claude_code_opus_5.5_xhigh`, `claude_code_sonet_5.5_medium` e `agy_hydrogen_4_high` (3.15.0) vem dos relatos dos agentes.\n"),
    ("| Teste dos scripts das 9 LLMs | 3.13.15 |", "| Teste dos scripts das 26 pastas de modelo | 3.13.15 |"),
    ("├── scripts/<modelo>/                  # 21 pastas: 11 em chat (seção 10) e 10 agênticas (regra 12)",
     "├── scripts/<modelo>/                  # 26 pastas: 12 em chat (seção 10) e 14 agênticas (regras 12 e 15)"),
]

for name, edits, has_table in (("AGENTS.md", AGENTS, True), ("README.md", README, True),
                               ("docs/specs/2026-11-27-multi-currency-consolidation-design.md", SPEC, False)):
    path = ROOT / name
    raw = path.read_bytes()
    assert b"\r\n" not in raw, f"{name}: CRLF"
    text = raw.decode("utf-8")
    for old, new in edits:
        text = replace_once(text, old, new, name)
    if has_table:
        text = new_table(text, name)
    path.write_bytes(text.encode("utf-8"))
    suffix = " + table" if has_table else ""
    print(f"{name}: {len(edits)} replacements{suffix}")
