"""Audit Trail Agent — LangGraph workflow for fraud detection, compliance reporting, anomaly alerts.

Monitors expense, policy, and reimbursement events in real time,
applies ML anomaly detection rules, generates compliance reports,
and triggers alerts for suspicious activity.
"""

from typing import Optional

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from app.config import settings


class AuditTrailAgentState(TypedDict):
    """State schema for the Audit Trail Agent workflow."""
    event_id: Optional[str]
    entity_type: Optional[str]
    entity_id: Optional[str]
    event_data: dict

    # Anomaly detection
    anomaly_score: float
    anomaly_detected: bool
    anomaly_type: Optional[str]
    severity: Optional[str]
    anomaly_features: dict
    anomaly_description: Optional[str]

    # Rule evaluation
    rules_evaluated: int
    rules_triggered: list[dict]
    compliance_passed: bool

    # Compliance reporting
    report_generated: bool
    report_path: Optional[str]
    report_summary: Optional[str]

    # Alerting
    alert_sent: bool
    alert_channels: list[str]
    notification_recipients: list[str]

    # Resolution
    resolved: bool
    resolution_note: Optional[str]

    errors: list[str]


def record_event(state: AuditTrailAgentState) -> dict:
    """Node: Record the incoming event to the immutable audit log."""
    entity_type = state.get("entity_type", "unknown")
    entity_id = state.get("entity_id", "unknown")
    action = state.get("event_data", {}).get("action", "unknown")

    # In production: INSERT into audit_logs table
    return {
        "rules_evaluated": 0,
        "rules_triggered": [],
        "errors": [],
    }


def evaluate_compliance_rules(state: AuditTrailAgentState) -> dict:
    """Node: Run event through all active compliance and audit rules."""
    entity_type = state.get("entity_type", "")
    event_data = state.get("event_data", {})
    triggered = []

    # Rule 1: Check for high-value expenses
    amount = event_data.get("amount", 0)
    if isinstance(amount, (int, float)) and amount > 5000:
        triggered.append({
            "rule": "high_value_expense",
            "severity": "medium",
            "detail": f"Expense ${amount:.2f} exceeds $5,000 threshold",
        })

    # Rule 2: Check for rapid-fire submissions (potential fraud pattern)
    # In production: query recent submissions by user_id

    # Rule 3: Check for duplicate merchant + amount combos
    # In production: pgvector similarity search

    return {
        "rules_evaluated": len(triggered) if triggered else 1,
        "rules_triggered": triggered,
        "compliance_passed": len(triggered) == 0,
    }


def detect_anomalies(state: AuditTrailAgentState) -> dict:
    """Node: ML-based anomaly detection on the event and related entities."""
    triggered = state.get("rules_triggered", [])
    event_data = state.get("event_data", {})

    # Statistical check: flag if multiple rules fire
    anomaly_detected = len(triggered) >= 1
    score = min(len(triggered) * 0.3, 0.95)

    if anomaly_detected:
        anomaly_type = triggered[0]["rule"] if triggered else "unknown"
        severity_map = {"low": "low", "medium": "medium", "high": "high", "critical": "critical"}
        severity = severity_map.get(triggered[0].get("severity", "low"), "low")
        description = triggered[0].get("detail", "Anomaly detected by audit rules")
    else:
        anomaly_type = None
        severity = None
        description = None

    return {
        "anomaly_score": score,
        "anomaly_detected": anomaly_detected,
        "anomaly_type": anomaly_type,
        "severity": severity,
        "anomaly_features": {
            "rules_triggered_count": len(triggered),
            "amount": event_data.get("amount", 0),
        },
        "anomaly_description": description,
    }


def generate_compliance_report(state: AuditTrailAgentState) -> dict:
    """Node: Generate a compliance report for the event batch."""
    anomaly = state.get("anomaly_detected", False)
    entity_type = state.get("entity_type", "unknown")

    report_lines = [
        f"# Compliance Report — {entity_type}",
        f"",
        f"- **Anomaly Detected:** {'Yes' if anomaly else 'No'}",
        f"- **Anomaly Score:** {state.get('anomaly_score', 0):.2f}",
    ]

    if anomaly:
        report_lines.extend([
            f"- **Type:** {state.get('anomaly_type', 'N/A')}",
            f"- **Severity:** {state.get('severity', 'N/A')}",
            f"- **Description:** {state.get('anomaly_description', 'N/A')}",
        ])

    report_text = "\n".join(report_lines)
    report_path = f"/tmp/compliance_{state.get('entity_id', 'unknown')}.md"

    return {
        "report_generated": True,
        "report_path": report_path,
        "report_summary": report_text,
    }


def send_alert(state: AuditTrailAgentState) -> dict:
    """Node: Send alert notifications for detected anomalies."""
    anomaly = state.get("anomaly_detected", False)
    if not anomaly:
        return {"alert_sent": False}

    severity = state.get("severity", "low")
    channels = ["email"]
    if severity in ("high", "critical"):
        channels.append("slack")
        channels.append("sms")

    recipients = ["finance_admin@company.com"]
    if severity in ("high", "critical"):
        recipients.append("compliance_officer@company.com")

    # In production: send via notification service
    return {
        "alert_sent": True,
        "alert_channels": channels,
        "notification_recipients": recipients,
    }


def log_fraud_anomaly(state: AuditTrailAgentState) -> dict:
    """Node: Persist the fraud anomaly record to the database."""
    if not state.get("anomaly_detected"):
        return state

    # In production: INSERT into fraud_anomalies table
    return state


def build_audit_trail_agent_graph():
    """Build and compile the Audit Trail Agent LangGraph workflow."""
    workflow = StateGraph(AuditTrailAgentState)

    # Nodes
    workflow.add_node("record_event", record_event)
    workflow.add_node("evaluate_rules", evaluate_compliance_rules)
    workflow.add_node("detect_anomalies", detect_anomalies)
    workflow.add_node("generate_report", generate_compliance_report)
    workflow.add_node("send_alert", send_alert)
    workflow.add_node("log_anomaly", log_fraud_anomaly)

    # Edges
    workflow.set_entry_point("record_event")
    workflow.add_edge("record_event", "evaluate_rules")
    workflow.add_edge("evaluate_rules", "detect_anomalies")

    # Conditional: only generate report + alert if anomaly detected
    workflow.add_conditional_edges(
        "detect_anomalies",
        lambda state: (
            "report_and_alert"
            if state.get("anomaly_detected")
            else "end"
        ),
        {
            "report_and_alert": "generate_report",
            "end": END,
        },
    )

    workflow.add_edge("generate_report", "send_alert")
    workflow.add_edge("send_alert", "log_anomaly")
    workflow.add_edge("log_anomaly", END)

    audit_graph = workflow.compile(
        checkpointer=PostgresSaver.from_conn_string(
            settings.DATABASE_URL.replace("+asyncpg", "")
        )
    )
    return audit_graph


audit_trail_agent_graph = build_audit_trail_agent_graph()