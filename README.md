# AI Operations Agent for Crypto Support Tickets

Semi-autonomous support workflow for a crypto exchange. The agent triages tickets, calls operational tools, checks escalation policies, drafts responses, and keeps an audit trail for human review.

## Why This Project

CoinDCX is looking for interns who have built agent workflows, automated multi-step tasks, used tools, and experimented with autonomous execution. This project shows exactly that in an internal operations use case.

## What The Agent Can Do

- Classify support tickets as deposit, withdrawal, KYC, trade, account access, or general.
- Look up mock user profile, KYC status, risk level, wallet state, and transaction status.
- Decide whether the case can be drafted automatically or must be escalated.
- Draft a customer-ready support response.
- Show confidence, tools used, decision path, and JSON audit log.
- Preserve human oversight for high-risk or compliance-sensitive cases.

## Tools The Agent Uses

- `classify_ticket`: categorizes the ticket from the user message.
- `get_user_profile`: retrieves mock user name, KYC status, and risk level.
- `get_transaction_status`: retrieves mock deposit, withdrawal, or trade state.
- `policy_check`: decides if the agent should draft a reply or escalate.
- `draft_response`: writes a support response using the gathered context.
- `audit_log`: records ticket id, tool calls, decision, and reason.

## Architecture

```mermaid
flowchart TD
    A["Support Ticket"] --> B["Triage Agent"]
    B --> C["Tool Router"]
    C --> D["User Profile Tool"]
    C --> E["Transaction Status Tool"]
    C --> F["Policy Check Tool"]
    D --> G["Resolution Planner"]
    E --> G
    F --> G
    G --> H{"Risky or Compliance Case?"}
    H -->|Yes| I["Escalate To Human"]
    H -->|No| J["Draft Response"]
    I --> K["Audit Log"]
    J --> K
```

## Screenshot

![AI Ops Support Agent Screenshot](assets/screenshot.png)

## Demo

Suggested 2-minute Loom structure:

1. Show the role fit: "This is an AI-first internal workflow for a crypto exchange."
2. Select a missing deposit ticket and run the agent.
3. Explain the tool calls: classification, user lookup, transaction lookup, policy check.
4. Show the drafted response and audit log.
5. Select a compliance-review withdrawal and show escalation.
6. Close with the maturity point: "The agent does not blindly respond to risky cases."

Full script: [docs/loom_script.md](docs/loom_script.md)

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Example Tickets

The sample dataset is in `data/sample_tickets.csv`.

## Limitations

- Uses mock operational data instead of a real exchange backend.
- Uses deterministic classification in the starter version; the next version can swap this for an LLM classifier with Pydantic output.
- Does not send real support replies; it intentionally keeps a human approval step.
- Policy rules are simplified and should be reviewed by compliance or support leads before production use.

## Future Improvements

- Add LLM-based structured ticket classification.
- Store audit logs in SQLite or Postgres.
- Add human approval buttons and status tracking.
- Add memory for repeat user issues.
- Add retrieval over internal help-center policies.

## Resume Bullets

- Built a semi-autonomous AI operations agent that triages crypto exchange support tickets, calls internal data tools, applies escalation policies, and drafts customer responses.
- Implemented tool-using agent workflows with structured outputs, audit logs, and human-in-the-loop approval for compliance-sensitive cases.
- Designed a Streamlit demo dashboard showing agent reasoning, tool calls, confidence scores, and final resolution decisions.
