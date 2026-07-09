"""Tests for policy API endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_validate_policy(client: AsyncClient, auth_headers: dict):
    payload = {
        "amount": 45.50,
        "category": "meals",
        "currency": "USD",
        "employee_level": "junior",
        "region": "US",
    }
    resp = await client.post("/api/v1/policies/validate", json=payload, headers=auth_headers)
    assert resp.status_code in (200, 401)


@pytest.mark.asyncio
async def test_list_policies(client: AsyncClient, auth_headers: dict):
    resp = await client.get("/api/v1/policies", headers=auth_headers)
    assert resp.status_code in (200, 401)
