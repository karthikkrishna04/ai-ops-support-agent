from dataclasses import dataclass
from pathlib import Path
import csv
import json
import streamlit as st


DATA_PATH = Path(__file__).parent / "data" / "sample_tickets.csv"


MOCK_USERS = {
    "U1001": {"name": "Aarav", "kyc": "verified", "risk": "low"},
    "U1002": {"name": "Diya", "kyc": "verified", "risk": "medium"},
    "U1003": {"name": "Kabir", "kyc": "rejected", "risk": "low"},
    "U1004": {"name": "Meera", "kyc": "verified", "risk": "low"},
    "U1005": {"name": "Rohan", "kyc": "verified", "risk": "high"},
}

MOCK_TRANSACTIONS = {
    "U1001": {"type": "deposit", "asset": "BTC", "status": "pending_confirmations", "confirmations": 1, "required": 3},
    "U1002": {"type": "withdrawal", "asset": "INR", "status": "compliance_review", "eta": "24 hours"},
    "U1004": {"type": "trade", "asset": "ETH/INR", "status": "filled", "note": "Market order executed across multiple price levels."},
}


@dataclass
class AgentDecision:
    ticket_type: str
    tools_used: list[str]
    decision: str
    confidence: float
    response: str
    audit_log: dict


def load_tickets() -> list[dict]:
    with DATA_PATH.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def classify_ticket(message: str) -> str:
    text = message.lower()
    if "deposit" in text:
        return "deposit"
    if "withdrawal" in text:
        return "withdrawal"
    if "kyc" in text or "verification" in text:
        return "kyc"
    if "order" in text or "market" in text or "trade" in text:
        return "trade"
    if "access" in text or "phone" in text:
        return "account_access"
    return "general"


def get_user_profile(user_id: str) -> dict:
    return MOCK_USERS.get(user_id, {"name": "User", "kyc": "unknown", "risk": "unknown"})


def get_transaction_status(user_id: str) -> dict:
    return MOCK_TRANSACTIONS.get(user_id, {"status": "not_found"})


def policy_check(ticket_type: str, user: dict, transaction: dict) -> tuple[str, str]:
    if user["risk"] == "high":
        return "escalate", "High-risk account requires human review."
    if transaction.get("status") == "compliance_review":
        return "escalate", "Transaction is under compliance review."
    if ticket_type == "account_access":
        return "escalate", "Account access changes require identity verification."
    return "draft_response", "Low-risk ticket can be handled with a drafted response."


def draft_response(ticket_type: str, user: dict, transaction: dict, decision: str, reason: str) -> str:
    if decision == "escalate":
        return (
            f"Hi {user['name']}, thanks for reaching out. Your case needs review by our support team. "
            f"Reason: {reason} We have escalated this ticket and will update you after verification."
        )
    if ticket_type == "deposit":
        return (
            f"Hi {user['name']}, your deposit is currently pending blockchain confirmations. "
            f"It has {transaction.get('confirmations')} of {transaction.get('required')} required confirmations."
        )
    if ticket_type == "kyc":
        return (
            f"Hi {user['name']}, your KYC status is currently {user['kyc']}. "
            "Please re-upload a clear document image with matching profile details."
        )
    if ticket_type == "trade":
        return (
            f"Hi {user['name']}, your market order was filled successfully. "
            "Market orders may execute across multiple price levels, so the final average price can vary."
        )
    return f"Hi {user['name']}, we reviewed your request and prepared the next steps for support follow-up."


def run_agent(ticket: dict) -> AgentDecision:
    ticket_type = classify_ticket(ticket["message"])
    user = get_user_profile(ticket["user_id"])
    transaction = get_transaction_status(ticket["user_id"])
    decision, reason = policy_check(ticket_type, user, transaction)
    response = draft_response(ticket_type, user, transaction, decision, reason)
    tools_used = ["classify_ticket", "get_user_profile", "get_transaction_status", "policy_check"]

    audit_log = {
        "ticket_id": ticket["ticket_id"],
        "user_id": ticket["user_id"],
        "ticket_type": ticket_type,
        "user_risk": user["risk"],
        "transaction_status": transaction.get("status"),
        "decision": decision,
        "reason": reason,
        "tools_used": tools_used,
    }

    return AgentDecision(
        ticket_type=ticket_type,
        tools_used=tools_used,
        decision=decision,
        confidence=0.86 if decision == "draft_response" else 0.72,
        response=response,
        audit_log=audit_log,
    )


st.set_page_config(page_title="AI Ops Support Agent", layout="wide")
st.title("AI Operations Agent for Crypto Support Tickets")

tickets = load_tickets()
selected = st.selectbox("Select ticket", tickets, format_func=lambda row: f"{row['ticket_id']} - {row['message'][:60]}")

left, right = st.columns([1, 1])

with left:
    st.subheader("Ticket")
    st.write(selected)

if st.button("Run Agent"):
    result = run_agent(selected)
    with right:
        st.subheader("Agent Decision")
        st.metric("Ticket Type", result.ticket_type)
        st.metric("Decision", result.decision)
        st.metric("Confidence", f"{result.confidence:.0%}")
        st.write("Tools used:", ", ".join(result.tools_used))

    st.subheader("Draft Response")
    st.write(result.response)

    st.subheader("Audit Log")
    st.code(json.dumps(result.audit_log, indent=2), language="json")

