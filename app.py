from pathlib import Path
from datetime import datetime
import uuid
import pandas as pd
import streamlit as st

st.set_page_config(page_title="IT Service Desk", page_icon="🎫", layout="wide")
st.title("IT Service Desk & Incident Management")
st.caption("Portfolio demonstration • local CSV storage")

DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "tickets.csv"
COLUMNS = ["ticket_id","created_at","requester","category","priority","description","status","assignee"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
STATUSES = ["Open", "In Progress", "Pending", "Resolved", "Closed"]

def load_tickets():
    DATA_DIR.mkdir(exist_ok=True)
    if not DATA_FILE.exists():
        pd.DataFrame(columns=COLUMNS).to_csv(DATA_FILE, index=False)
    df = pd.read_csv(DATA_FILE)
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[COLUMNS].fillna("")

def save_tickets(df):
    df[COLUMNS].to_csv(DATA_FILE, index=False)

tickets = load_tickets()
tab_new, tab_manage, tab_report = st.tabs(["Log a ticket", "Manage tickets", "Overview"])

with tab_new:
    st.subheader("Create incident or service request")
    with st.form("new_ticket", clear_on_submit=True):
        requester = st.text_input("Requester name or team")
        category = st.selectbox("Category", ["Hardware", "Software", "Network", "Access", "Email", "Other"])
        priority = st.selectbox("Priority", PRIORITIES, index=1)
        description = st.text_area("Issue description")
        assignee = st.text_input("Assigned to", value="Unassigned")
        submitted = st.form_submit_button("Create ticket")
    if submitted:
        if not requester.strip() or not description.strip():
            st.error("Please provide a requester and an issue description.")
        else:
            new_id = f"INC-{uuid.uuid4().hex[:8].upper()}"
            row = {"ticket_id":new_id, "created_at":datetime.now().strftime("%Y-%m-%d %H:%M"),
                   "requester":requester.strip(), "category":category, "priority":priority,
                   "description":description.strip(), "status":"Open", "assignee":assignee.strip() or "Unassigned"}
            tickets = pd.concat([tickets, pd.DataFrame([row])], ignore_index=True)
            save_tickets(tickets)
            st.success(f"Ticket {new_id} created.")

with tab_manage:
    st.subheader("Ticket register")
    f1, f2 = st.columns(2)
    status_filter = f1.multiselect("Filter by status", STATUSES, default=STATUSES)
    priority_filter = f2.multiselect("Filter by priority", PRIORITIES, default=PRIORITIES)
    visible = tickets[tickets.status.isin(status_filter) & tickets.priority.isin(priority_filter)]
    st.dataframe(visible, use_container_width=True, hide_index=True)
    if not tickets.empty:
        selected = st.selectbox("Select ticket to update", tickets.ticket_id.tolist())
        current = tickets[tickets.ticket_id == selected].iloc[0]
        with st.form("update_ticket"):
            new_status = st.selectbox("Status", STATUSES,
                                      index=STATUSES.index(current.status) if current.status in STATUSES else 0)
            new_assignee = st.text_input("Assignee", value=str(current.assignee))
            update = st.form_submit_button("Save ticket update")
        if update:
            tickets.loc[tickets.ticket_id == selected, "status"] = new_status
            tickets.loc[tickets.ticket_id == selected, "assignee"] = new_assignee.strip() or "Unassigned"
            save_tickets(tickets)
            st.success(f"{selected} updated. Refresh the page to see the latest register.")
    else:
        st.info("No tickets yet. Create the first ticket in the Log a ticket tab.")

with tab_report:
    st.subheader("Operational overview")
    total = len(tickets)
    open_count = int(tickets.status.isin(["Open", "In Progress", "Pending"]).sum())
    critical = int((tickets.priority == "Critical").sum())
    resolved = int(tickets.status.isin(["Resolved", "Closed"]).sum())
    a,b,c,d = st.columns(4)
    a.metric("Total tickets", total)
    b.metric("Active tickets", open_count)
    c.metric("Critical priority", critical)
    d.metric("Resolved / closed", resolved)
    if total:
        st.write("**Tickets by status**")
        st.bar_chart(tickets.status.value_counts())
        st.write("**Tickets by priority**")
        st.bar_chart(tickets.priority.value_counts())
        st.download_button("Download ticket register",
                           tickets.to_csv(index=False).encode("utf-8"),
                           file_name="service_desk_tickets.csv", mime="text/csv")
