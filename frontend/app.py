"""T&E Agent - Streamlit Frontend (MVP).

Quick-launch frontend for expense management, policy editor,
approval workflow, and reimbursement dashboard.
"""

import json
import os
from datetime import date
from typing import Optional

import httpx
import streamlit as st
from streamlit.runtime.scriptrunner import get_script_run_ctx

# ── Configuration ──
API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
API_URL = f"{API_BASE}/api/v1"

st.set_page_config(
    page_title="T&E Agent - Expense Management",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session State ──
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# ── API Client ──
def api_client():
    """Return an authenticated HTTPX client."""
    headers = {"Content-Type": "application/json"}
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    return httpx.Client(base_url=API_URL, headers=headers, timeout=30)


# ── Authentication ──
def login(email: str, password: str) -> bool:
    try:
        with api_client() as client:
            resp = client.post("/auth/login", json={"email": email, "password": password})
            if resp.status_code == 200:
                data = resp.json()
                st.session_state.token = data["access_token"]
                st.session_state.user = data["user"]
                return True
            st.error(resp.json().get("detail", "Login failed"))
    except Exception as e:
        st.error(f"Connection error: {e}")
    return False


def register(email: str, password: str, full_name: str) -> bool:
    try:
        with api_client() as client:
            resp = client.post("/auth/register", json={
                "email": email,
                "password": password,
                "full_name": full_name,
            })
            if resp.status_code == 201:
                return True
            st.error(resp.json().get("detail", "Registration failed"))
    except Exception as e:
        st.error(f"Connection error: {e}")
    return False


# ── Pages ──
def render_login_page():
    st.title("💰 T&E Agent")
    st.subheader("Open-Source Travel & Expense Management")

    tab1, tab2 = st.tabs(["Login", "Register"])
    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Login", use_container_width=True):
                if login(email, password):
                    st.rerun()
    with tab2:
        with st.form("register_form"):
            full_name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Register", use_container_width=True):
                if register(email, password, full_name):
                    st.success("Registered! Please login.")
                    st.rerun()


def render_dashboard():
    st.header("📊 Dashboard")

    # Fetch real data
    try:
        with api_client() as client:
            resp = client.get("/expenses?limit=5")
            expenses_data = resp.json() if resp.status_code == 200 else {"items": []}
            expenses = expenses_data.get("items", [])
            total_amount = sum(float(e.get("amount", 0)) for e in expenses) if expenses else 0
            pending = sum(1 for e in expenses if e.get("status") in ("pending", "submitted")) if expenses else 0
            approved = sum(1 for e in expenses if e.get("status") == "approved") if expenses else 0
    except Exception:
        expenses, total_amount, pending, approved = [], 0, 0, 0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Expenses", f"${total_amount:.2f}" if total_amount > 0 else "—",
                  help="Total from recent expenses")
    with col2:
        st.metric("Pending Approval", len(expenses) if pending > 0 else "—",
                  help="Expenses awaiting approval")
    with col3:
        st.metric("Approved", approved if approved > 0 else "—",
                  help="Approved this session")
    with col4:
        st.metric("Policy Violations", "—")

    st.subheader("Recent Expenses")
    try:
        with api_client() as client:
            resp = client.get("/expenses?limit=10")
            if resp.status_code == 200:
                data = resp.json()
                expenses = data.get("items", [])
                if expenses:
                    rows = []
                    for e in expenses:
                        rows.append({
                            "ID": e["id"][:8],
                            "Merchant": e["merchant"],
                            "Amount": f"${float(e['amount']):.2f}",
                            "Category": e["category"],
                            "Status": e["status"],
                            "Date": e["expense_date"],
                        })
                    st.dataframe(rows, use_container_width=True)
                else:
                    st.info("No expenses yet. Create one!")
            else:
                st.warning("Could not load expenses")
    except Exception as e:
        st.warning(f"API unavailable: {e}")


