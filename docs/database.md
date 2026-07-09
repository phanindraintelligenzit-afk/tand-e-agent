# Database Schema

## Core Tables

| Table | Purpose |
|-------|---------|
| `companies` | Multi-tenant company configuration |
| `users` | Employees, managers, admins |
| `expenses` | Core expense records (financial + classification) |
| `receipts` | OCR-processed receipt images |
| `policies` | Configurable policy rules |
| `expense_policy_checks` | Policy evaluation audit |
| `approval_workflows` | Approval chain configuration |
| `expense_approvals` | Individual approval decisions |
| `trips` | Travel requests |
| `travel_bookings` | Flights, hotels, cars |
| `reimbursements` | Payment batches |
| `expense_reimbursements` | Expense → reimbursement linking |
| `payment_transactions` | Individual payment attempts |
| `audit_logs` | Immutable audit trail |
| `fraud_anomalies` | ML/rule-detected anomalies |
| `integrations` | ERP/payment gateway connections |
| `agent_states` | LangGraph persistence |
| `sessions` | Refresh token storage |
| `api_keys` | Programmatic access keys |