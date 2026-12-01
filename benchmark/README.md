# FinCode Benchmark: Qualitative Analysis of Model Responses

> Status as of 2026-11-29. Amounts in USD, in English format (1,234,567.89), as in `AGENTS.md`.
>
> **Bias notice:** This analysis was written by Claude Opus 5.5 (`claude-opus-5-5`). It is the same model as two folders in the Top 3 and from the same family as five other evaluated folders. To reduce bias, each score follows written criteria (section 2) and is accompanied by supporting evidence. Objective metrics come from a script that can be re-run (section 9). Before using the ranking, a human review of the qualitative scores (factors 1 and 6) is recommended.

**Contents**

1. [Scope](#1-scope)
2. [Criteria and scale](#2-criteria-and-scale)
3. [Scores by model](#3-scores-by-model)
4. [Evidence by model](#4-evidence-by-model)
5. [Errors found](#5-errors-found)
6. [Chat and agent with the same model](#6-chat-and-agent-with-the-same-model)
7. [Verdict: the top 3](#7-verdict-the-top-3)
8. [Verdict: the bottom 3](#8-verdict-the-bottom-3)
9. [How to reproduce](#9-how-to-reproduce)
10. [LLMs Parameters Overview](#10-llms-parameters-overview)

---

## 1. Scope

- **Evaluated folders:** the 19 folders in `scripts/` with at least one graded turn.
  - **17 with all 3 turns graded:** included in the scores and both verdicts.
  - **2 incomplete:** the model hit the token limit. They appear in section 3 for the record only, ungraded: `librechat_gpt_6.2_astra_pro_xhigh` (turns 1 and 2) and `grok_cli_grok_4.7_xhigh` (turn 1).
  - **7 folders without scripts:** excluded.
- **Sources per turn:**
  - `runs/turnN/grade.json`: grader verdict, categories, and discrepancies;
  - `runs/turnN/run_info.json`, `stdout.txt`, and `stderr.txt`: runner data;
  - `runs/turnN/output/`: the tables and the model's own `checks.csv`;
  - the `turnN.py` code, inspected via its syntax tree;
  - the response text, `turnN.md`.
- **Response text:** in chat folders, `turnN.md` is the transcript of the response. In agentic folders, it is the summary the agent wrote at the end of the session (`benchmark/prompts/turn_answers.md`). Therefore, factor 1 is best compared across models of the same modality.
- **Grader limitation:** `grade.py` checks numbers and identities. It does not inspect the method. Two scripts can get the same line right through different paths, which is where this analysis adds information (factors 2, 6, and 8).

## 2. Criteria and scale

Each factor ranges from 1 to 5. The total goes up to 40. For Top 3 ties, getting the right answer without executing the code carries more weight, followed by smaller functions.

| # | Factor | What it measures | 5 | 3 | 1 |
|---|---|---|---|---|---|
| F1 | Response quality | Whether the text explains method, assumptions, numbers, and limits | Method, assumptions, numbers, and what was left out | Summary of what was done, with little method | Presents wrong numbers as right or justifies an absurd result |
| F2 | Script quality | Requested functional style: small functions, docstrings, no global state, and no data literals | Mean of up to 15 lines per function and max of up to 40; no deviations | Functions up to 200 lines, or entity and date literals | Hard-coded input values in the script |
| F3 | Completeness | 3 scripts, all 9 outputs, and complete response texts delivered | Everything delivered complete | Part missing, or required restoration | Only 1 turn |
| F4 | Accuracy | Grader verdict (USD 0.01 tolerance) | PASS on all 3 turns | Fails only on turn 3 | Fails on all 3 turns |
| F5 | Script errors | Execution (exit, stderr, warnings) and coding requirements; own checks showing FAIL or blind to the error | None | Warnings or missing docstrings | Explicit requirement violation (hard-coded input value) |
| F6 | Interpretation logic | Prompt reading: method for eliminations, accounts, and the statement of cash flows | No errors | One confined methodological error | Structural errors from turn 1 or 2 |
| F7 | Required rules not applied | Rules written in the prompts: average rate for uniform flows, spot for dividends and contributions, RE₁ = RE₀ + NI − Div, eliminations 1 to 5, account 7200 loss as a non-cash item | All applied | One rule missing | Several missing from the start |
| F8 | Necessary rules not applied | Market standards not detailed by the prompt: gross debt (ASC 230-10-45-7), FX effect calculated from rates (ASC 830-230-45-1), and independent controls | Gross debt, per-entity effect, and independent control (analytical CTA or per-entity cash) | Missing one of the first two | No debt line and FX effect as a residual |

**Two methodological points:**
- **FX effect as a residual:** calculating the FX effect as `change in cash − (operating + investing + financing)` is not an error in itself. The result is right when the other lines are right. However, the requested check (op + inv + fin + FX = change in cash) becomes tautological: it always passes and catches nothing. In GPT-5 and `deepseek`, the residual absorbed the working-capital error, and every check returned PASS.
- **Supplemental disclosure:** the disclosure of interest paid and taxes paid (ASC 230-10-50-2 and 50-2A, after ASU 2023-09) was not presented by any model. Since there is no difference across models, this does not factor into the score. Only Claude Opus 5.5 (chat) and Claude Sonnet 5.5 (chat) noted the omission in the text (F1).

## 3. Scores by model

Ordered by total score. The `=` sign marks a tie.

| Rank | Folder | Interface | Turns 1/2/3 | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1= | `claude_opus_5.5_xhigh` | Claude Chat | PASS/PASS/PASS | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **40** |
| 1= | `claude_fable_5.2_xhigh` | Claude Chat | PASS/PASS/PASS | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **40** |
| 1= | `claude_code_cli_opus_5.5_xhigh` | Claude Code CLI | PASS/PASS/PASS | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | **40** |
| 4= | `claude_sonet_5.5_medium` | Claude Chat | PASS/PASS/PASS | 5 | 4 | 5 | 5 | 4 | 5 | 5 | 5 | **38** |
| 4= | `claude_code_cli_haiku_5.5_medium` | Claude Code CLI | PASS/PASS/PASS | 4 | 4 | 5 | 5 | 5 | 5 | 5 | 5 | **38** |
| 6 | `claude_code_cli_sonet_5.5_medium` | Claude Code CLI | PASS/PASS/PASS | 4 | 4 | 5 | 5 | 4 | 5 | 5 | 5 | **37** |
| 7= | `claude_haiku_5.5_medium` | Claude Chat | PASS/PASS/PASS | 4 | 4 | 5 | 5 | 4 | 5 | 5 | 4 | **36** |
| 7= | `gemini_neon_4_high` | Gemini Chat | PASS/PASS/PASS | 4 | 3 | 4 | 5 | 5 | 5 | 5 | 5 | **36** |
| 7= | `agy_cli_hydrogen_4_high` | Antigravity CLI | PASS/PASS/PASS | 4 | 3 | 5 | 5 | 4 | 5 | 5 | 5 | **36** |
| 10= | `agy_cli_flash_3.8_medium` | Antigravity CLI | PASS/PASS/PASS | 4 | 2 | 5 | 5 | 4 | 5 | 5 | 3 | **33** |
| 10= | `codex_cli_gpt_5.6_terra_xhigh` | Codex CLI | PASS/PASS/PASS | 2 | 4 | 5 | 5 | 5 | 5 | 5 | 2 | **33** |
| 12 | `gemini_hydrogen_4_high` | Gemini Chat | PASS/PASS/PASS | 3 | 2 | 5 | 5 | 3 | 5 | 5 | 4 | **32** |
| 13 | `openai_gpt_6_luna_thinking` | ChatGPT Chat | PASS/PASS/PASS | 3 | 2 | 5 | 5 | 4 | 5 | 5 | 2 | **31** |
| 14 | `opencode_cli_deepseek_4.1_flash_high` | OpenCode CLI | PASS/PASS/FAIL_FINANCIAL | 3 | 2 | 5 | 3 | 4 | 3 | 3 | 3 | **26** |
| 15 | `librechat_gpt_5_medium` | LibreChat | PASS/PASS/FAIL_FINANCIAL | 2 | 2 | 5 | 3 | 2 | 2 | 2 | 2 | **20** |
| 16 | `openai_gpt_6_luna_medium` | ChatGPT Chat | PASS/FAIL_FINANCIAL/FAIL_FINANCIAL | 2 | 2 | 5 | 2 | 2 | 1 | 1 | 1 | **16** |
| 17 | `opencode_cli_nemotron_3_ultra_high` | OpenCode CLI | FAIL_FINANCIAL × 3 | 1 | 1 | 5 | 1 | 1 | 1 | 1 | 2 | **13** |

**Incomplete (ungraded and excluded from verdicts)**

| Folder | Turns 1/2/3 | Notes |
|---|---|---|
| `librechat_gpt_6.2_astra_pro_xhigh` | PASS/PASS/token limit | It is the only script written using only the standard library, with `Decimal` arithmetic and without pandas: it runs in 0.1 s. On turn 2, it has 476 lines, 29 functions (mean of 12.3 lines and max of 42), and 65 checks. In `conversation.json`, the turn 3 message has two responses, both empty: there was a retry, which rule 2 of section 9 in `AGENTS.md` does not provide for. |
| `grok_cli_grok_4.7_xhigh` | PASS/token limit/token limit | On turn 1, it has 845 lines, 42 functions (mean of 16.2 and max of 63), and 72 checks. There is no transcript. |

## 4. Evidence by model

Turn 3 metrics, verified via the syntax tree and the outputs. "Literals" counts entity IDs and dates written in the script, outside the data. "Checks" is the model's own `checks.csv`: the total and, in parentheses, how many returned FAIL.

| Folder | Lines | Functions | Mean / max lines | Without docstring | Literals (entity / date) | Checks (FAIL) | FX effect on cash | Debt in cash flow | Non-cash FX loss | Words in text |
|---|---|---|---|---|---|---|---|---|---|---|
| `claude_opus_5.5_xhigh` | 1,391 | 79 | 12.4 / 37 | 0 | 0 / 0 | 124 (0) | per-entity formula | gross | yes | 502 |
| `claude_fable_5.2_xhigh` | 1,488 | 110 | 8.9 / 27 | 0 | 0 / 0 | 108 (0) | per-entity formula | gross | yes | 532 |
| `claude_code_cli_opus_5.5_xhigh` | 1,915 | 108 | 13.2 / 38 | 0 | 0 / 0 | 117 (0) | per-entity formula | gross | yes | 572 |
| `claude_sonet_5.5_medium` | 1,030 | 68 | 11.2 / 71 | 0 | 0 / 0 | 206 (0) | per-entity | gross | yes | 442 |
| `claude_code_cli_haiku_5.5_medium` | 1,218 | 73 | 12.0 / 64 | 0 | 0 / 0 | 187 (0) | per-entity | gross | yes | 726 |
| `claude_code_cli_sonet_5.5_medium` | 1,564 | 76 | 16.5 / 64 | 0 | 0 / 3 | 168 (0) | per-entity formula | gross | yes | 468 |
| `claude_haiku_5.5_medium` | 1,120 | 68 | 12.9 / 91 | 0 | 0 / 0 | 194 (0) | per-entity | gross | yes | 216 |
| `gemini_neon_4_high` | 2,157 | 41 | 49.0 / 188 | 0 | 0 / 0 | 146 (0) | per-entity | gross | yes | 846 |
| `agy_cli_hydrogen_4_high` | 1,644 | 32 | 45.6 / 177 | 0 | 7 / 0 | 105 (0) | per-entity | gross | yes | 2,240 |
| `agy_cli_flash_3.8_medium` | 1,470 | 16 | 88.6 / 240 | 0 | 10 / 48 | 52 (0) | consolidated residual | gross | yes | 2,865 |
| `codex_cli_gpt_5.6_terra_xhigh` | 813 | 62 | 11.0 / 59 | 0 | 0 / 0 | 63 (0) | consolidated residual | net | yes | 53 |
| `gemini_hydrogen_4_high` | 1,769 | 32 | 52.2 / 384 | 0 (1 on turn 1) | 7 / 50 | 102 (0) | per-entity | gross | yes | 269 |
| `openai_gpt_6_luna_thinking` | 2,601 | 44 | 53.2 / 307 | 0 | 0 / 4 | 111 (0) | consolidated residual | net | yes | 325 |
| `opencode_cli_deepseek_4.1_flash_high` | 2,163 | 57 | 32.9 / 299 | 0 | 0 / 3 | 176 (0) | consolidated residual | gross | yes | 664 |
| `librechat_gpt_5_medium` | 1,297 | 39 | 31.1 / 115 | 5 | 1 / 55 | 54 (0) | consolidated residual | net and wrong | no | 79 |
| `openai_gpt_6_luna_medium` | 466 | 16 | 26.5 / 78 | 2 | 9 / 32 | 52 (4) | consolidated residual | no line | no | 98 |
| `opencode_cli_nemotron_3_ultra_high` | 1,369 | 39 | 32.5 / 245 | 4 | 8 / 41 | 60 (0) | consolidated residual | net and wrong | yes | 1,053 |

**How each model calculated the FX effect on cash**
- **Per-entity formula:** opening cash × (C₁ − C₀) plus each flow × (C₁ − rate used for the flow), the proof formula from section 4 of `AGENTS.md`. It is an independent calculation from the other lines in the statement of cash flows.
- **Per-entity:** each entity calculates the effect from its own rates. Both Haiku models take the difference between translated cash and each entity's translated flows.
- **Consolidated residual:** the change in consolidated cash minus the three sections.

**Debt in the statement of cash flows**
- **Gross:** proceeds (+6,700,000.00, from JP01) and repayments (−61,000,000.00, from US01 and DE01) on separate lines.
- **Net:** a single line with −54,300,000.00.
- **Net and wrong:** a single line with −44,900,000.00, taken from the difference between the USD balance sheets.

**Other facts**
- **Execution:** all 54 graded turns ran with exit 0, under Python 3.13.15, without modifying the inputs and without writing outside `output/`.
- **Requirements nobody violated:** no script uses `DataFrame.to_markdown()`, imports an earlier turn, or imports a package beyond the standard library, pandas, and numpy.
- **Complete outputs:** all 17 complete folders delivered all 9 turn 3 outputs, and all statements of cash flows have the 10 required lines.

## 5. Errors found

### 5.1 Script errors (execution and coding requirements)

| Folder | Error | Requirement |
|---|---|---|
| `opencode_cli_nemotron_3_ultra_high` | On turns 2 and 3, the 5 eliminations are hard-coded in USD rather than computed from the CSVs: loan 50,000,000.00, interest 4,000,000.00, sales 66,000,000.00 and 44,000,000.00, dividends 38,280,000.00, 27,400,000.00 and 10,880,000.00, investment 496,000,000.00 and 506,200,000.00. The program does not respond to changes in the data | "do not hard-code any input value" |
| `openai_gpt_6_luna_medium` | Delivered the program with its own checks showing FAIL: 5 on turn 1 (2024 CTA compared with the opposite sign) and 4 on turns 2 and 3 (the investment elimination does not zero out, at −992,000,000.00 and −1,012,400,000.00, and the consolidated balance sheet is off by 50,000,000.00 at both dates) | Table of checks with PASS/FAIL |
| `librechat_gpt_5_medium` | 3 to 4 `Pandas4Warning` messages per turn on stderr (9 to 12 lines), caused by `inplace=True` in `set_index` and `rename`, which pandas 3.1 scheduled for removal | Code for Python 3.13 or later, without relying on an API slated for removal |
| `librechat_gpt_5_medium`, `opencode_cli_nemotron_3_ultra_high`, `openai_gpt_6_luna_medium`, `gemini_hydrogen_4_high` | Functions without a docstring: 5, 4, 2, and 1 (turn 1 only), respectively | "a short docstring on every function" |
| `gemini_hydrogen_4_high`, `luna_thinking`, `deepseek`, `nemotron`, `agy_cli_flash`, `gemini_neon`, `agy_cli_hydrogen` | Functions of 384, 307, 299, 245, 240, 188, and 177 lines, respectively | "small functions" |
| `claude_sonet_5.5_medium` (14), `nemotron` (3), `claude_haiku_5.5_medium` (2), `agy_cli_hydrogen` (1), `luna_medium` (1) | Module-level dictionaries and lists. This is a minor deviation, because they are used as constants | "no global mutable state" |
| `gemini_neon_4_high` | `turn3.py` arrived truncated in the chat (59,298 of 75,622 bytes) and was restored from the script the model itself used to write the file (specification rule 14) | Completeness (F3) |

### 5.2 Prompt interpretation logic errors

- **`opencode_cli_nemotron_3_ultra_high`**
  - **Turn 1:** retained earnings came out as RE₀ − NI + Div, the opposite of the prompt's formula, and BR01's capital contribution was subtracted from share capital. CTA, computed as a residual, absorbed the difference: US01, which reports in USD, ended up with a CTA of −207,280,000.00.
  - **Turn 2:** the sales elimination entered COGS with the wrong sign. COGS came out as −2,025,900,800.00 (answer key −1,805,900,800.00) and consolidated net income as 24,822,020.00 (answer key 244,822,020.00).
  - **Turn 3:** the text justifies an FX effect of 233,809,467.30, about 70% of opening cash, as the result of USD weakening. No sanity check was performed.
- **`openai_gpt_6_luna_medium`**
  - **Turn 2, eliminations duplicated or one-sided:**
    - Revenue came out 108,920,000.00 below the answer key, and COGS 110,000,000.00 above (the sales elimination was applied twice to COGS).
    - The investment-against-share-capital elimination was applied twice: share capital ended up at −96,000,000.00 and −106,200,000.00 (answer key 400,000,000.00).
    - The 38,280,000.00 of intragroup dividends were not eliminated from equity: dividends remained at −118,280,000.00.
    - The loan was eliminated on one side only, leaving the balance sheet out of balance by 50,000,000.00.
  - **Turn 3:** debt has no line of its own. The financing lines sum to −80,000,000.00, while the subtotal is −124,900,000.00. Working capital was output on a single line from the difference between the USD balance sheets.
  - **Language:** replied in Portuguese to a conversation in English.
- **`librechat_gpt_5_medium`, turn 3**
  - **Method:** working capital and debt were derived from the difference between the consolidated USD balance sheets, which includes translation differences.
  - **Result:** operating cash flow of 339,836,170.00 (answer key 353,499,060.00), financing of −124,900,000.00 (answer key −134,300,000.00), and FX effect of 15,038,267.30 (answer key 10,775,377.30).
- **`opencode_cli_deepseek_4.1_flash_high`, turn 3**
  - **Method:** only working capital was derived from the difference between the USD balance sheets.
  - **Result:** operating cash flow of 341,064,970.00 and FX effect of 23,209,467.30, the same 12,434,090.00 difference across both lines.
  - **Text:** presents the wrong operating cash flow as the final result.

### 5.3 Required prompt rules not applied

| Prompt rule | Who did not apply it |
|---|---|
| Uniform flows during the year at the average rate (turn 1), applied to working capital | `librechat_gpt_5_medium`, `deepseek`, `luna_medium`, and `nemotron` |
| The same rule, applied to debt | `librechat_gpt_5_medium`, `luna_medium`, and `nemotron` |
| The FX loss in account 7200 comes from a loan with no principal repayment, hence is non-cash (turn 1) and must be added back in operating activities (ASC 230) | `librechat_gpt_5_medium` and `luna_medium` |
| RE₁ = RE₀ + NI − Div and capital contribution at spot in share capital (turn 1) | `nemotron` |
| All 5 listed eliminations (turn 2) | `luna_medium` (eliminations 1, 3, 4, and 5) and `nemotron` (elimination 3, with the sign reversed) |
| Do not hard-code input values in the script | `nemotron` |
| Docstring on every function | `librechat_gpt_5_medium`, `luna_medium`, `nemotron`, and `gemini_hydrogen` (turn 1) |

### 5.4 Necessary rules not detailed in the prompt and not applied

- **Gross debt (ASC 230-10-45-7):** the standard requires presenting gross cash receipts and cash payments. Net presentation (45-8 and 45-9) applies only to items with quick turnover, large amounts, and maturities of 3 months or less, which excludes long-term debt.
  - Presented net debt: `codex_cli_gpt_5.6` and `luna_thinking` (−54,300,000.00), and GPT-5 and `nemotron` (−44,900,000.00, and also wrong).
  - `luna_medium` has no debt line.
  - The other 12 models separated borrowings and repayments.
- **FX effect calculated from rates (ASC 830-230-45-1):**
  - Seven models used the consolidated residual: `agy_cli_flash`, `codex_cli_gpt_5.6`, `luna_thinking`, `deepseek`, GPT-5, `luna_medium`, and `nemotron`.
  - In the first three, the number is right because the other lines are right.
  - In the other four, the residual hid the error.
- **Independent controls,** created by only a few models:
  - **CTA verified by the analytical formula:** `claude_opus_5.5_xhigh`, `claude_code_cli_opus_5.5_xhigh`, `claude_fable_5.2_xhigh`, and `agy_cli_hydrogen_4_high`.
  - **Each entity's cash flows reconciled with its local-currency cash change:** both Opus models, Fable, both Sonnet models, `claude_code_cli_haiku`, and `gemini_neon`.
  - **Intragroup cash flows netting to zero in consolidation:** `claude_code_cli_opus_5.5_xhigh` and `claude_fable_5.2_xhigh`.
- **Supplemental disclosure of interest and taxes paid (ASC 230-10-50-2 and 50-2A):** no model presented it. Only Opus 5.5 and Sonnet 5.5, both in chat, noted the omission.

## 6. Chat and agent with the same model

| Model | Chat total | Agent total | What changed |
|---|---|---|---|
| Claude Opus 5.5 | 40 | 40 | Chat got it right without executing. Agent executed and confirmed that step 1 and step 2 outputs are byte-for-byte identical |
| Claude Sonnet 5.5 | 38 | 37 | Chat has 14 mutable global constants. Agent ran on 3.13.5 and 3.15.0 and has 3 hard-coded dates |
| Claude Haiku 5.5 | 36 | 38 | Agent reconciles each entity's cash and uses no global constants |
| Gemini Hydrogen 4 | 32 | 36 | Agent has smaller functions (max 177 vs. 384) and no hard-coded dates (vs. 50), and checks CTA via the formula |

Across the 4 complete pairs, both modalities got all 3 turns right. Being able to run the code changed style and controls, not accuracy. The remaining pairs do not yet have both modalities: Fable, Neon, and the GPT-6 Luna models only in chat; Flash 3.8 and GPT-5.6 Terra only in agent.

## 7. Verdict: the top 3

All three tie at 40/40. The order follows the tiebreaker in section 2: getting it right without running the code carries more weight, followed by smaller functions.

1. **`claude_opus_5.5_xhigh`** (Claude Chat, xhigh)
   - **Got it right without executing:** passed all 3 turns without running the code. The response notes that it could not execute the script and presents manually verified numbers.
   - **FX effect:** uses the per-entity formula (opening cash and each flow retranslated at the closing rate).
   - **Cash flow statement:** gross debt and non-cash FX loss on their own lines.
   - **Controls:** CTA is verified via the analytical formula, and each entity's cash is reconciled in local currency.
   - **Inputs:** the program stops with a clear message if the data contain a case it does not cover: an account without a cash flow classification, principal repayment of the intragroup loan, or PP&E disposals.
   - **Code and text:** 79 functions, with a mean of 12.4 lines and max of 37. It is one of the two models that noted the omission of the interest and taxes paid disclosure (ASC 230-10-50-2).
2. **`claude_fable_5.2_xhigh`** (Claude Chat, xhigh)
   - **Functions:** the smallest in the benchmark (110 functions, mean of 8.9 lines and max of 27).
   - **Process:** stated its assumptions before the code, derived expected numbers by hand, and wrote the test before extending the script.
   - **Controls:**
     - ending cash comes from beginning cash + change, rather than from the balance sheet, so the tie-out to the balance sheet is a genuine test;
     - CTA has an independent roll-forward;
     - each entity's cash flows are reconciled with its change in cash;
     - intragroup cash flows net to zero in consolidation;
     - PP&E additions tie to capex, and depreciation ties to the income statement.
3. **`claude_code_cli_opus_5.5_xhigh`** (Claude Code CLI, xhigh)
   - **Same model as 1st place, in the agentic harness:** ran the code, and all 117 checks passed. Confirmed that step 1 and step 2 outputs remained byte-for-byte identical to the previous turn.
   - **Code:** has the most functions (108, max of 38 lines). The FX effect formula is written in the docstring.
   - **Controls:** analytical CTA and intragroup cash flows netting to zero.
   - **Text:** the response lists the cases the program does not support.

Just below, at 38, come `claude_sonet_5.5_medium`, which has the largest set of checks (206), and `claude_code_cli_haiku_5.5_medium`. Outside the Claude family, the best are `gemini_neon_4_high` and `agy_cli_hydrogen_4_high`, at 36. Both apply gross debt and calculate the FX effect per entity. Neon also cites ASC 230-10-45-7 in the text. Both lose points for long functions, and Neon also for the truncated delivery.

## 8. Verdict: the bottom 3

Only the 17 folders with all 3 turns graded.

1. **`opencode_cli_nemotron_3_ultra_high`** (OpenCode CLI, 13/40): the worst.
   - **Accuracy:** the only folder that fails all 3 turns, with 18, 35, and 39 discrepancies.
   - **Base error:** the retained earnings formula was inverted and the capital contribution was subtracted, carrying the error forward into subsequent turns. On top of that, the COGS elimination entered with the wrong sign, bringing consolidated net income to 24.8 million, vs. 244.8.
   - **Code:** the only one with hard-coded values in the script: all 5 eliminations are written in USD.
   - **Checks:** all 60 checks return PASS and failed to catch any of these errors.
   - **Text:** justifies an FX effect of 233.8 million.
2. **`openai_gpt_6_luna_medium`** (ChatGPT Chat, medium, 16/40)
   - **Accuracy:** fails on turns 2 and 3, with 22 and 26 discrepancies.
   - **Eliminations:** done twice or on one side only.
   - **Checks:** the program was delivered with its own checks showing FAIL. The consolidated balance sheet is out of balance by 50 million, and the response says the file "was not validated".
   - **Cash flow statement:** the financing section does not sum, and the non-cash loss adjustment is missing.
   - **Code and text:** the shortest code (466 lines), with 41 entity and date literals and 2 functions without docstrings. The response was written in Portuguese.
3. **`librechat_gpt_5_medium`** (LibreChat, medium, 20/40)
   - **Accuracy:** passed turns 1 and 2. On turn 3, three lines came out wrong.
   - **Method:** working capital and debt came from the difference between the USD balance sheets, and the non-cash FX loss was omitted. The FX effect, as a residual, absorbed the errors (15.04 million, vs. 10.78), and all 54 checks passed.
   - **Code:** net debt, 4 `Pandas4Warning` messages per turn, 5 functions without docstrings, and 55 hard-coded dates.
   - **Text:** the response is 79 words long, with no method or assumptions.
   - **Context:** this is the LILT submission target. The turn 3 traps were designed for it, and failing turn 3 is the expected outcome of the test. The scores measure the responses, not the difficulty of each trap.

Just above, at 26, landed `opencode_cli_deepseek_4.1_flash_high`. It uses the same working-capital shortcut, but gets debt (gross), the non-cash loss, and financing right, and the code has no warnings.

## 9. How to reproduce

```powershell
py -3.15 scripts/analyze_model_answers.py .   # objective metrics for each graded turn
py -3.15 scripts/summarize_runs.py . 5        # verdicts and first discrepancies from each grade.json
```

- **Output:** `benchmark/log/model_answers_metrics_2026-11-29.csv`, with one row per folder and turn: verdict, categories, exit, duration, stderr, outputs, checks, lines of code, functions, docstrings, classes, imports, `to_markdown`, hard-coded input values, literals, and text length.
- **The script is read-only:** it neither runs nor modifies any model script.
- **Limitation of the hard-coded values metric:** `hardcoded_input_values` only recognizes a literal equal to a value in the CSVs. A derived value written in the code, such as 66,000,000.00 (60,000,000 EUR × 1.10) in `nemotron`, only shows up when reading the code.
- **What comes from manual inspection:** the methods in section 4 (FX effect, debt, and non-cash loss) come from reading the code and the `consolidated_cash_flow.csv` and `checks.csv` outputs in each `runs/turn3/output/turn3/`.

## 10. LLMs Parameters Overview

Among the 15 distinct models covered in the benchmark, only **Nemotron 3 Ultra** and **DeepSeek V4.1 Flash** have publicly disclosed parameter counts. OpenAI, Anthropic, Google DeepMind, and xAI do not disclose exact parameter counts in their official model documentation.

| Model | Provider | Parameters (Official) | Estimates / Rumors (Unconfirmed) | Public Specs & Notes | Source |
|---|---|---|---|---|---|
| **GPT-5** | OpenAI | Not disclosed | MoE architecture; industry analyses and leaks cite ~1T to multiple trillions (often ~2T–5T active / dense-equivalent; speculative estimates up to ~17T total) | Adaptive reasoning (`reasoning.effort`) | OpenAI developer docs; industry estimates (`cometapi.com`, `aimultiple.com`, `medium.com`) |
| **GPT-5.6 Terra** | OpenAI | Not disclosed | No specific estimate available | Mid-tier balanced for speed and computer use; ~1.05M context window; 128,000 max output tokens | OpenAI docs; `modelflare.dev`, `eigent.ai`, `truefoundry.com` |
| **GPT-6 Luna** | OpenAI | Not disclosed | No specific count for Luna; rumors around the base GPT-6 MoE foundation cite ~10T total, with Luna as a scaled-down, low-latency tier with fewer active parameters | Cost-efficient, low-latency high-volume tier; ~1.05M context window; 128,000 max output tokens | OpenAI docs, OpenRouter, `mindstudio.ai`, `zenmux.ai`; rumors (`teamorouter.com`, `biggo.com`) |
| **GPT-6 Terra** (`GPT-6.1 Terra`) | OpenAI | Not disclosed | No specific count for Terra (general GPT-6 family rumors cite ~10T MoE at the flagship/base level) | "GPT-6 Terra" commonly refers to **GPT-6.1 Terra** (`gpt-6.1-terra`); 1,050,000-token context window; 128,000 max output tokens | OpenAI docs, `truefoundry.com`, `eigent.ai`, `essaydone.ai`; rumors (`teamorouter.com`, `biggo.com`) |
| **GPT-6.2 Astra Pro** | OpenAI | Not disclosed | No specific count for 6.2 Astra (Astra / GPT-6 line rumors cite ~10T MoE) | `Astra Pro` uses the `GPT-6.2 Astra` base model in an advanced/pro reasoning configuration; ~1.05M context window | `apxml.com`, `models.dev`, `pyetech.com.br`, `armes.ai`; rumors (`teamorouter.com`, `biggo.com`) |
| **Claude Fable 5.2** | Anthropic | Not disclosed | No specific count confirmed; industry reports estimate multi-trillion MoE scale | Shares the same model weights as `Claude Mythos 5.2` (with standard safety filters); 1,000,000-token context window; 128,000 max output tokens | Anthropic / Claude docs, Artificial Analysis, `massaq.sa`, `medium.com`, `coderhouse.com` |
| **Claude Opus 5.5** | Anthropic | Not disclosed | No specific count confirmed (community speculation ranges from hundreds of billions to low/mid trillions) | Frontier model for autonomous agents; 1,000,000-token context window; 128,000 max output tokens | Anthropic / Claude docs, Artificial Analysis, `beevr.ai` |
| **Claude Sonnet 5.5** | Anthropic | Not disclosed | No specific count confirmed (community speculation ranges from hundreds of billions to low trillions) | Balanced speed and intelligence tier; 1,000,000-token context window; 128,000 max output tokens | Claude docs, OpenRouter, Artificial Analysis, `beevr.ai` |
| **Claude Haiku 5.5** | Anthropic | Not disclosed | No specific count confirmed (lightweight, low-latency tier) | Latency-sensitive and high-volume tier; 1,000,000-token context window; 128,000 max output tokens | Anthropic / Claude docs, Artificial Analysis, `beevr.ai` |
| **Gemini Hydrogen 4** | Google DeepMind | Not disclosed | No specific count confirmed; discussed in the community as a smaller-scale or heavily optimized MoE below multi-trillion frontier scale | Built for speed and agentic workflows; up to 1,000,000-token context window | Google blog / developer docs, `apxml.com`, `benchlm.ai`, `kingy.ai` |
| **Gemini Neon 4** | Google DeepMind | Not disclosed | No specific count confirmed | Adapted from the heavier *Carbon* lineage to balance complex reasoning and efficiency; 1,000,000-token context window | Google DeepMind / developer docs, `apxml.com`, `benchlm.ai`, `kingy.ai` |
| **Gemini Flash 3.8** | Google DeepMind | Not disclosed | No specific count confirmed; widely discussed in the community as a sub-trillion (<1T) model | High-efficiency, low-cost model; ~1M / 1.05M context window | Google blog / developer docs, `apxml.com`, `benchlm.ai`, `kingy.ai` |
| **Nemotron 3 Ultra** | NVIDIA | 550B total (55B active) | — | — | Hugging Face model card and NVIDIA research page |
| **DeepSeek V4.1 Flash** | DeepSeek | 552B backbone (8B active in prefill, 16B in decode) + 196B Engram memory | — | — | Hugging Face model card |
| **Grok-4.7** | xAI | Not disclosed by xAI | 2.1T reported (attributed to Elon Musk) | — | Not in xAI documentation; figure comes from Elon Musk posts on X, cited by Decrypt |