def render_expenses():
    st.header("📝 Expenses")

    tab1, tab2, tab3 = st.tabs(["All Expenses", "Create Expense", "Scan Receipt"])

    with tab1:
        try:
            with api_client() as client:
                resp = client.get("/expenses?limit=50")
                if resp.status_code == 200:
                    data = resp.json()
                    expenses = data.get("items", [])
                    if expenses:
                        for e in expenses:
                            with st.expander(f"{e['merchant']} — ${float(e['amount']):.2f} ({e['status']})"):
                                st.json(e)
                    else:
                        st.info("No expenses found")
        except Exception as e:
            st.error(f"Error: {e}")

    with tab2:
        with st.form("create_expense"):
            col1, col2 = st.columns(2)
            with col1:
                merchant = st.text_input("Merchant")
                amount = st.number_input("Amount ($)", min_value=0.01, format="%.2f")
                category = st.selectbox("Category", [
                    "meals", "travel_air", "travel_hotel", "travel_car",
                    "transportation", "office_supplies", "software",
                    "entertainment", "professional_services", "other",
                ])
            with col2:
                expense_date = st.date_input("Expense Date", value=date.today())
                currency = st.text_input("Currency", value="USD", max_chars=3)
                description = st.text_area("Description")
            col1, col2 = st.columns([1, 5])
            with col1:
                submitted = st.form_submit_button("Submit", type="primary")
            if submitted and merchant and amount:
                try:
                    with api_client() as client:
                        payload = {
                            "amount": f"{amount:.2f}",
                            "currency": currency.upper(),
                            "category": category,
                            "merchant": merchant,
                            "date": expense_date.isoformat(),
                            "description": description,
                            "idempotency_key": f"streamlit_{os.urandom(4).hex()}",
                        }
                        resp = client.post("/expenses", json=payload)
                        if resp.status_code == 201:
                            st.success(f"Expense created! ID: {resp.json()['id'][:12]}...")
                            st.rerun()
                        else:
                            st.error(f"Error: {resp.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    st.error(f"API Error: {e}")

    with tab3:
        st.info("Receipt scanning uses Tesseract OCR. Upload an image to auto-extract data.")
        uploaded_file = st.file_uploader("Upload Receipt", type=["png", "jpg", "jpeg", "pdf"])
        if uploaded_file and st.button("Scan Receipt", type="primary"):
            try:
                files = {"file": (uploaded_file.name, uploaded_file.read(), uploaded_file.type)}
                with httpx.Client(base_url=API_URL, timeout=60) as client:
                    resp = client.post("/receipts/scan", files=files,
                                       headers={"Authorization": f"Bearer {st.session_state.token}"})
                    if resp.status_code == 201:
                        st.success(f"Receipt uploaded! Processing status: {resp.json()['status']}")
                    else:
                        st.error(f"Error: {resp.text}")
            except Exception as e:
                st.error(f"Error: {e}")


def render_policies():
    st.header("⚖️ Policies")

    tab1, tab2 = st.tabs(["Active Policies", "Create Policy"])

    with tab1:
        try:
            with api_client() as client:
                resp = client.get("/policies")
                if resp.status_code == 200:
                    policies = resp.json()
                    if policies:
                        for p in policies:
                            with st.expander(f"{p['name']} ({p['policy_type']}) — {'✅ Active' if p['enabled'] else '❌ Disabled'}"):
                                st.json(p)
                    else:
                        st.info("No policies configured")
        except Exception as e:
            st.error(f"Error: {e}")

    with tab2:
        with st.form("create_policy"):
            name = st.text_input("Policy Name")
            policy_type = st.selectbox("Policy Type", [
                "spending_limit", "category_restriction", "approval_required",
                "pre_trip_approval", "time_based", "location_based",
            ])
            max_amount = st.number_input("Max Amount ($)", min_value=0.01, format="%.2f")
            description = st.text_area("Description")
            if st.form_submit_button("Create Policy", type="primary") and name:
                try:
                    with api_client() as client:
                        payload = {
                            "name": name,
                            "policy_type": policy_type,
                            "conditions": {"max_amount": max_amount},
                            "scope": {"categories": [], "regions": ["US"], "employee_levels": ["junior", "mid", "senior"]},
                            "action": {"on_violation": "flag_for_approval", "escalation_to": "manager"},
                            "description": description,
                        }
                        resp = client.post("/policies", json=payload)
                        if resp.status_code == 201:
                            st.success("Policy created!")
                            st.rerun()
                        else:
                            st.error(resp.json().get("detail", "Error"))
                except Exception as e:
                    st.error(f"Error: {e}")


def render_reimbursements():
    st.header("💸 Reimbursements")

    try:
        with api_client() as client:
            resp = client.get("/reimbursements")
            if resp.status_code == 200:
                reimbursements = resp.json()
                if reimbursements:
                    for r in reimbursements:
                        status_icon = {"pending": "⏳", "approved": "✅", "completed": "💵", "failed": "❌"}
                        icon = status_icon.get(r["status"], "❓")
                        with st.expander(f"{icon} ${float(r['total_amount']):.2f} — {r['status']}"):
                            st.json(r)
                else:
                    st.info("No reimbursements yet")
    except Exception as e:
        st.error(f"Error: {e}")


def render_trips():
    st.header("✈️ Trips")
    try:
        with api_client() as client:
            resp = client.get("/trips")
            if resp.status_code == 200:
                trips = resp.json()
                if trips:
                    for t in trips:
                        with st.expander(f"{t['name']} ({t['destination']}) — {t['status']}"):
                            st.json(t)
                else:
                    st.info("No trips planned")
    except Exception as e:
        st.error(f"Error: {e}")

    with st.form("create_trip"):
        st.subheader("Plan New Trip")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Trip Name")
            origin = st.text_input("Origin")
            budget = st.number_input("Budget ($)", min_value=0.01, format="%.2f")
        with col2:
            destination = st.text_input("Destination")
            start = st.date_input("Start Date")
            end = st.date_input("End Date")
        if st.form_submit_button("Create Trip", type="primary") and name:
            try:
                with api_client() as client:
                    resp = client.post("/trips", json={
                        "name": name,
                        "origin": origin,
                        "destination": destination,
                        "start_date": start.isoformat(),
                        "end_date": end.isoformat(),
                        "budget_amount": f"{budget:.2f}",
                    })
                    if resp.status_code == 201:
                        st.success(f"Trip created! ID: {resp.json()['id'][:12]}...")
                        st.rerun()
                    else:
                        st.error(resp.json().get("detail", "Error"))
            except Exception as e:
                st.error(f"Error: {e}")


def render_audit():
    st.header("🔍 Audit & Compliance")
    st.info("Audit logs and compliance reporting — requires auditor role.")

    tab1, tab2 = st.tabs(["Audit Logs", "Fraud Anomalies"])

    with tab1:
        try:
            with api_client() as client:
                resp = client.get("/audit/logs?limit=20")
                if resp.status_code == 200:
                    logs = resp.json()
                    if logs:
                        for log_entry in logs:
                            with st.container(border=True):
                                cols = st.columns([1, 3])
                                with cols[0]:
                                    st.caption(log_entry.get("action", "?"))
                                with cols[1]:
                                    st.text(f"{log_entry.get('entity_type', '?')}:{str(log_entry.get('entity_id', '?'))[:12]}")
                                with st.expander("Details"):
                                    st.json(log_entry)
                    else:
                        st.info("No audit logs yet")
                elif resp.status_code == 403:
                    st.warning("Access denied — auditor role required")
                else:
                    st.warning(f"API returned {resp.status_code}")
        except Exception as e:
            st.warning(f"Logs unavailable: {e}")

    with tab2:
        st.info("Fraud anomalies flagged by the Audit Trail Agent.")
        try:
            with api_client() as client:
                resp = client.get("/audit/anomalies?limit=10")
                if resp.status_code == 200:
                    anomalies = resp.json()
                    for a in anomalies:
                        sev = a.get("severity", "low")
                        emoji = {"low": "🟢", "medium": "🟡", "high": "🟠", "critical": "🔴"}
                        st.markdown(f"{emoji.get(sev, '⚪')} **{a.get('anomaly_type', 'Unknown')}** — Score: {a.get('score', 0):.2f}")
                else:
                    st.info("No anomalies endpoint or none found")
        except Exception:
            st.info("Anomaly data unavailable")


def render_admin():
    st.header("⚙️ Admin Panel")
    st.info("User management and system configuration — requires finance_admin or super_admin role.")

    tab1, tab2 = st.tabs(["Users", "Integrations"])

    with tab1:
        try:
            with api_client() as client:
                resp = client.get("/admin/users")
                if resp.status_code == 200:
                    users = resp.json()
                    if users:
                        for u in users:
                            with st.container(border=True):
                                cols = st.columns([2, 2, 1, 1])
                                with cols[0]:
                                    st.write(f"**{u.get('full_name', 'N/A')}**")
                                with cols[1]:
                                    st.caption(u.get("email", ""))
                                with cols[2]:
                                    st.code(u.get("role", "user"), language=None)
                                with cols[3]:
                                    st.caption(f"Active: {'✅' if u.get('is_active', True) else '❌'}")
                    else:
                        st.info("No users found")
                elif resp.status_code == 403:
                    st.warning("Access denied — admin role required")
        except Exception as e:
            st.warning(f"Users unavailable: {e}")

    with tab2:
        st.info("Third-party integrations (Stripe, NetSuite, Amadeus, etc.)")
        try:
            with api_client() as client:
                resp = client.get("/admin/integrations")
                if resp.status_code == 200:
                    integrations = resp.json()
                    for i in integrations:
                        st.markdown(f"- **{i.get('provider', '?')}** — {i.get('status', 'unknown')}")
        except Exception:
            st.info("Integration data unavailable")


# ── Main App ──
def main():
    if not st.session_state.token:
        render_login_page()
        return

    # Sidebar
    user = st.session_state.user
    st.sidebar.title("💰 T&E Agent")
    st.sidebar.write(f"👤 **{user['full_name']}**")
    st.sidebar.caption(f"Role: {user['role']}")

    st.sidebar.divider()
    pages = {
        "📊 Dashboard": "Dashboard",
        "📝 Expenses": "Expenses",
        "⚖️ Policies": "Policies",
        "💸 Reimbursements": "Reimbursements",
        "✈️ Trips": "Trips",
        "🔍 Audit": "Audit",
        "⚙️ Admin": "Admin",
    }
    for label, page_name in pages.items():
        if st.sidebar.button(label, use_container_width=True, key=f"nav_{page_name}"):
            st.session_state.page = page_name
            st.rerun()

    st.sidebar.divider()
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()

    # Main content
    page = st.session_state.page
    if page == "Dashboard":
        render_dashboard()
    elif page == "Expenses":
        render_expenses()
    elif page == "Policies":
        render_policies()
    elif page == "Reimbursements":
        render_reimbursements()
    elif page == "Trips":
        render_trips()
    elif page == "Audit":
        render_audit()
    elif page == "Admin":
        render_admin()


if __name__ == "__main__":
    main()