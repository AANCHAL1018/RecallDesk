import asyncio
import sqlite3
import streamlit as st
from streamlit_option_menu import option_menu

from datetime import datetime
from meko_client import save_memory, search_memory

st.set_page_config(
    page_title="RecallDesk",
    page_icon="🧠",
    layout="wide"
)

# ---------------- RECALLDESK UI THEME ----------------

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #f5f7fb;
    color: #172033;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263247;
}

[data-testid="stSidebar"] * {
    color: #f9fafb;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 7px 10px;
    border-radius: 8px;
}

/* Headings */
h1 {
    color: #172033;
    font-weight: 750;
    letter-spacing: -1px;
}

h2, h3 {
    color: #253451;
    font-weight: 650;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #e5eaf2;
    padding: 18px;
    border-radius: 14px;
    box-shadow: 0 2px 8px rgba(20, 35, 60, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748b;
}

[data-testid="stMetricValue"] {
    color: #1d4ed8;
    font-weight: 750;
}

/* Content containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff;
    border-radius: 14px;
    border-color: #e5eaf2;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    border-radius: 9px;
    border: 1px solid #2563eb;
    background-color: #2563eb;
    color: white;
    font-weight: 600;
    padding: 0.55rem 1rem;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #1d4ed8;
    border-color: #1d4ed8;
    color: white;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 9px;
}

/* Dividers */
hr {
    border-color: #e5eaf2;
}

/* Data tables */
[data-testid="stDataFrame"] {
    border: 1px solid #e5eaf2;
    border-radius: 10px;
    overflow: hidden;
}

[data-testid="stSidebarContent"] {
    padding-top: 0.5rem !important;
}

[data-testid="stSidebarUserContent"] {
    padding-top: 0.5rem !important;
}

[data-testid="stSidebar"] hr {
    margin-top: 12px !important;
    margin-bottom: 12px !important;
}

/* Final sidebar spacing */
[data-testid="stSidebarHeader"] {
    padding-bottom: 0 !important;
    margin-bottom: 0 !important;
}

[data-testid="stSidebarUserContent"] {
    padding-top: 0.5rem !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.65rem !important;
}

/* Support ticket form */
[data-testid="stForm"] {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
}

/* Form field labels */
[data-testid="stForm"] label {
    font-weight: 600;
    color: #334155;
}

/* Form submit button */
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(120deg, #2563eb, #1d4ed8);
    color: #ffffff;
    border: none;
    border-radius: 10px;
    min-height: 48px;
    font-weight: 600;
}

[data-testid="stFormSubmitButton"] button:hover {
    background: #1e40af;
    color: #ffffff;
}

/* Agent result cards */
.agent-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 22px;
    min-height: 130px;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
}

.agent-label {
    color: #2563eb;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
}

.agent-title {
    color: #172033;
    font-size: 22px;
    font-weight: 700;
    margin: 12px 0;
}

.agent-description {
    color: #64748b;
    font-size: 14px;
    line-height: 1.6;
}

.agent-status {
    font-size: 13px;
    font-weight: 600;
    padding: 8px 12px;
    border-radius: 8px;
    display: inline-block;
    margin-top: 14px;
}

/* Final application polish */

[data-testid="stExpander"] {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stAlert"] {
    border-radius: 10px;
}

[data-testid="stPlotlyChart"] {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 12px;
}

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    border-radius: 8px;
}

[data-testid="stMetric"] {
    transition: box-shadow 0.2s ease;
}

[data-testid="stMetric"]:hover {
    box-shadow: 0 5px 18px rgba(37, 99, 235, 0.08);
}

</style>
""", unsafe_allow_html=True)


# ---------------- ANALYTICS DATABASE ----------------

def init_database():

    conn = sqlite3.connect("recalldesk.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            category TEXT,
            match_found INTEGER,
            match_quality TEXT,
            created_at TEXT,
            resolution_status TEXT DEFAULT 'Pending',
            handling_time_minutes REAL
        )
    """)

    columns = [
        row[1] for row in conn.execute(
            "PRAGMA table_info(tickets)"
        ).fetchall()
    ]

    if "resolution_status" not in columns:
        conn.execute(
            "ALTER TABLE tickets ADD COLUMN resolution_status TEXT DEFAULT 'Pending'"
        )

    if "handling_time_minutes" not in columns:
        conn.execute(
            "ALTER TABLE tickets ADD COLUMN handling_time_minutes REAL"
        )
    if "human_review_decision" not in columns:
        conn.execute(
            "ALTER TABLE tickets ADD COLUMN human_review_decision TEXT"
        )
    if "reviewed_solution" not in columns:
        conn.execute(
            "ALTER TABLE tickets ADD COLUMN reviewed_solution TEXT"
        )

    conn.execute("""
        CREATE TABLE IF NOT EXISTS saved_solutions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()



def record_ticket(
    title,
    category,
    match_found,
    quality,
    resolution_status="Pending",
    handling_time_minutes=None
):
    conn = sqlite3.connect("recalldesk.db")

    cursor = conn.execute("""
        INSERT INTO tickets (
            title,
            category,
            match_found,
            match_quality,
            created_at,
            resolution_status,
            handling_time_minutes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        category,
        match_found,
        quality,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        resolution_status,
        handling_time_minutes
    ))

    ticket_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return ticket_id

def record_solution(category):
    conn = sqlite3.connect("recalldesk.db")

    conn.execute("""
        INSERT INTO saved_solutions (category, created_at)
        VALUES (?, ?)
    """, (category, datetime.now().isoformat()))

    conn.commit()
    conn.close()

def update_ticket_resolution(ticket_id, status, handling_time):
    conn = sqlite3.connect("recalldesk.db")

    conn.execute("""
        UPDATE tickets
        SET resolution_status = ?,
            handling_time_minutes = ?
        WHERE id = ?
    """, (status, handling_time, ticket_id))

    conn.commit()
    conn.close()

def update_human_review_decision(ticket_id, decision, solution=None):
    conn = sqlite3.connect("recalldesk.db")
    conn.execute(
        """
        UPDATE tickets
        SET human_review_decision = ?,
            reviewed_solution = ?
        WHERE id = ?
        """,
        (decision, solution, ticket_id)
    )
    conn.commit()
    conn.close()


