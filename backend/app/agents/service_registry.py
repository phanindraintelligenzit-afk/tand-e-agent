"""Service registry for agent discovery."""

from enum import Enum


class AgentService(str, Enum):
    EXPENSE_AGENT = "expense-agent"
    TRAVEL_BOOKING_AGENT = "travel-booking-agent"
    POLICY_ENFORCEMENT_AGENT = "policy-enforcement-agent"
    REIMBURSEMENT_AGENT = "reimbursement-agent"
    AUDIT_TRAIL_AGENT = "audit-trail-agent"


SERVICE_MAP = {
    AgentService.EXPENSE_AGENT: {
        "grpc_port": 50051,
        "events_published": ["receipt.parsed", "expense.categorized"],
        "events_subscribed": ["receipt.uploaded", "expense.created"],
    },
    AgentService.POLICY_ENFORCEMENT_AGENT: {
        "grpc_port": 50052,
        "events_published": ["policy.check.completed", "expense.flagged"],
        "events_subscribed": ["expense.created", "expense.categorized"],
    },
    AgentService.TRAVEL_BOOKING_AGENT: {
        "grpc_port": 50053,
        "events_published": ["trip.booked", "trip.price_alert"],
        "events_subscribed": ["trip.created"],
    },
    AgentService.REIMBURSEMENT_AGENT: {
        "grpc_port": 50054,
        "events_published": ["reimbursement.batch.created", "reimbursement.completed"],
        "events_subscribed": ["expense.approved"],
    },
    AgentService.AUDIT_TRAIL_AGENT: {
        "grpc_port": 50055,
        "events_published": ["fraud.anomaly.detected"],
        "events_subscribed": [
            "expense.created", "receipt.parsed", "policy.check.completed",
            "expense.approved", "reimbursement.completed", "trip.booked",
        ],
    },
}
