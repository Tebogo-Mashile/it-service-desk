# IT Service Desk & Incident Management

A small Streamlit application for logging, prioritising, updating, and reviewing IT support tickets. Ticket records are saved locally to a CSV file.

## Features
- Create incidents with requester, category, priority, and description
- View and filter tickets by status and priority
- Update ticket status and assign an owner
- Basic operational metrics
- Persistent local CSV storage

## Run locally
Python 3.10+:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Open the local URL shown by Streamlit (normally http://localhost:8501).

## Storage
Tickets are stored in `data/tickets.csv`. The application creates the file if it does not exist. Back up this file before clearing or replacing it.

## Scope and security
This is a learning/demo application. It has no authentication, role-based access, encryption, SLA engine, email integration, or multi-user database. Do not enter real personal, confidential, or production incident information.
