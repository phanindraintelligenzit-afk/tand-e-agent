"""Seed data for development environment.

Run: python scripts/seed_data.py
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.dependencies import async_session_factory, init_db
from app.core.security import get_password_hash
from app.models.company import Company
from app.models.user import User
from app.models.policy import Policy


async def seed():
    await init_db()
    async with async_session_factory() as session:
        # Create default company
        company = Company(name="Acme Corp", slug="acme-corp", tier="open_source")
        session.add(company)
        await session.flush()

        # Create users
        users_data = [
            {"email": "admin@acme.com", "full_name": "Admin User", "role": "super_admin", "level": "exec"},
            {"email": "manager@acme.com", "full_name": "Manager User", "role": "manager", "level": "senior"},
            {"email": "employee@acme.com", "full_name": "Employee User", "role": "employee", "level": "mid"},
        ]
        users = []
        for u in users_data:
            user = User(
                company_id=company.id,
                email=u["email"],
                full_name=u["full_name"],
                password_hash=get_password_hash("password123"),
                role=u["role"],
                level=u["level"],
            )
            session.add(user)
            await session.flush()
            users.append(user)

        # Create sample policies
        policies_data = [
            {
                "name": "Meal Per Diem - Domestic",
                "policy_type": "spending_limit",
                "conditions": {"max_amount": 75.00, "max_daily": 150.00, "requires_receipt": True},
                "scope": {"categories": ["meals", "entertainment"], "regions": ["US"], "employee_levels": ["junior", "mid", "senior"]},
                "action": {"on_violation": "flag_for_approval", "escalation_to": "manager"},
                "priority": 100,
            },
            {
                "name": "Hotel Per Night",
                "policy_type": "spending_limit",
                "conditions": {"max_amount": 350.00, "requires_receipt": True, "requires_pre_approval": True},
                "scope": {"categories": ["travel_hotel"], "regions": ["US"], "employee_levels": ["junior", "mid"]},
                "action": {"on_violation": "require_pre_approval"},
                "priority": 90,
            },
        ]
        for p in policies_data:
            policy = Policy(
                company_id=company.id,
                created_by=users[0].id,
                **p,
            )
            session.add(policy)

        await session.commit()
        print("✅ Seed data created:")
        print(f"   Company: {company.name}")
        for u in users:
            print(f"   User: {u.email} / password123 (role: {u.role})")


if __name__ == "__main__":
    asyncio.run(seed())