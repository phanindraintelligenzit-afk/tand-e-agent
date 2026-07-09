# Security Guide

## Authentication
- JWT-based with HS256 signing
- Access tokens: 15 min expiry
- Refresh tokens: 7 day expiry
- BCrypt password hashing

## Authorization (RBAC)
6 roles with hierarchical permissions:
- `employee`: Own expenses, trips
- `manager`: Team approvals, reports
- `finance_admin`: Policies, reimbursements
- `super_admin`: Full system access
- `auditor`: Read-only audit access
- `api_key`: Programmatic scoped access

## Data Protection
- TLS for all external communication
- Receipt content hashing (SHA-256)
- Presigned URLs with 15-min expiry
- Soft-delete for all entities