def get_reviewed_solution_feedback():
    conn = sqlite3.connect("recalldesk.db")

    rows = conn.execute("""
        SELECT reviewed_solution, human_review_decision
        FROM tickets
        WHERE reviewed_solution IS NOT NULL
        AND human_review_decision IS NOT NULL
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    feedback = {}

    for solution, decision in rows:
        normalized_solution = " ".join(solution.casefold().split())

        # Keep the latest review for each solution
        if normalized_solution not in feedback:
            feedback[normalized_solution] = decision

    return feedback


def normalize_solution(solution):
    return " ".join(solution.casefold().split())


def get_analytics_data():

    conn = sqlite3.connect("recalldesk.db")

    total_tickets = conn.execute(
        "SELECT COUNT(*) FROM tickets"
    ).fetchone()[0]

    memory_matches = conn.execute(
        "SELECT COALESCE(SUM(match_found), 0) FROM tickets"
    ).fetchone()[0]

    total_solutions = conn.execute(
        "SELECT COUNT(*) FROM saved_solutions"
    ).fetchone()[0]

    # Actual ticket outcomes
    resolved_tickets = conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE resolution_status = 'Resolved'"
    ).fetchone()[0]

    unresolved_tickets = conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE resolution_status = 'Unresolved'"
    ).fetchone()[0]

    escalated_tickets = conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE resolution_status = 'Escalated'"
    ).fetchone()[0]

    total_human_reviews = conn.execute("""
        SELECT COUNT(*)
        FROM tickets
        WHERE human_review_decision IS NOT NULL
    """).fetchone()[0]

    relevant_reviews = conn.execute("""
        SELECT COUNT(*)
        FROM tickets
        WHERE human_review_decision = 'RELEVANT'
    """).fetchone()[0]

    not_relevant_reviews = conn.execute("""
        SELECT COUNT(*)
        FROM tickets
        WHERE human_review_decision = 'NOT_RELEVANT'
    """).fetchone()[0]

    pending_reviews = conn.execute("""
        SELECT COUNT(*)
        FROM tickets
        WHERE match_quality = 'mid'
        AND human_review_decision IS NULL
    """).fetchone()[0]

    # Average handling time for tickets with recorded time
    avg_handling_time = conn.execute("""
        SELECT COALESCE(AVG(handling_time_minutes), 0)
        FROM tickets
        WHERE handling_time_minutes IS NOT NULL
    """).fetchone()[0]

    memory_assisted_time = conn.execute("""
        SELECT AVG(handling_time_minutes)
        FROM tickets
        WHERE match_found = 1
        AND handling_time_minutes IS NOT NULL
    """).fetchone()[0]

    # Average handling time when no memory match was found
    fresh_investigation_time = conn.execute("""
        SELECT AVG(handling_time_minutes)
        FROM tickets
        WHERE match_found = 0
        AND handling_time_minutes IS NOT NULL
    """).fetchone()[0]

    resolution_rate = (
        (resolved_tickets / total_tickets) * 100
        if total_tickets > 0 else 0
    )

    category_data = conn.execute("""
        SELECT
            category,
            COUNT(*) AS tickets,
            COALESCE(SUM(match_found), 0) AS memory_matches
        FROM tickets
        GROUP BY category
        ORDER BY tickets DESC
    """).fetchall()

    recent_tickets = conn.execute("""
        SELECT title, category, match_quality, created_at, match_found
        FROM tickets
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()

    conn.close()

    return {
        "total_tickets": total_tickets,
        "memory_matches": memory_matches,
        "total_solutions": total_solutions,
        "resolved_tickets": resolved_tickets,
        "unresolved_tickets": unresolved_tickets,
        "escalated_tickets": escalated_tickets,
        "total_human_reviews": total_human_reviews,
        "relevant_reviews": relevant_reviews,
        "not_relevant_reviews": not_relevant_reviews,
        "pending_reviews": pending_reviews,
        "avg_handling_time": avg_handling_time,
        "memory_assisted_time": memory_assisted_time,
        "fresh_investigation_time": fresh_investigation_time,
        "resolution_rate": resolution_rate,
        "category_data": category_data,
        "recent_tickets": recent_tickets
    }


def get_demo_data():
    """Sample data for demonstrations only. Never saved to real records."""

    demo_tickets = [
        {
            "id": "DEMO-101",
            "title": "Unable to reset account password",
            "category": "Login",
            "match_found": True,
            "match_quality": "high",
            "resolution_status": "Resolved",
            "handling_time_minutes": 1.2,
        },
        {
            "id": "DEMO-102",
            "title": "Payment deducted but order not confirmed",
            "category": "Payment",
            "match_found": True,
            "match_quality": "high",
            "resolution_status": "Resolved",
            "handling_time_minutes": 0.8,
        },
        {
            "id": "DEMO-103",
            "title": "Customer cannot access registered email",
            "category": "Account",
            "match_found": False,
            "match_quality": "none",
            "resolution_status": "Escalated",
            "handling_time_minutes": 3.5,
        },
        {
            "id": "DEMO-104",
            "title": "Refund status not updated",
            "category": "Payment",
            "match_found": True,
            "match_quality": "mid",
            "resolution_status": "Unresolved",
            "handling_time_minutes": 2.1,
        },
        {
            "id": "DEMO-105",
            "title": "Two-factor authentication issue",
            "category": "Login",
            "match_found": False,
            "match_quality": "none",
            "resolution_status": "Pending",
            "handling_time_minutes": None,
        },
    ]

    demo_memories = [
        {
            "category": "Login",
            "solution": (
                "DEMO EXAMPLE — Guide the customer through the "
                "password reset process and confirm account access."
            ),
        },
        {
            "category": "Payment",
            "solution": (
                "DEMO EXAMPLE — Check the payment transaction status "
                "before advising the customer on the next step."
            ),
        },
    ]

    demo_memories.extend(
        st.session_state.get("demo_saved_memories", [])
    )

    return demo_tickets, demo_memories

def get_ticket_history():

    conn = sqlite3.connect("recalldesk.db")

    tickets = conn.execute("""
        SELECT
            id,
            title,
            category,
            match_found,
            match_quality,
            created_at,
            resolution_status,
            handling_time_minutes,
            human_review_decision
        FROM tickets
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return tickets

init_database()


if "demo_mode" not in st.session_state:
    st.session_state["demo_mode"] = False


# Run Meko's asynchronous functions
def run_async(function):
    return asyncio.run(function)


# Extract memories from Meko response
def get_memories(response):
    try:
        memories = response.get("results", {}).get("memory", []) or []

        unique_memories = []
        seen = set()

        for memory in memories:
            text = memory.get("memory", "")
            normalized = " ".join(text.lower().split())

            score = memory.get(
                "raw_similarity_score",
                memory.get("score", 0)
            )

            # Initial demo relevance threshold
            if normalized and normalized not in seen and score >= 0.50:
                seen.add(normalized)
                unique_memories.append(memory)

        return unique_memories

    except (AttributeError, TypeError):
        return []


def agent1_memory_researcher(response):

    quality = response.get("match_quality", "unknown")
    hint = response.get("agent_hint", "")

    if quality == "high":
        decision = "STRONG_MATCH"
        explanation = "A potentially reusable previous solution was found."

    elif quality == "mid":
        decision = "PARTIAL_MATCH"
        explanation = "Similar solutions found. Check what is different."

    else:
        decision = "NO_CONFIDENT_MATCH"
        explanation = "Investigate this issue before proposing a solution."

    return {
        "decision": decision,
        "explanation": explanation,
        "meko_hint": hint
    }





def agent2_resolution_assistant(ticket, memories, research):

    if not memories:
        return {
            "status": "NEW_ISSUE",
            "recommendation": (
                "No relevant previous solution was found. "
                "Investigate the issue and test a new resolution."
            )
        }

    # Examine all retrieved memories
    approved_memories = [
        memory for memory in memories
        if memory.get("human_feedback") == "RELEVANT"
    ]

    rejected_memories = [
        memory for memory in memories
        if memory.get("human_feedback") == "NOT_RELEVANT"
    ]

    unreviewed_memories = [
        memory for memory in memories
        if memory.get("human_feedback", "NOT_REVIEWED")
        == "NOT_REVIEWED"
    ]

    # 1. Prioritize previously approved solutions
    if approved_memories:
        best_memory = approved_memories[0]
        previous_solution = best_memory.get("memory", "")

        return {
            "status": "REUSE_PREVIOUS_SOLUTION",
            "recommendation": (
                "A previously human-approved solution was found. "
                "Review and adapt it to the current customer's issue:\n\n"
                + previous_solution
            )
        }

    # 2. If every retrieved memory was rejected, investigate independently
    if rejected_memories and not unreviewed_memories:
        return {
            "status": "INVESTIGATE_NEW_SOLUTION",
            "recommendation": (
                "All retrieved previous solutions have been rejected "
                "by human reviewers. Investigate this issue independently."
            )
        }

    # 3. Handle unreviewed memories
    if unreviewed_memories:
        best_memory = unreviewed_memories[0]
        previous_solution = best_memory.get("memory", "")

        if research["decision"] == "STRONG_MATCH":
            return {
                "status": "REUSE_PREVIOUS_SOLUTION",
                "recommendation": (
                    "A strong but previously unreviewed match was found. "
                    "Verify that it applies before using it:\n\n"
                    + previous_solution
                )
            }

        if research["decision"] == "PARTIAL_MATCH":
            return {
                "status": "HUMAN_REVIEW_REQUIRED",
                "recommendation": (
                    "An unreviewed partial match was found. "
                    "A human reviewer must verify it before reuse:\n\n"
                    + previous_solution
                )
            }

    # 4. No suitable solution found
    return {
        "status": "INVESTIGATE_NEW_SOLUTION",
        "recommendation": (
            "No suitable approved solution was found. "
            "Investigate the issue independently."
        )
    }

# ---------------- SIDEBAR ----------------

st.sidebar.title("🧠 RecallDesk")
st.sidebar.caption("Never solve it twice.")

pages = [
    "Dashboard",
    "Submit Ticket",
    "Collective Memory",
    "Impact Analytics",
    "Ticket History"
]

# Read the page from the URL
current_page = st.query_params.get("page", "Dashboard")

if current_page not in pages:
    current_page = "Dashboard"

with st.sidebar:
    pages = [
        "Dashboard",
        "Submit Ticket",
        "Collective Memory",
        "Impact Analytics",
        "Ticket History"
    ]

    current_page = st.query_params.get("page", "Dashboard")

    default_page_index = (
        pages.index(current_page)
        if current_page in pages
        else 0
    )
    page = option_menu(
        menu_title="WORKSPACE",
        options=[
            "Dashboard",
            "Submit Ticket",
            "Collective Memory",
            "Impact Analytics",
            "Ticket History"
        ],
        icons=[
            "grid-1x2-fill",
            "ticket-perforated",
            "database",
            "bar-chart-line",
            "clock-history"
        ],
        menu_icon="layers",
        default_index=default_page_index,
        styles={
            "container": {
                "padding": "0!important",
                "background-color": "#111827",
                "border-radius": "0px",
                "border": "none"
            },
            "icon": {
                "color": "#94a3b8",
                "font-size": "18px"
            },
            "nav-link": {
                "color": "#cbd5e1",
                "font-size": "15px",
                "text-align": "left",
                "margin": "2px 0px",
                "padding": "9px 12px",
                "border-radius": "8px",
                "--hover-color": "#1e293b"
            },
            "nav-link-selected": {
                "background-color": "#2563eb",
                "color": "#ffffff",
                "font-weight": "600"
            },
            "menu-title": {
                "color": "#94a3b8",
                "font-size": "12px",
                "font-weight": "600",
                "letter-spacing": "1.5px"
            }
        }
    )
    if st.query_params.get("page") != page:
        st.query_params["page"] = page

    with st.sidebar:

        st.markdown("""
            <p style="
                color: #94a3b8;
                font-size: 12px;
                font-weight: 600;
                letter-spacing: 1.5px;
            ">
                ENVIRONMENT
            </p>
        """, unsafe_allow_html=True)

        st.session_state["demo_mode"] = st.toggle(
            "Enable Demo Mode",
            value=st.session_state["demo_mode"],
            help="Show illustrative sample data without changing real records."
        )

        if st.session_state["demo_mode"]:
            status_color = "#f59e0b"
            status_text = "Demo Mode"
            status_description = "Displaying simulated data"
        else:
            status_color = "#22c55e"
            status_text = "Live Mode"
            status_description = "Displaying actual records"

        st.markdown(f"""
            <div style="
                background: #1e293b;
                border: 1px solid #334155;
                border-radius: 10px;
                padding: 12px;
            ">
                <span style="color: {status_color};">
                    ●
                </span>
                <span style="
                    color: #f8fafc;
                    font-weight: 600;
                ">
                    {status_text}
                </span>
                <div style="
                    color: #94a3b8;
                    font-size: 12px;
                    margin-top: 5px;
                ">
                    {status_description}
                </div>
            </div>
        """, unsafe_allow_html=True)

        st.divider()

        st.markdown("""
            <div style="
                color: #94a3b8;
                font-size: 13px;
            ">
                ⚡ Powered by Meko MCP
            </div>
            <div style="
                color: #64748b;
                font-size: 11px;
                margin-top: 6px;
            ">
                RecallDesk · v1.0
            </div>
        """, unsafe_allow_html=True)

# Keep the URL synchronized with navigation
if st.query_params.get("page") != page:
    st.query_params["page"] = page

# ---------------- DASHBOARD ----------------


if page == "Dashboard":

    st.markdown("""
    <div style="
        padding: 28px 30px;
        border-radius: 16px;
        background: linear-gradient(120deg, #172554, #1d4ed8);
        margin-bottom: 22px;
    ">
        <div style="color: #bfdbfe; font-size: 13px;
                    font-weight: 600; letter-spacing: 1.5px;">
            SHARED INTELLIGENCE FOR SUPPORT TEAMS
        </div>
        <h1 style="color: white; margin: 8px 0 6px 0;">
            RecallDesk
        </h1>
        <p style="color: #dbeafe; font-size: 16px; margin: 0;">
            Every solved problem makes the next solution faster.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state["demo_mode"]:
        demo_tickets, demo_memories = get_demo_data()

        total_tickets = len(demo_tickets)
        memory_matches = sum(
            1 for ticket in demo_tickets if ticket["match_found"]
        )
        total_solutions = len(demo_memories)
        resolved_tickets = sum(
            1 for ticket in demo_tickets
            if ticket["resolution_status"] == "Resolved"
        )

        st.warning(
            "🎬 DEMO MODE — All records below are simulated examples."
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Tickets Processed", total_tickets)
        col2.metric("Memory-Assisted Tickets", memory_matches)
        col3.metric("Solutions Saved", total_solutions)
        col4.metric(
            "Memory Match Rate",
            f"{memory_matches / total_tickets * 100:.0f}%"
        )

        st.divider()
        st.subheader("Sample Ticket Activity")
        st.dataframe(demo_tickets, use_container_width=True)

        st.subheader("Sample Shared Solutions")
        for memory in demo_memories:
            with st.expander(f"📚 {memory['category']}"):
                st.write(memory["solution"])

    else:
        
        conn = sqlite3.connect("recalldesk.db")

        total_tickets = conn.execute(
            "SELECT COUNT(*) FROM tickets"
        ).fetchone()[0]

        resolved_tickets = conn.execute(
            "SELECT COUNT(*) FROM tickets WHERE resolution_status = 'Resolved'"
        ).fetchone()[0]

        memory_matches = conn.execute(
            "SELECT COUNT(*) FROM tickets WHERE match_found = 1"
        ).fetchone()[0]

        total_solutions = conn.execute(
            "SELECT COUNT(*) FROM saved_solutions"
        ).fetchone()[0]

        conn.close()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Tickets Processed", total_tickets)
        col2.metric("Memory Matches", memory_matches)
        col3.metric("Resolved Tickets", resolved_tickets)
        col4.metric("Solutions Saved", total_solutions)

        st.caption(
            "Live figures from your RecallDesk SQLite database."
        )


        st.divider()

        st.subheader("How RecallDesk works")

        st.caption(
            "From customer issue to reusable team knowledge."
        )

        workflow = [
            ("01", "🎫", "Submit", 
            "Customer raises a support ticket."),

            ("02", "🔍", "Retrieve", 
            "Agent 1 searches collective memory."),

            ("03", "🧠", "Assist", 
            "Agent 2 recommends a resolution."),

            ("04", "🛡️", "Verify", 
            "Human reviews the proposed solution."),

            ("05", "💾", "Remember", 
            "Verified knowledge is saved for future use.")
        ]

        columns = st.columns(5)

        for column, (number, icon, title, description) in zip(
            columns, workflow
        ):
            with column:
                st.markdown(f"""
                <div style="
                    background: #ffffff;
                    border: 1px solid #e2e8f0;
                    border-radius: 14px;
                    padding: 20px 16px;
                    min-height: 210px;
                    box-shadow: 0 3px 12px rgba(0,0,0,0.03);
                ">
                    <div style="
                        color: #2563eb;
                        font-size: 12px;
                        font-weight: 700;
                        letter-spacing: 1px;
                    ">
                        STEP {number}
                    </div>
                    <div style="
                        font-size: 32px;
                        margin: 14px 0;
                    ">
                        {icon}
                    </div>
                    <div style="
                        font-size: 18px;
                        font-weight: 700;
                        color: #172033;
                        margin-bottom: 8px;
                    ">
                        {title}
                    </div>
                    <div style="
                        color: #64748b;
                        font-size: 14px;
                        line-height: 1.6;
                    ">
                        {description}
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.write("")

        st.info(
            "🔄 Every verified solution becomes reusable "
            "knowledge for future tickets."
        )


# ---------------- SUBMIT TICKET ----------------

elif page == "Submit Ticket":

    st.markdown("""
    <div style="padding: 24px 28px; border-radius: 16px; background: linear-gradient(120deg, #172554, #1d4ed8); margin-bottom: 24px;">
        <div style="color: #bfdbfe; font-size: 12px; font-weight: 600; letter-spacing: 1.5px;">
            SUPPORT WORKSPACE
        </div>
        <h1 style="color: #ffffff; margin: 8px 0; font-size: 32px;">
            Submit a Ticket
        </h1>
        <p style="color: #dbeafe; font-size: 15px; margin: 0;">
            Resolve customer issues faster with collective intelligence.
        </p>
    </div>
    """, unsafe_allow_html=True)

    demo_mode = st.session_state["demo_mode"]

    if demo_mode:
        st.warning("🎬 DEMO MODE — Ticket activity is simulated. No real records will be changed.")

    with st.form("ticket_form"):

        st.markdown("### 🎫 Ticket Details")
        st.caption(
            "Provide the customer issue details to find "
            "relevant solutions from collective memory."
        )
        st.divider()

        ticket_title = st.text_input(
            "Issue title",
            placeholder="Customer cannot log in"
        )

        ticket_description = st.text_area(
            "Describe the problem",
            placeholder="Explain what happened and what the customer has tried..."
        )

        category = st.selectbox(
            "Category",
            ["Login", "Payment", "Technical", "Account", "Other"]
        )

        submitted = st.form_submit_button(
            "🔍 Search Collective Memory",
            use_container_width=True
        )

    if submitted:

        if not ticket_title.strip() or not ticket_description.strip():
            st.warning("Please enter both the issue title and description.")

        else:
            query = (
                f"Category: {category}. "
                f"Issue: {ticket_title}. "
                f"Details: {ticket_description}"
            )

            ticket_started_at = datetime.now()
            st.session_state["ticket_started_at"] = ticket_started_at

            # Clear previous ticket outcome
            st.session_state.pop("resolution_saved", None)
            st.session_state.pop("resolution_ticket_id", None)

            st.session_state["ticket"] = {
                "title": ticket_title,
                "description": ticket_description,
                "category": category
            }

            st.session_state["human_review_decision"] = None
            with st.spinner("Searching your team's shared memory..."):

                try:

                    if demo_mode:
                        # Simulated memory search — no Meko call
                        _, demo_memories = get_demo_data()

                        # Include solutions saved during this demo session
                        saved_demo_memories = st.session_state.get(
                            "demo_saved_memories", []
                        )

                        all_demo_memories = demo_memories + saved_demo_memories

                        # Search memories belonging to the same category
                        matched = [
                            memory for memory in all_demo_memories
                            if memory["category"].lower() == category.lower()
                        ]

                        memories = [
                            {
                                "memory": memory["solution"],
                                "raw_similarity_score": 0.85
                            }
                            for memory in matched[:1]
                        ]

                        response = {
                            "match_quality": "high" if memories else "none",
                            "agent_hint": (
                                "A relevant demo solution was found."
                                if memories
                                else "No matching demo solution was found. Investigate this issue."
                            )
                        }

                        ticket_id = (
                            "DEMO-" + str(int(datetime.now().timestamp()))
                        )
                        # Store submitted ticket in demo session
                        if "demo_submitted_tickets" not in st.session_state:
                            st.session_state["demo_submitted_tickets"] = []

                        st.session_state["demo_submitted_tickets"].append((
                            ticket_id,
                            ticket_title,
                            category,
                            int(bool(memories)),
                            response.get("match_quality", "unknown"),
                            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "Pending",
                            None
                        ))

                    else:

                        # Real Meko memory search
                        response = run_async(search_memory(query))
                        memories = get_memories(response)

                        # Attach previous human-review feedback to each memory
                        feedback = get_reviewed_solution_feedback()

                        for memory in memories:
                            solution_text = memory.get("memory", "").strip()

                            memory["human_feedback"] = feedback.get(
                                solution_text,
                                "NOT_REVIEWED"
                            )

                        ticket_id = record_ticket(
                            ticket_title,
                            category,
                            bool(memories),
                            response.get("match_quality", "unknown")
                        )

                    st.session_state["ticket_id"] = ticket_id
                    st.session_state["ticket_demo_mode"] = demo_mode
                    st.session_state["memories"] = memories
                    st.session_state["search_response"] = response

                except Exception as error:
                    st.error(f"Memory search failed: {error}")

    # Display results only for the current mode
    if (
        "ticket" in st.session_state
        and st.session_state.get("ticket_demo_mode") == demo_mode
    ):

        st.divider()
        st.subheader("⚡ Intelligent Resolution Workflow")
        st.caption(
            "Collective memory retrieval and resolution assistance."
        )

        memories = st.session_state.get("memories", [])
        response = st.session_state.get("search_response", {})

        research = agent1_memory_researcher(response)

        resolution = agent2_resolution_assistant(
            st.session_state["ticket"],
            memories,
            research
        )

        agent1_col, agent2_col = st.columns(2)

        with agent1_col:

            if research["decision"] == "STRONG_MATCH":
                st.success("Strong potential match found!")
            elif research["decision"] == "PARTIAL_MATCH":
                st.warning("Partial match — review required")
            else:
                st.info("No confident match")

            st.markdown("""
            <div class="agent-card">
                <div class="agent-label">AGENT 01</div>
                <div class="agent-title">🔎 Memory Researcher</div>
                <div class="agent-description">Searches collective memory to identify previously solved customer issues.</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("**Research findings**")
            st.write(research["explanation"])

            if research["meko_hint"]:
                st.caption(
                    f"Meko guidance: {research['meko_hint']}"
                )

        with agent2_col:

            status = resolution["status"]

            if status == "REUSE_PREVIOUS_SOLUTION":
                st.success("Previous solution recommended")
            elif status == "HUMAN_REVIEW_REQUIRED":
                st.warning("Human review required")
            elif status == "NEW_ISSUE":
                st.info("New issue detected")
            else:
                st.info("Fresh investigation recommended")

            st.markdown("""
            <div class="agent-card">
                <div class="agent-label">AGENT 02</div>
                <div class="agent-title">🧠 Resolution Assistant</div>
                <div class="agent-description">Evaluates retrieved knowledge and recommends the next resolution action.</div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(
                "View detailed recommendation",
                expanded=False
            ):
                st.write(resolution["recommendation"])

        st.divider()
        st.subheader("Resolution Decision")
        
        decision = st.session_state.get("human_review_decision")

        if resolution["status"] == "HUMAN_REVIEW_REQUIRED":

            st.markdown("""
            <div style="background: #ffffff; border: 1px solid #e2e8f0; border-left: 5px solid #2563eb; border-radius: 12px; padding: 20px;">
                <div style="color: #2563eb; font-size: 12px; font-weight: 700; letter-spacing: 1.5px;">HUMAN-IN-THE-LOOP</div>
                <h3 style="color: #172033; margin: 8px 0;">🛡️ Human Verification</h3>
                <p style="color: #64748b; font-size: 14px;">Review the retrieved solution before approving it for reuse. Your feedback helps guide future resolution decisions.</p>
            </div>
            """, unsafe_allow_html=True)

            st.write("**Is the retrieved solution relevant to this issue?**")

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "✅ Mark as Relevant",
                    key="mark_relevant",
                    use_container_width=True,
                    type="primary"
                ):
                    st.session_state["human_review_decision"] = "RELEVANT"

                    ticket_id = st.session_state.get("ticket_id")

                    if demo_mode:
                        st.session_state.setdefault(
                            "demo_review_decisions", {}
                        )[ticket_id] = "RELEVANT"

                    elif ticket_id is not None:
                        update_human_review_decision(
                            ticket_id,
                            "RELEVANT",
                            st.session_state["memories"][0]["memory"]
                            if st.session_state.get("memories") else None
                        )

            with col2:
                if st.button(
                    "❌ Not Relevant",
                    key="mark_not_relevant",
                    use_container_width=True,
                    type="secondary"
                ):
                    st.session_state["human_review_decision"] = "NOT_RELEVANT"

                    ticket_id = st.session_state.get("ticket_id")

                    if demo_mode:
                        st.session_state.setdefault(
                            "demo_review_decisions", {}
                        )[ticket_id] = "NOT_RELEVANT"

                    elif ticket_id is not None:
                        update_human_review_decision(
                        ticket_id,
                        "NOT_RELEVANT",
                        st.session_state["memories"][0]["memory"]
                        if st.session_state.get("memories") else None
                    )

            decision = st.session_state.get("human_review_decision")

            if decision == "RELEVANT":
                resolution["status"] = "REUSE_PREVIOUS_SOLUTION"
                resolution["recommendation"] = (
                    "Human reviewer approved the previous solution. "
                    "Agent 2 recommends reusing it after checking that it "
                    "fits the current customer's issue."
                )

                st.success("HUMAN_REVIEW_APPROVED")
                st.success(resolution["status"])
                st.write(resolution["recommendation"])

            elif decision == "NOT_RELEVANT":
                resolution["status"] = "INVESTIGATE_NEW_SOLUTION"
                resolution["recommendation"] = (
                    "Human reviewer rejected the previous solution. "
                    "Agent 2 recommends investigating this issue independently."
                )

                st.warning("HUMAN_REVIEW_REJECTED")
                st.warning(resolution["status"])
                st.write(resolution["recommendation"])

            else:
                st.info("HUMAN_REVIEW_REQUIRED")
                st.write(resolution["recommendation"])


        # Previous solutions
        if memories:

            st.success(f"Found {len(memories)} potentially relevant memories.")

            for index, memory in enumerate(memories[:5], start=1):

                with st.container(border=True):

                    st.markdown(f"**Previous solution #{index}**")
                    st.write(memory.get("memory", "No memory text available."))

                    score = memory.get("raw_similarity_score")

                    if score is not None:
                        st.caption(f"Similarity score: {score:.2f}")

                    # Display previous human-review feedback
                    feedback_status = memory.get(
                        "human_feedback",
                        "NOT_REVIEWED"
                    )

                    if feedback_status == "RELEVANT":
                        st.success("✅ Previously approved by a human reviewer")

                    elif feedback_status == "NOT_RELEVANT":
                        st.error("❌ Previously rejected by a human reviewer")

                    else:
                        st.info("ℹ️ No previous human review")

            st.info(
                "Review these suggestions carefully. "
                "A similar issue does not guarantee the same solution."
            )

        else:
            st.warning(
                "No previous solution was found. "
                "This issue may need fresh investigation."
            )

        st.divider()
        st.subheader("📋 Confirm Ticket Resolution")

        st.write(
            "After reviewing the issue, select its actual outcome. "
            "Finding a matching memory does not automatically mean the issue is resolved."
        )

        col1, col2, col3 = st.columns(3)

        selected_status = None

        with col1:
            if st.button("✅ Resolved", use_container_width=True):
                selected_status = "Resolved"

        with col2:
            if st.button("❌ Unresolved", use_container_width=True):
                selected_status = "Unresolved"

        with col3:
            if st.button("🚨 Escalated", use_container_width=True):
                selected_status = "Escalated"

        if selected_status:

            ticket_id = st.session_state.get("ticket_id")
            started_at = st.session_state.get("ticket_started_at")

            if ticket_id is None or started_at is None:
                st.error("Ticket information is missing. Please submit the ticket again.")

            else:

                handling_time = (
                    datetime.now() - started_at
                ).total_seconds() / 60

                if demo_mode:

                    demo_tickets = st.session_state.get(
                        "demo_submitted_tickets", []
                    )

                    for index, row in enumerate(demo_tickets):

                        if row[0] == ticket_id:

                            updated_row = list(row)
                            updated_row[6] = selected_status
                            updated_row[7] = handling_time

                            demo_tickets[index] = tuple(updated_row)
                            break

                else:

                    update_ticket_resolution(
                        ticket_id,
                        selected_status,
                        handling_time
                    )

                st.session_state["resolution_saved"] = selected_status
                st.session_state["resolution_ticket_id"] = ticket_id

                st.success(
                    f"Ticket marked as {selected_status}. "
                    f"Handling time: {handling_time:.2f} minutes."
                )

        if (
            st.session_state.get("resolution_ticket_id")
            == st.session_state.get("ticket_id")
            and st.session_state.get("resolution_saved")
        ):
            st.caption(
                f"Recorded outcome: {st.session_state['resolution_saved']}"
            )

        st.divider()
        st.subheader("✅ Verify and Save a Solution")

        st.write(
            "After investigating the ticket, enter the solution "
            "that your team has tested and verified."
        )

        solution = st.text_area(
            "Verified solution",
            key="verified_solution",
            placeholder="Describe the steps that successfully resolved the issue..."
        )

        if st.button("💾 Save Verified Solution", use_container_width=True):

            if not solution.strip():
                st.warning("Enter a solution before saving.")

            else:

                ticket = st.session_state["ticket"]

                memory_text = (
                    f"SUPPORT ISSUE: {ticket['title']}. "
                    f"CATEGORY: {ticket['category']}. "
                    f"DETAILS: {ticket['description']}. "
                    f"VERIFIED SOLUTION: {solution.strip()}"
                )

                if demo_mode:

                    # Save only in Streamlit session — never to Meko
                    if "demo_saved_memories" not in st.session_state:
                        st.session_state["demo_saved_memories"] = []

                    st.session_state["demo_saved_memories"].append({
                        "category": ticket["category"],
                        "solution": (
                            "DEMO EXAMPLE — " + memory_text
                        )
                    })

                    st.success(
                        "Demo solution saved in this session only. "
                        "It was NOT sent to Meko."
                    )

                else:

                    with st.spinner("Saving solution to collective memory..."):

                        try:
                            result = run_async(save_memory(memory_text))
                            record_solution(ticket["category"])

                            st.success("Verified solution saved successfully!")
                            st.json(result)

                        except Exception as error:
                            st.error(f"Could not save solution: {error}")


# ---------------- COLLECTIVE MEMORY ----------------

elif page == "Collective Memory":

    st.markdown("""
    <div style="padding: 24px 28px; border-radius: 16px; background: linear-gradient(120deg, #172554, #1d4ed8); margin-bottom: 24px;">
        <div style="color: #bfdbfe; font-size: 12px; font-weight: 600; letter-spacing: 1.5px;">SHARED KNOWLEDGE BASE</div>
        <h1 style="color: #ffffff; margin: 8px 0; font-size: 32px;">Collective Memory</h1>
        <p style="color: #dbeafe; font-size: 15px; margin: 0;">Discover, retrieve and reuse your team's accumulated knowledge.</p>
    </div>
    """, unsafe_allow_html=True)

    demo_mode = st.session_state["demo_mode"]

    if demo_mode:
        st.warning(
            "🎬 DEMO MODE — Showing simulated memories only."
        )

    with st.form("collective_memory_search"):
        query = st.text_input(
            "Search previous solutions",
            placeholder="e.g. password reset login problem"
        )
        search_clicked = st.form_submit_button("Search Memory")

    if search_clicked:

        if not query.strip():
            st.warning("Enter a search query.")

        else:

            if demo_mode:

                _, demo_memories = get_demo_data()

                saved_demo_memories = st.session_state.get(
                    "demo_saved_memories", []
                )

                all_memories = demo_memories + saved_demo_memories

                matched_memories = [
                    memory for memory in all_memories
                    if query.lower() in memory["category"].lower()
                    or query.lower() in memory["solution"].lower()
                ]

                if matched_memories:

                    for index, memory in enumerate(
                        matched_memories, start=1
                    ):

                        with st.container(border=True):
                            st.markdown(f"**Demo Memory #{index}**")
                            st.write(memory["solution"])
                            st.caption(
                                f"Category: {memory['category']}"
                            )

                else:
                    st.info("No matching demo memories found.")

            else:

                with st.spinner("Searching..."):

                    try:
                        response = run_async(search_memory(query))
                        memories = get_memories(response)

                        feedback = get_reviewed_solution_feedback()

                        for memory in memories:
                            solution_text = memory.get("memory", "")

                            normalized_solution = normalize_solution(solution_text)

                            memory["human_feedback"] = feedback.get(
                                normalized_solution,
                                "NOT_REVIEWED"
                            )


                        if memories:

                            for index, memory in enumerate(
                                memories, start=1
                            ):

                                with st.container(border=True):
                                    st.markdown(f"**Memory #{index}**")
                                    st.write(
                                        memory.get("memory", "")
                                    )

                                    score = memory.get(
                                        "raw_similarity_score"
                                    )

                                    if score is not None:
                                        st.caption(
                                            f"Similarity: {score:.2f}"
                                        )

                                    feedback_status = memory.get(
                                        "human_feedback",
                                        "NOT_REVIEWED"
                                    )

                                    if feedback_status == "RELEVANT":
                                        st.success("✓ Previously approved by a human reviewer")

                                    elif feedback_status == "NOT_RELEVANT":
                                        st.error("✕ Previously rejected by a human reviewer")

                                    else:
                                        st.info("ℹ No previous human review")

                        else:
                            st.info("No matching memories found.")

                    except Exception as error:
                        st.error(f"Search failed: {error}")

# ---------------- IMPACT ANALYTICS ----------------

elif page == "Impact Analytics":

    st.markdown("""
    <div style="padding: 24px 28px; border-radius: 16px; background: linear-gradient(120deg, #172554, #1d4ed8); margin-bottom: 24px;">
        <div style="color: #bfdbfe; font-size: 12px; font-weight: 600; letter-spacing: 1.5px;">PERFORMANCE & INTELLIGENCE</div>
        <h1 style="color: #ffffff; margin: 8px 0; font-size: 32px;">Impact Analytics</h1>
        <p style="color: #dbeafe; font-size: 15px; margin: 0;">Measure the value of collective memory and continuous learning.</p>
    </div>
    """, unsafe_allow_html=True)   
    
    if st.session_state["demo_mode"]:

        # Original simulated sample tickets
        sample_tickets = [
            (101, "Unable to reset account password", "Login", 1,
            "high", "SIMULATED DEMO", "Resolved", 1.2),

            (102, "Payment deducted but order not confirmed", "Payment", 1,
            "high", "SIMULATED DEMO", "Resolved", 0.8),

            (103, "Customer cannot access registered email", "Account", 0,
            "none", "SIMULATED DEMO", "Escalated", 3.5),

            (104, "Refund status not updated", "Payment", 1,
            "mid", "SIMULATED DEMO", "Unresolved", 2.1),

            (105, "Two-factor authentication issue", "Login", 0,
            "none", "SIMULATED DEMO", "Pending", None),
        ]

        # Include tickets submitted in this demo session
        submitted_tickets = st.session_state.get(
            "demo_submitted_tickets", []
        )

        all_demo_tickets = sample_tickets + submitted_tickets

        # Demo Mode human review analytics
        demo_decisions = st.session_state.get(
            "demo_review_decisions", {}
        )

        total_human_reviews = len(demo_decisions)

        relevant_reviews = sum(
            decision == "RELEVANT"
            for decision in demo_decisions.values()
        )

        not_relevant_reviews = sum(
            decision == "NOT_RELEVANT"
            for decision in demo_decisions.values()
        )

        pending_reviews = sum(
            row[4] == "mid" and row[0] not in demo_decisions
            for row in all_demo_tickets
        )

        total = len(all_demo_tickets)

        matches = sum(row[3] for row in all_demo_tickets)

        resolved = sum(
            row[6] == "Resolved" for row in all_demo_tickets
        )

        unresolved = sum(
            row[6] == "Unresolved" for row in all_demo_tickets
        )

        escalated = sum(
            row[6] == "Escalated" for row in all_demo_tickets
        )

        resolution_rate = (
            resolved / total * 100 if total else 0
        )

        # Calculate recorded handling times
        recorded_times = [
            row[7] for row in all_demo_tickets
            if row[7] is not None
        ]

        avg_time = (
            sum(recorded_times) / len(recorded_times)
            if recorded_times else 0
        )

        memory_times = [
            row[7] for row in all_demo_tickets
            if row[3] and row[7] is not None
        ]

        fresh_times = [
            row[7] for row in all_demo_tickets
            if not row[3] and row[7] is not None
        ]

        memory_avg = (
            sum(memory_times) / len(memory_times)
            if memory_times else None
        )

        fresh_avg = (
            sum(fresh_times) / len(fresh_times)
            if fresh_times else None
        )

        # Calculate category breakdown
        category_counts = {}

        for row in all_demo_tickets:
            category = row[2]

            if category not in category_counts:
                category_counts[category] = [0, 0]

            category_counts[category][0] += 1
            category_counts[category][1] += int(bool(row[3]))

        category_data = [
            (category, values[0], values[1])
            for category, values in category_counts.items()
        ]

        # Recent ticket activity
        recent_tickets = [
            (row[0], row[2], row[4], row[5], row[3])
            for row in reversed(all_demo_tickets)
        ][:10]

        data = {
            "total_tickets": total,
            "memory_matches": matches,
            "total_solutions": (
                2 + len(st.session_state.get("demo_saved_memories", []))
            ),
            "resolved_tickets": resolved,
            "unresolved_tickets": unresolved,
            "escalated_tickets": escalated,
            "resolution_rate": resolution_rate,
            "avg_handling_time": avg_time,
            "memory_assisted_time": memory_avg,
            "fresh_investigation_time": fresh_avg,
            "category_data": category_data,
            "recent_tickets": recent_tickets,
            "total_human_reviews": total_human_reviews,
            "relevant_reviews": relevant_reviews,
            "not_relevant_reviews": not_relevant_reviews,
            "pending_reviews": pending_reviews,
        }

        st.warning(
            "🎬 DEMO MODE — All analytics below use simulated data."
        )

    else:
        data = get_analytics_data()

    total = data["total_tickets"]
    matches = data["memory_matches"]
    solutions = data["total_solutions"]

    match_rate = (
        (matches / total) * 100
        if total > 0 else 0
    )
    import plotly.graph_objects as go

    # ---------------- OVERVIEW ----------------

    st.subheader("📊 Performance Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Tickets Processed", total)
    col2.metric("Memory Matches", matches)
    col3.metric("Solutions Saved", solutions)
    col4.metric("Memory Match Rate", f"{match_rate:.1f}%")

    st.caption(
        "Memory matches indicate retrieved knowledge, "
        "not necessarily successful solution reuse."
    )

    st.divider()

    # ---------------- DONUT CHARTS ----------------

    def analytics_donut(labels, values, colors, center_text):
        fig = go.Figure(
            data=[go.Pie(
                labels=labels,
                values=values,
                hole=0.75,
                marker=dict(colors=colors),
                textinfo="none",
                sort=False
            )]
        )

        fig.update_layout(
            height=300,
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            font=dict(
                family="Arial",
                size=13,
                color="#334155"
            ),
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.08
            ),
            annotations=[
                dict(
                    text=center_text,
                    x=0.5,
                    y=0.5,
                    font=dict(
                        size=28,
                        color="#172033"
                    ),
                    showarrow=False
                )
            ]
        )

        return fig

    chart1, chart2 = st.columns(2)

    with chart1:
        st.markdown("### 🧠 Collective Memory Performance")

        if total > 0:
            fig = analytics_donut(
                ["Memory Found", "No Match"],
                [matches, total - matches],
                ["#2563eb", "#e2e8f0"],
                f"{match_rate:.1f}%"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                key="memory_donut"
            )
        else:
            st.info("No ticket data available.")

    with chart2:
        st.markdown("### ✅ Resolution Performance")

        if total > 0:
            pending = max(
                0,
                total
                - data["resolved_tickets"]
                - data["unresolved_tickets"]
                - data["escalated_tickets"]
            )

            fig = analytics_donut(
                [
                    "Resolved",
                    "Unresolved",
                    "Escalated",
                    "Pending"
                ],
                [
                    data["resolved_tickets"],
                    data["unresolved_tickets"],
                    data["escalated_tickets"],
                    pending
                ],
                [
                    "#16a34a",
                    "#ef4444",
                    "#f59e0b",
                    "#cbd5e1"
                ],
                f'{data["resolution_rate"]:.1f}%'
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                key="resolution_donut"
            )
        else:
            st.info("No resolution data available.")

    # ---------------- RESOLUTION METRICS ----------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Resolved", data["resolved_tickets"])
    col2.metric("Unresolved", data["unresolved_tickets"])
    col3.metric("Escalated", data["escalated_tickets"])

    col4.metric(
        "Avg. Handling Time",
        f'{data["avg_handling_time"]:.2f} min'
        if data["avg_handling_time"] is not None
        else "N/A"
    )

    st.caption(
        "Resolution rate = resolved tickets / total tickets. "
        "Pending tickets are included."
    )

    st.divider()

    # ---------------- HUMAN REVIEW ----------------

    st.subheader("🛡️ Human Review Analytics")

    st.caption(
        "Track human verification and solution quality."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Reviews",
        data["total_human_reviews"]
    )

    col2.metric(
        "Relevant",
        data["relevant_reviews"]
    )

    col3.metric(
        "Not Relevant",
        data["not_relevant_reviews"]
    )

    col4.metric(
        "Pending Reviews",
        data["pending_reviews"]
    )

    st.caption(
        "Pending reviews are partial matches awaiting "
        "a human decision."
    )

    st.divider()

    # ---------------- MEMORY IMPACT ----------------

    st.subheader("⚡ Collective Memory Impact")

    st.caption(
        "Compare recorded handling times for tickets "
        "with and without memory matches."
    )

    memory_time = data["memory_assisted_time"]
    fresh_time = data["fresh_investigation_time"]

    col1, col2 = st.columns(2)

    col1.metric(
        "With Memory Match",
        f"{memory_time:.2f} min"
        if memory_time is not None else "N/A"
    )

    col2.metric(
        "Without Memory Match",
        f"{fresh_time:.2f} min"
        if fresh_time is not None else "N/A"
    )

    if memory_time is not None and fresh_time is not None:

        fig = go.Figure(
            go.Bar(
                x=[memory_time, fresh_time],
                y=[
                    "With Memory Match",
                    "Without Memory Match"
                ],
                orientation="h",
                marker_color=[
                    "#2563eb",
                    "#94a3b8"
                ],
                text=[
                    f"{memory_time:.2f} min",
                    f"{fresh_time:.2f} min"
                ],
                textposition="auto"
            )
        )

        fig.update_layout(
            template="plotly_white",
            height=260,
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            margin=dict(l=20, r=30, t=20, b=20),
            xaxis_title="Average time (minutes)",
            yaxis=dict(autorange="reversed"),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="handling_time_chart"
        )

        difference = fresh_time - memory_time

        if difference > 0:
            st.success(
                f"Tickets with memory matches took "
                f"{difference:.2f} fewer minutes "
                "on average in this dataset."
            )

        elif difference < 0:
            st.info(
                f"Tickets with memory matches took "
                f"{abs(difference):.2f} more minutes "
                "on average in this dataset."
            )

        else:
            st.info(
                "Both groups have the same "
                "average handling time."
            )

    else:
        st.info(
            "More ticket records with handling times "
            "are needed for comparison."
        )

    st.caption(
        "Observed comparison, not proof of causation. "
        "Only tickets with recorded handling times "
        "are included."
    )

    st.divider()

    # ---------------- CATEGORY ANALYTICS ----------------

    st.subheader("📁 Ticket Category Breakdown")

    if data["category_data"]:

        categories = [
            row[0] for row in data["category_data"]
        ]

        ticket_counts = [
            row[1] for row in data["category_data"]
        ]

        match_counts = [
            row[2] for row in data["category_data"]
        ]

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                name="Total Tickets",
                x=categories,
                y=ticket_counts,
                marker_color="#2563eb"
            )
        )

        fig.add_trace(
            go.Bar(
                name="Memory Matches",
                x=categories,
                y=match_counts,
                marker_color="#60a5fa"
            )
        )

        fig.update_layout(
            template="plotly_white",
            barmode="group",
            height=350,
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(orientation="h"),
            yaxis_title="Number of Tickets",
            yaxis=dict(rangemode="tozero")
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="category_chart"
        )

        with st.expander("View detailed category data"):

            category_rows = [
                {
                    "Category": row[0],
                    "Total Tickets": row[1],
                    "Memory Matches": row[2]
                }
                for row in data["category_data"]
            ]

            st.dataframe(
                category_rows,
                use_container_width=True,
                hide_index=True
            )

    else:
        st.info("No ticket activity recorded yet.")

    st.divider()

    # ---------------- RECENT ACTIVITY ----------------

    st.subheader("🕒 Recent Ticket Activity")

    if data["recent_tickets"]:

        recent_rows = [
            {
                "Ticket": row[0],
                "Category": row[1],
                "Match Quality": row[2],
                "Date": row[3][:19].replace("T", " "),
                "Memory Found": "Yes" if row[4] else "No"
            }
            for row in data["recent_tickets"]
        ]

        st.dataframe(
            recent_rows,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No recent tickets available.")

    st.divider()

    st.caption(
        "RecallDesk Analytics • Powered by collective memory. "
        "Metrics are based on ticket searches, recorded "
        "outcomes, human reviews and solution saves."
    )


# ---------------- TICKET HISTORY ----------------

elif page == "Ticket History":

    st.markdown("""
    <div style="padding: 24px 28px; border-radius: 16px; background: linear-gradient(120deg, #172554, #1d4ed8); margin-bottom: 24px;">
        <div style="color: #bfdbfe; font-size: 12px; font-weight: 600; letter-spacing: 1.5px;">SUPPORT OPERATIONS</div>
        <h1 style="color: #ffffff; margin: 8px 0; font-size: 32px;">Ticket History</h1>
        <p style="color: #dbeafe; font-size: 15px; margin: 0;">Track customer issues, resolution outcomes and memory retrieval activity.</p>
    </div>
    """, unsafe_allow_html=True)

    
    if st.session_state["demo_mode"]:

        tickets = [
            (
                101,
                "Unable to reset account password",
                "Login",
                1,
                "high",
                "SIMULATED DEMO",
                "Resolved",
                1.2
            ),
            (
                102,
                "Payment deducted but order not confirmed",
                "Payment",
                1,
                "high",
                "SIMULATED DEMO",
                "Resolved",
                0.8
            ),
            (
                103,
                "Customer cannot access registered email",
                "Account",
                0,
                "none",
                "SIMULATED DEMO",
                "Escalated",
                3.5
            ),
            (
                104,
                "Refund status not updated",
                "Payment",
                1,
                "mid",
                "SIMULATED DEMO",
                "Unresolved",
                2.1
            ),
            (
                105,
                "Two-factor authentication issue",
                "Login",
                0,
                "none",
                "SIMULATED DEMO",
                "Pending",
                None
            )
        ]

        tickets.extend(
            st.session_state.get("demo_submitted_tickets", [])
        )
        st.warning(
            "🎬 DEMO MODE — These tickets are simulated examples."
        )

    else:
        tickets = get_ticket_history()

    status_filter = st.selectbox(
        "Filter by resolution status",
        ["All", "Pending", "Resolved", "Unresolved", "Escalated"]
    )

    if status_filter != "All":
        tickets = [
            ticket for ticket in tickets
            if (ticket[6] or "Pending") == status_filter
        ]

    search_query = st.text_input(
        "🔎 Search tickets",
        placeholder="Search by ticket title or category..."
    )

    if search_query.strip():
        tickets = [
            ticket for ticket in tickets
            if search_query.lower() in ticket[1].lower()
            or search_query.lower() in ticket[2].lower()
        ]
    
    if tickets:

        history_rows = [
            {
                "Ticket ID": row[0],
                "Title": row[1],
                "Category": row[2],
                "Memory Match": "Yes" if row[3] else "No",
                "Match Quality": row[4],
                "Created At": row[5],
                "Resolution Status": (
                    "🟢 Resolved" if row[6] == "Resolved"
                    else "🔴 Unresolved" if row[6] == "Unresolved"
                    else "🟠 Escalated" if row[6] == "Escalated"
                    else "🟡 Pending"
                ),
                "Handling Time (min)": (
                    round(row[7], 2) if row[7] is not None else "—"
                ),
                "Human Review": (
                    "✅ Relevant" if len(row) > 8 and row[8] == "RELEVANT"
                    else "❌ Not Relevant" if len(row) > 8 and row[8] == "NOT_RELEVANT"
                    else "—"
                )
            }
            for row in tickets
        ]

        st.dataframe(
            history_rows,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("🔍 Ticket Details")

        ticket_options = {
            f"#{row[0]} - {row[1]}": row
            for row in tickets
        }

        selected_ticket = st.selectbox(
            "Select a ticket",
            list(ticket_options.keys())
        )

        ticket = ticket_options[selected_ticket]

        st.markdown(f"**Ticket:** {ticket[1]}")
        st.markdown(f"**Category:** {ticket[2]}")
        st.markdown(f"**Memory Match:** {'Yes' if ticket[3] else 'No'}")
        st.markdown(f"**Match Quality:** {ticket[4]}")
        st.markdown(f"**Resolution Status:** {ticket[6] or 'Pending'}")
        human_review = (
            ticket[8] if len(ticket) > 8 else None
        )

        if human_review == "RELEVANT":
            st.markdown("**Human Review:** ✅ Relevant")
        elif human_review == "NOT_RELEVANT":
            st.markdown("**Human Review:** ❌ Not Relevant")
        else:
            st.markdown("**Human Review:** Not reviewed")

        if ticket[7] is not None:
            st.markdown(
                f"**Handling Time:** {ticket[7]:.2f} minutes"
            )
        else:
            st.markdown("**Handling Time:** Not recorded")

    else:
        st.info("No tickets have been submitted yet.")



