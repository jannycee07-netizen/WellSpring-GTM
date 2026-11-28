"""Local Streamlit control room for monitoring and reviewing WellSpring work."""

from datetime import datetime
from pathlib import Path
import sys

# Streamlit executes this file directly; add the project root so ``app.*`` imports resolve.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from app.approvals.repository import ApprovalRepository
from app.core.settings import ConfigurationError, load_settings
from app.dashboard_data import (
    overview,
    recent_companies,
    recent_drafts,
    recent_events,
    recent_executions,
    recent_research,
    recent_reviews,
    recent_approval_events,
)
from app.monitoring.analytics import (
    active_executions,
    execution_status_summary,
    execution_trend,
    migration_versions,
    recent_failures,
)


st.set_page_config(
    page_title="WellSpring | GTM Control Room",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root { --forest:#174b3b; --leaf:#b5c978; --ink:#172a24; --muted:#68756e; --paper:#f5f4ed; --line:#dce2d5; }
    .stApp { background:var(--paper); color:var(--ink); }
    [data-testid="stSidebar"] { background:#e8eddf; border-right:1px solid var(--line); }
    html, body, [class*="css"] { font-family:'Candara','Segoe UI',sans-serif; }
    h1, h2, h3 { font-family:'Baskerville','Georgia',serif !important; color:var(--forest); letter-spacing:-.025em; }
    h1 { font-size:3.1rem !important; font-weight:500 !important; }
    .eyebrow { color:#587265; font:500 .72rem 'Consolas',monospace; text-transform:uppercase; letter-spacing:.15em; }
    .hero { padding:1.4rem 1.8rem 1.65rem; background:linear-gradient(115deg,#174b3b,#236149 74%,#52774e); color:#f7f6ec; border-radius:18px; margin:0 0 1.4rem; box-shadow:0 14px 35px #1b49331c; }
    .hero .eyebrow { color:#d5e4c2; }
    .hero h1 { color:#fffef6 !important; margin:.3rem 0 .15rem !important; }
    .hero p { margin:0; color:#e0ead9; font-size:1rem; }
    [data-testid="stMetric"] { background:#fffef8; border:1px solid var(--line); padding:1rem 1.1rem; border-radius:14px; box-shadow:0 4px 15px #18372d0a; }
    [data-testid="stMetricLabel"] { color:#586b60; font-size:.8rem; }
    [data-testid="stMetricValue"] { color:var(--forest); font-family:'Baskerville','Georgia',serif; }
    .stButton > button[kind="primary"] { background:var(--forest); border-color:var(--forest); }
    .stButton > button { border-radius:9px; }
    [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
    [data-testid="stExpander"] { background:#fffef8; border:1px solid var(--line); border-radius:12px; }
    .small-note { color:var(--muted); font-size:.83rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def display_frame(rows: list[dict], columns: dict[str, str] | None = None) -> None:
    if not rows:
        st.info("Nothing has been recorded here yet.")
        return
    frame = st.dataframe(rows, use_container_width=True, hide_index=True, column_config=columns or {})
    del frame


def show_approvals(approvals: ApprovalRepository, reviewer: str) -> None:
    st.subheader("Waiting for your decision")
    st.caption("A decision is recorded in the local project database. It does not send a message or change HubSpot.")
    pending = approvals.list_pending(limit=100)
    if not pending:
        st.success("The approval queue is clear.")
        return
    for item in pending:
        with st.expander(f"#{item.id} · {item.action_type.replace('_', ' ').title()} · {item.target_type}: {item.target_id}"):
            st.write(item.summary)
            st.caption(f"Requested by {item.requested_by} · {item.requested_at:%Y-%m-%d %H:%M UTC}")
            if item.expires_at:
                st.caption(f"Expires {item.expires_at:%Y-%m-%d %H:%M UTC}")
            with st.form(f"decision-{item.id}"):
                reason = st.text_input("Decision reason", key=f"reason-{item.id}")
                approve_col, reject_col = st.columns(2)
                with approve_col:
                    approve = st.form_submit_button("Approve request", type="primary", use_container_width=True)
                with reject_col:
                    reject = st.form_submit_button("Reject request", use_container_width=True)
            if approve or reject:
                if not reviewer.strip() or not reason.strip():
                    st.error("Enter your name in the sidebar and explain your decision.")
                else:
                    decision = "approved" if approve else "rejected"
                    try:
                        approvals.decide(item.id, decision, reviewer, reason)
                        st.success(f"Request #{item.id} recorded as {decision}. No external action was run.")
                        st.rerun()
                    except (ValueError, ConfigurationError) as error:
                        st.error(str(error))


def integration_readiness(settings) -> None:
    st.subheader("Connection readiness")
    records = [
        {"Tool": "MySQL", "Local configuration": "Configured", "Connection check": "This page connected to wellspring_gtm"},
        {"Tool": "Ollama", "Local configuration": "Configured" if settings.ollama_model else "Model not selected", "Connection check": "Not checked by this page"},
        {"Tool": "Google Sheets", "Local configuration": "OAuth files and spreadsheet ID present" if settings.google_sheets_credentials_file and settings.google_sheets_spreadsheet_id else "Not configured", "Connection check": "Run the read-only status command"},
        {"Tool": "HubSpot", "Local configuration": "Project token present" if settings.hubspot_access_token else "Not configured", "Connection check": "Run the read-only status command"},
        {"Tool": "n8n", "Local configuration": "Workflow exports prepared", "Connection check": "Instance not connected here"},
        {"Tool": "Email notices", "Local configuration": "Enabled" if settings.email_notifications_enabled else "Disabled", "Connection check": "No email sent by dashboard"},
    ]
    display_frame(records)
    st.caption("Configuration is not proof of a successful connection. External APIs are not called when this dashboard loads.")


def main() -> None:
    st.markdown(
        "<div class='hero'><div class='eyebrow'>WellSpring Health &amp; Wellness · Operating system</div>"
        "<h1>GTM Control Room</h1><p>Research, evidence, decisions and workflow activity in one place.</p></div>",
        unsafe_allow_html=True,
    )
    settings = load_settings()
    with st.sidebar:
        st.markdown("<div class='eyebrow'>Operator access</div>", unsafe_allow_html=True)
        reviewer = st.text_input("Reviewer name", placeholder="Enter your name to record a decision")
        if st.button("Refresh live data", type="primary", use_container_width=True):
            st.rerun()
        st.markdown("<p class='small-note'>Updated when you open or refresh this page. No background task runs from the dashboard.</p>", unsafe_allow_html=True)
        st.divider()
        st.caption("Business focus")
        st.write("Nigerian organisations · approximately 50–500 employees")
        st.caption("Technology · finance · manufacturing · professional services")

    try:
        counts = overview(settings)
        approvals = ApprovalRepository(settings)
        st.caption(f"Connected to the dedicated `{settings.mysql_database}` schema · last loaded {datetime.now().astimezone():%H:%M:%S %Z}")
    except Exception as error:
        st.error("The dashboard could not read the WellSpring project database.")
        # Show the real connection error without exposing configured credentials.
        safe_message = str(error)
        for secret_value in (settings.mysql_password, settings.mysql_user):
            if secret_value:
                safe_message = safe_message.replace(secret_value, "[REDACTED]")
        st.code(f"{type(error).__name__}: {safe_message}")
        st.stop()

    metric_cols = st.columns(6)
    labels = [
        ("companies", "Companies"),
        ("research", "Research notes"),
        ("reviews", "ICP reviews"),
        ("drafts", "Unsent drafts"),
        ("pending_approvals", "Waiting approvals"),
        ("workflows", "Workflow runs"),
    ]
    for col, (key, label) in zip(metric_cols, labels):
        col.metric(label, counts[key])

    page = st.sidebar.radio(
        "MAIN MENU",
        [
            "Overview",
            "Companies",
            "Research & ICP",
            "Outreach drafts",
            "Approvals",
            "Activity log",
            "Connections",
        ],
        label_visibility="visible",
    )

    st.divider()
    st.subheader(page)

    if page == "Overview":
        left, right = st.columns([1.4, 1])
        with left:
            st.subheader("Recent workflow runs")
            display_frame(recent_executions(settings), {
                "execution_id": st.column_config.TextColumn("Run ID", width="small"),
                "workflow_name": st.column_config.TextColumn("Workflow"),
                "started_at": st.column_config.DatetimeColumn("Started"),
            })
        with right:
            st.subheader("Approval queue")
            st.metric("Pending review", counts["pending_approvals"])
            st.markdown("Review requests under the **Approvals** page. Decisions are audited and never execute the requested action by themselves.")
            st.info("Streamlit is the intended approval screen. Email is not an approval channel.")
        st.subheader("Recent prospects")
        display_frame(recent_companies(settings, 10))

    elif page == "Companies":
        st.caption("Select a company row to open its full record.")
        company_rows = recent_companies(settings, 100)
        if not company_rows:
            st.info("No companies have been added yet.")
        else:
            company_table = st.dataframe(
                company_rows,
                use_container_width=True,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row",
                key="wellspring_company_table",
                column_config={
                    "id": st.column_config.NumberColumn("ID", width="small"),
                    "company_name": st.column_config.TextColumn("Company"),
                    "domain": st.column_config.TextColumn("Website domain"),
                    "source_url": st.column_config.LinkColumn("Source", display_text="Open source"),
                },
            )
            selected_rows = company_table.selection.rows
            if selected_rows:
                selected_company_id = int(company_rows[selected_rows[0]]["id"])
                from app.repositories.company_repository import CompanyRepository

                company = CompanyRepository(settings).get_by_id(selected_company_id)
                if company:
                    st.divider()
                    st.subheader(company["company_name"])
                    detail_left, detail_right = st.columns(2)
                    with detail_left:
                        st.write("**Website/domain**")
                        st.write(company.get("website_url") or company.get("domain") or "Not recorded")
                        st.write("**Industry**")
                        st.write(company.get("industry") or "Not recorded")
                        st.write("**Employee count**")
                        st.write(company.get("employee_count") or "Not recorded")
                    with detail_right:
                        st.write("**Country**")
                        st.write(company.get("country_code") or "Not recorded")
                        st.write("**Research source**")
                        source_url = company.get("source_url")
                        if source_url:
                            st.markdown(f"[Open source]({source_url})")
                        else:
                            st.write("Not recorded")
                        st.write("**Created**")
                        st.write(str(company.get("created_at") or "Not recorded"))
                    st.caption(f"Company record ID: {company['id']}")
                else:
                    st.warning("That company record could not be found. Refresh the page and try again.")
            else:
                st.info("Click a company row above to inspect its details.")

    elif page == "Research & ICP":
        research_col, review_col = st.columns([1.2, 1])
        with research_col:
            st.subheader("Source-backed research")
            display_frame(recent_research(settings, 100), {
                "source_url": st.column_config.LinkColumn("Source", display_text="Open source"),
            })
        with review_col:
            st.subheader("Human qualification decisions")
            display_frame(recent_reviews(settings, 100))
            st.caption("No numerical qualification score or automated verdict is applied.")

    elif page == "Outreach drafts":
        st.caption("Review generated messages. Drafts are not sent from this screen.")
        display_frame(recent_drafts(settings, 100))

    elif page == "Approvals":
        show_approvals(approvals, reviewer)

    elif page == "Activity log":
        st.subheader("Execution analytics · last 30 days")
        summary = execution_status_summary(settings)
        if summary:
            st.dataframe(summary, use_container_width=True, hide_index=True)
        else:
            st.info("No workflow runs are recorded yet.")
        trend = execution_trend(settings)
        if trend:
            import pandas as pd

            chart_rows = [
                {"Date": row["run_date"], "Status": row["status"], "Runs": row["run_count"]}
                for row in trend
            ]
            chart = pd.DataFrame(chart_rows).pivot(index="Date", columns="Status", values="Runs").fillna(0)
            st.bar_chart(chart)
        st.subheader("Failed runs")
        display_frame(recent_failures(settings))
        st.subheader("Currently running executions")
        display_frame(active_executions(settings))
        st.subheader("Approval decisions and notices")
        display_frame(recent_approval_events(settings))
        st.subheader("Workflow events")
        display_frame(recent_events(settings))
        st.subheader("Execution history")
        display_frame(recent_executions(settings, 50))

    elif page == "Connections":
        integration_readiness(settings)
        st.subheader("Database migrations")
        display_frame(migration_versions(settings))
        st.markdown("Status commands: `python -m app.integrations.google_sheets_status` and `python -m app.integrations.hubspot_status`.")



# Streamlit executes this file as a script; run main after definitions.
main()
