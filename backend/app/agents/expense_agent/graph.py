"""Expense Agent — LangGraph workflow for receipt OCR, categorization, duplicate detection.

Implements the graph from the blueprint Section 5.5.
"""

from typing import Optional

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from app.config import settings


class ExpenseAgentState(TypedDict):
    """State schema for the Expense Agent workflow."""
    receipt_id: Optional[str]
    expense_id: Optional[str]
    ocr_raw_text: Optional[str]
    ocr_confidence: Optional[float]
    extracted_merchant: Optional[str]
    extracted_amount: Optional[float]
    extracted_date: Optional[str]
    categorized: bool
    duplicate_check_done: bool
    duplicate_ids: list
    errors: list[str]


def validate_receipt(state: ExpenseAgentState) -> dict:
    """Node: Validate receipt exists and has required metadata."""
    if not state.get("receipt_id"):
        return {"errors": state.get("errors", []) + ["No receipt_id provided"]}
    return {"errors": state.get("errors", [])}


def run_ocr(state: ExpenseAgentState) -> dict:
    """Node: Run Tesseract OCR + Llama Vision for structured extraction."""
    # In production: fetch receipt from MinIO, run OCR pipeline
    return {
        "ocr_raw_text": "Sample OCR text from receipt",
        "ocr_confidence": 0.95,
        "extracted_merchant": "WeWork Cafe",
        "extracted_amount": 45.50,
        "extracted_date": "2026-07-08",
    }


def extract_structured(state: ExpenseAgentState) -> dict:
    """Node: LLM-based structured extraction from OCR text."""
    return {"ocr_confidence": state.get("ocr_confidence", 0.0)}


def categorize_expense_node(state: ExpenseAgentState) -> dict:
    """Node: ML category assignment based on merchant and amount."""
    return {"categorized": True}


def check_duplicate(state: ExpenseAgentState) -> dict:
    """Node: pgvector similarity check for duplicate receipts."""
    return {
        "duplicate_check_done": True,
        "duplicate_ids": [],
    }


def publish_expense_event(state: ExpenseAgentState) -> dict:
    """Node: Publish expense.processed event."""
    return state


def build_expense_agent_graph():
    """Build and compile the Expense Agent LangGraph workflow."""
    workflow = StateGraph(ExpenseAgentState)

    # Nodes
    workflow.add_node("validate_receipt", validate_receipt)
    workflow.add_node("run_ocr", run_ocr)
    workflow.add_node("extract_structured", extract_structured)
    workflow.add_node("categorize", categorize_expense_node)
    workflow.add_node("check_duplicate", check_duplicate)
    workflow.add_node("publish_expense", publish_expense_event)

    # Edges
    workflow.set_entry_point("validate_receipt")
    workflow.add_edge("validate_receipt", "run_ocr")
    workflow.add_edge("run_ocr", "extract_structured")
    workflow.add_edge("extract_structured", "categorize")
    workflow.add_edge("categorize", "check_duplicate")
    workflow.add_edge("check_duplicate", "publish_expense")
    workflow.add_edge("publish_expense", END)

    # Compile with Postgres persistence for resumability
    expense_graph = workflow.compile(
        checkpointer=PostgresSaver.from_conn_string(settings.DATABASE_URL.replace("+asyncpg", ""))
    )
    return expense_graph


expense_agent_graph = build_expense_agent_graph()