"""Reimbursement Agent — LangGraph workflow for payment orchestration, ERP sync, batch processing.

Orchestrates the end-to-end reimbursement lifecycle: batch creation,
payment gateway processing, ERP journal sync, and notification.
"""

from typing import Optional

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from app.config import settings


class ReimbursementAgentState(TypedDict):
    """State schema for the Reimbursement Agent workflow."""
    reimbursement_id: Optional[str]
    batch_name: Optional[str]
    company_id: Optional[str]
    user_id: Optional[str]

    # Expense items in batch
    expense_ids: list[str]
    total_amount: float
    currency: str

    # Payment processing
    payment_method: str
    payment_gateway: Optional[str]
    gateway_transaction_id: Optional[str]
    gateway_response: Optional[dict]
    payment_status: Optional[str]

    # ERP sync
    erp_synced: bool
    erp_journal_id: Optional[str]
    erp_sync_status: Optional[str]

    # Batch processing
    batch_status: str
    items_processed: int
    items_total: int
    processing_log: list[str]

    # Completion
    completed: bool
    errors: list[str]


def validate_expenses_batch(state: ReimbursementAgentState) -> dict:
    """Node: Validate that all expenses are approved and not already reimbursed."""
    expense_ids = state.get("expense_ids", [])
    if not expense_ids:
        return {"errors": state.get("errors", []) + ["No expense IDs provided"]}

    # In production: query DB to verify status
    return {
        "items_total": len(expense_ids),
        "items_processed": 0,
        "processing_log": [f"Validated {len(expense_ids)} expenses"],
    }


def calculate_totals(state: ReimbursementAgentState) -> dict:
    """Node: Calculate total and net amounts (with fee deductions)."""
    total = state.get("total_amount", 0.0)
    fee_amount = round(total * 0.015, 2)  # 1.5% processing fee
    net = round(total - fee_amount, 2)

    return {
        "total_amount": total,
        "processing_log": state.get("processing_log", []) + [
            f"Total: ${total:.2f}, Fees: ${fee_amount:.2f}, Net: ${net:.2f}"
        ],
    }


def select_payment_route(state: ReimbursementAgentState) -> dict:
    """Node: Determine the optimal payment method based on amount, currency, and employee location."""
    total = state.get("total_amount", 0.0)
    method = state.get("payment_method", "ach")

    # Route logic
    if total > 10000:
        method = "wire"
    elif total < 100:
        method = "expense_card"

    gateway_map = {
        "ach": "stripe",
        "wire": "swift",
        "expense_card": "marqeta",
        "payroll_integration": "bamboo_hr",
        "check": "manual",
        "manual": "manual",
    }

    return {
        "payment_method": method,
        "payment_gateway": gateway_map.get(method, "stripe"),
    }


def process_payment(state: ReimbursementAgentState) -> dict:
    """Node: Execute payment via the selected gateway."""
    gateway = state.get("payment_gateway", "stripe")
    total = state.get("total_amount", 0.0)
    log = state.get("processing_log", [])

    # In production: call gateway API
    reimb_id = state.get("reimbursement_id", "")
    tx_id = "TXN-{:06d}".format(hash(f"{gateway}:{total}:{reimb_id}") % 1000000)

    return {
        "gateway_transaction_id": tx_id,
        "payment_status": "settled",
        "gateway_response": {
            "gateway": gateway,
            "transaction_id": tx_id,
            "amount": total,
            "status": "settled",
            "timestamp": "2026-07-09T12:00:00Z",
        },
        "processing_log": log + [f"Payment of ${total:.2f} via {gateway} — TXN {tx_id}"],
    }


def sync_to_erp(state: ReimbursementAgentState) -> dict:
    """Node: Create journal entries in the ERP system."""
    log = state.get("processing_log", [])
    journal_id = f"JE-{hash(str(state.get('reimbursement_id', ''))) % 100000:05d}"

    # In production: POST journal entry to ERP API
    return {
        "erp_synced": True,
        "erp_journal_id": journal_id,
        "erp_sync_status": "synced",
        "processing_log": log + [f"ERP journal {journal_id} created"],
    }


def send_notifications(state: ReimbursementAgentState) -> dict:
    """Node: Notify employee of completed reimbursement."""
    log = state.get("processing_log", [])
    return {
        "processing_log": log + [
            f"Notification sent to user {state.get('user_id', 'unknown')}"
        ],
    }


def mark_batch_complete(state: ReimbursementAgentState) -> dict:
    """Node: Mark the reimbursement batch as completed."""
    return {
        "batch_status": "completed",
        "items_processed": state.get("items_total", 0),
        "completed": True,
    }


def build_reimbursement_agent_graph():
    """Build and compile the Reimbursement Agent LangGraph workflow."""
    workflow = StateGraph(ReimbursementAgentState)

    # Nodes
    workflow.add_node("validate_batch", validate_expenses_batch)
    workflow.add_node("calculate_totals", calculate_totals)
    workflow.add_node("select_route", select_payment_route)
    workflow.add_node("process_payment", process_payment)
    workflow.add_node("sync_erp", sync_to_erp)
    workflow.add_node("send_notifications", send_notifications)
    workflow.add_node("mark_complete", mark_batch_complete)

    # Edges
    workflow.set_entry_point("validate_batch")
    workflow.add_edge("validate_batch", "calculate_totals")
    workflow.add_edge("calculate_totals", "select_route")
    workflow.add_edge("select_route", "process_payment")
    workflow.add_edge("process_payment", "sync_erp")
    workflow.add_edge("sync_erp", "send_notifications")
    workflow.add_edge("send_notifications", "mark_complete")
    workflow.add_edge("mark_complete", END)

    reimb_graph = workflow.compile(
        checkpointer=PostgresSaver.from_conn_string(
            settings.DATABASE_URL.replace("+asyncpg", "")
        )
    )
    return reimb_graph


reimbursement_agent_graph = build_reimbursement_agent_graph()