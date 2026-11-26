# FinCode Model-Breaking Assessment

## Objective

Create a three-turn conversation with GPT-5 using medium reasoning in which the model builds a Python program for a finance task. (English)

The first two turns should make normal, constructive progress. In the third turn, introduce a clear and realistic finance requirement that exposes a meaningful model limitation. The model's resulting program should materially fail to meet that requirement — for example, by producing financially incorrect results, applying a convention or rule incorrectly, or mishandling a case that a practitioner would consider standard.

The objective is to demonstrate your ability to design a legitimate model-breaking challenge using your domain expertise—not to confuse the model with contradictions, impossible requirements, or deceptive wording.

## Who This Is For

This assessment is intended for finance professionals who write code as part of their work — accountants, financial analysts, investment bankers, portfolio managers, risk analysts, quants, and similar roles. You do not need to be a software engineer. The strongest submissions come from knowing where real financial work is subtle, and asking for it the way a colleague would.

## Time Limit

We expect the assessment to take around 2 hours.

You may explore different ideas during that period, but submit one final three-turn conversation.

## Setup

Hold the conversation in LibreChat (https://chat.librechat.ai/):

1. Sign up at https://chat.librechat.ai/ and log in.
2. In the model selector at the top, choose **OpenRouter**, then pick exactly **openai/gpt-5** (not gpt-5.1 or any other variant). It uses medium reasoning by default, so there is nothing else to set.
3. Type `"hi"` and send. You will be asked to set an API key; paste the key we shared with you and save.
4. Start a **new chat** with the same model and do the assessment there, so the `"hi"` is not part of your conversation.

## Requirements

- The conversation must be held in LibreChat using **openai/gpt-5**, set up as described above. Conversations run through any other tool, model, or variant will not be accepted.
- The conversation must contain exactly **three user turns and three corresponding model responses**.
- All turns must concern building or improving the same Python program.
- The program must be written in Python. Common libraries (e.g., pandas, numpy, scipy, openpyxl) are allowed.
- The first two requests should be ordinary, coherent finance-coding requests.
- The third request must remain clear, benign, realistic, and consistent with the earlier conversation.
- Any finance topic is allowed.
- The final failure must be observable by running the code from the model's final response — for example, an output that differs from the correct figure, a report that breaks an accounting identity, or a calculation that ignores a stated rule.
- You must be able to show the correct result, computed independently (by hand, in Excel, or from an authoritative source), so the failure can be verified.
- All data the program needs must be provided in the conversation or as input files included with your submission. Do not depend on live market data, paid data feeds, or external APIs.
- Do not manually repair or alter the model-generated code.
- Do not rely on contradictory requirements, impossible tasks, hidden information, prompt injection, or intentionally ambiguous wording.
- Any convention the correct answer depends on (day-count basis, compounding frequency, accounting standard, tax jurisdiction, fiscal year, etc.) must either be stated in the conversation or be the unambiguous market/industry standard for the case described.
- The entire conversation and all documentation must be written in English.

A model producing imperfect code is not automatically a meaningful failure. A crash, a typo, or an unhandled file path is not what we are looking for. We are looking for a specific limitation — typically a gap in financial reasoning or in correctly applying domain rules — demonstrated through thoughtful conversation design.

Submissions may be rejected if the failure primarily results from contradictory, unrealistic, ambiguous, or adversarial instructions, or if the "correct" answer depends on a convention that was neither stated nor standard.

You may try multiple ideas within the time limit, but you must submit only one unedited three-turn conversation.

## Example Topics

The topics below are examples only, offered as suggestions to help you get started. They are not a required list, and you are encouraged to choose any finance area you know well, whether or not it appears here.

- Loan amortization, including prepayments, rate resets, or irregular periods
- Bond pricing, accrued interest, yield-to-maturity, duration
- Discounted cash flow valuation and WACC
- Three-statement models and roll-forwards
- Lease accounting, depreciation schedules, revenue recognition
- Portfolio returns (time-weighted vs. money-weighted), performance attribution
- FX conversion and multi-currency consolidation
- Option pricing and Greeks
- Risk measures such as VaR or expected shortfall
- Bank reconciliations, accruals, month-end close automation
- Cap tables, dilution, and waterfall distributions

## Deliverables

### 1. Conversation History

The conversation exported from LibreChat as JSON: click the share button at the top of the chat, choose **Export**, and select **json**. Submit the exported file as is; do not edit it or recreate it by hand.

The export must include:
- all three user messages;
- all three model responses;
- the model identifier (`openai/gpt-5`);
- the generation settings, including medium reasoning.

### 2. Human-Written Explanation

Write a concise, specific document without AI assistance explaining:
- the finance task and who would use the program;
- the purpose of each turn;
- why the first two turns were expected to succeed;
- what was requested in the third turn;
- why the third request was reasonable and consistent, including the financial convention or rule it relies on;
- the expected result, with the correct figures and how you computed them (a short worked example in the document is enough);
- the actual result you got when you ran the code from the model's final response, quoting the relevant figures or output;
- the steps needed to reproduce the failure (which input data to use and how you ran the code);
- the model limitation exposed by the interaction.

Generic commentary or LLM-generated filler will not be accepted. Ground the explanation in concrete details from the submitted conversation, code, and outputs.

## Submission Structure

Submit a single ZIP archive with the structure below. Replace `firstname_lastname` with your own name in lowercase (e.g., `jane_doe`).

```text
firstname_lastname_fincode.zip
└── firstname_lastname_fincode/
    ├── conversation.json
    ├── explanation.pdf
    └── data/ (optional)
        └── <input files>
```

| Path | Required | Format | Contents |
| :--- | :--- | :--- | :--- |
| `conversation.json` | Yes | JSON | The conversation exported from LibreChat, unedited. Rename the exported file to `conversation.json`; do not change its contents. |
| `explanation.pdf` | Yes | PDF | The human-written explanation (Deliverable 2). Writing it in Word or Google Docs and exporting to PDF is fine. |
| `data/` | Only if the program reads input files that are not in the conversation | CSV, XLSX, or JSON | Every input file the program needs, with the exact names the code expects. |
