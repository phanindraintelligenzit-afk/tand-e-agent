"""Policy Enforcement Agent — LangGraph workflow for policy checks and approval routing.

Implements human-in-the-loop pattern from blueprint Section 5.6.
"""

from typing import Optional

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from app.config import settings


class PolicyAgentState(TypedDict):
    """State schema for the Policy Enforcement Agent."""
    expense_id: Optional[str]
    policy_id: Optional[str]
    violations: list
    passed: bool
    requires_approval: bool
    approval_chain: list[str]
    auto_approved: bool
    approved: bool
    rejected: bool
    next_approver: Optional[str]
    decision: Optional[str]
    errors: list[str]


def check_policy_rules(state: PolicyAgentState) -> dict:
    """Node: Run expense through all active policy rules."""
    # In production: query active policies and evaluate conditions
    return {
        "violations": [],
        "passed": True,
        "requires_approval": False,
        "auto_approved": True,
    }


def send_approval_request(state: PolicyAgentState) -> dict:
    """Node: Send approval request to manager via notification."""
    # In production: send email + WebSocket notification
    return state


def process_approval_decision(state: PolicyAgentState) -> dict:
    """Node: Process the manager's approval decision."""
    return state


def escalate_to_next_approver(state: PolicyAgentState) -> dict:
    """Node: Escalate to next approver if current approver times out."""
    return state


def build_policy_agent_graph():
    """Build and compile the Policy Enforcement Agent workflow with human-in-loop."""
    workflow = StateGraph(PolicyAgentState)

    workflow.add_node("check_policy", check_policy_rules)
    workflow.add_node("notify_approver", send_approval_request)
    workflow.add_node("process_decision", process_approval_decision)
    workflow.add_node("escalate", escalate_to_next_approver)

    workflow.set_entry_point("check_policy")

    # Auto-approve path vs. human review
    workflow.add_conditional_edges(
        "check_policy",
        lambda state: "approve" if state.get("auto_approved") else "interrupt",
        {
            "approve": END,
            "interrupt": "notify_approver",
        },
    )

    workflow.add_edge("notify_approver", "process_decision")
    workflow.add_conditional_edges(
        "process_decision",
        lambda state: "end" if state.get("approved") else "escalate" if state.get("next_approver") else "reject",
        {
            "end": END,
            "escalate": "notify_approver",
            "reject": END,
        },
    )

    policy_graph = workflow.compile(
        checkpointer=PostgresSaver.from_conn_string(settings.DATABASE_URL.replace("+asyncpg", ""))
    )
    return policy_graph


policy_agent_graph = build_policy_agent_graph()