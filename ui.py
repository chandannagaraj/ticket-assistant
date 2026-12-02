import time
import streamlit as st
from graph_app import app as ticket_graph
import store

store.init_db()
st.set_page_config(page_title="Support Desk", page_icon="🎧", layout="wide")

URGENCY_ORDER = {"high": 0, "medium": 1, "low": 2}
URGENCY_COLOR = {"high": "red", "medium": "orange", "low": "green"}

SAMPLE_TICKETS = [
    ("Priya Sharma", "priya@example.com",
     "Hi, I noticed two charges for my subscription this month. Could you please refund one of them?"),
    ("Rahul Mehta", "rahul@example.com",
     "The reports page keeps crashing and my whole team can't work. We have a client meeting in an hour."),
    ("Anita Rao", "anita@example.com",
     "How can I change the email address linked to my account?"),
    ("Daniel Joseph", "daniel@example.com",
     "I have emailed three times this week and nobody has replied. Really disappointed with the service."),
    ("Meera Nair", "meera@example.com",
     "Do you offer discounts for students?"),
    ("Karthik Iyer", "karthik@example.com",
     "I forgot my password and the reset email is not arriving."),
]


def process_ticket(name, email, message):
    """Send one ticket through the LangGraph workflow and save the result."""
    result = ticket_graph.invoke({"ticket": message})
    status = "auto_replied" if result["status"].startswith("AUTO") else "needs_review"
    store.add_ticket(
        name, email, message,
        result["category"], result["urgency"], result["summary"],
        result["reply"], status,
    )
    return status, result["reply"]


# ---------------------------------------------------------------
# What the CUSTOMER sees
# ---------------------------------------------------------------
def customer_view():
    st.title("How can we help?")
    st.caption("Send us your question and we'll get back to you as quickly as we can.")

    with st.form("support_form"):
        name = st.text_input("Your name")
        email = st.text_input("Email address")
        message = st.text_area("Describe your issue", height=150)
        submitted = st.form_submit_button("Send request", type="primary")

    if submitted:
        if not (name.strip() and email.strip() and message.strip()):
            st.warning("Please fill in all the fields.")
            return
        try:
            with st.spinner("Sending your request..."):
                status, reply = process_ticket(name.strip(), email.strip(), message.strip())
        except Exception as e:
            st.error(f"Sorry, something went wrong. Please try again. ({e})")
            return

        if status == "auto_replied":
            st.success("Here's an answer that should help:")
            st.write(reply)
            st.caption("Still stuck? Just send us another message.")
        else:
            st.success(
                "Thank you! Your request has been passed to our support team. "
                "You will hear back from them by email shortly."
            )


# ---------------------------------------------------------------
# What the SUPPORT AGENT sees
# ---------------------------------------------------------------
def ticket_header(t):
    color = URGENCY_COLOR.get(t["urgency"], "gray")
    st.markdown(f"**{t['customer_name']}** · {t['customer_email']} · {t['created_at']}")
    st.markdown(f":{color}[**{t['urgency'].upper()}**] · {t['category'].title()}")
    st.write(f"**Summary:** {t['summary']}")
    with st.expander("Customer's message"):
        st.write(t["message"])


def agent_view():
    st.title("Agent dashboard")

    tickets = store.get_tickets()
    needs = [t for t in tickets if t["status"] == "needs_review"]
    auto = [t for t in tickets if t["status"] == "auto_replied"]
    done = [t for t in tickets if t["status"] == "resolved"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total tickets", len(tickets))
    c2.metric("Answered by AI", len(auto))
    c3.metric("Waiting for an agent", len(needs))
    c4.metric("Resolved by agents", len(done))

    tab1, tab2, tab3 = st.tabs([
        f"Needs review ({len(needs)})",
        f"Answered by AI ({len(auto)})",
        f"Resolved ({len(done)})",
    ])

    with tab1:
        if not needs:
            st.info("All caught up! 🎉")
        # most urgent first, then oldest first
        needs.sort(key=lambda t: (URGENCY_ORDER.get(t["urgency"], 1), t["id"]))
        for t in needs:
            with st.container(border=True):
                ticket_header(t)
                edited = st.text_area(
                    "Reply (AI draft: edit it before sending)",
                    value=t["reply"], key=f"reply_{t['id']}", height=120,
                )
                if st.button("Approve & send", key=f"send_{t['id']}", type="primary"):
                    store.update_ticket(t["id"], edited, "resolved")
                    st.rerun()

    with tab2:
        if not auto:
            st.info("Nothing here yet.")
        for t in auto:
            with st.container(border=True):
                ticket_header(t)
                st.markdown("**Reply sent automatically:**")
                st.info(t["reply"])

    with tab3:
        if not done:
            st.info("Nothing here yet.")
        for t in done:
            with st.container(border=True):
                ticket_header(t)
                st.markdown("**Reply sent by an agent:**")
                st.success(t["reply"])


# ---------------------------------------------------------------
# Page switch + demo tools (sidebar)
# ---------------------------------------------------------------
st.sidebar.title("🎧 Support Desk")
page = st.sidebar.radio("View as", ["Customer portal", "Agent dashboard"])

st.sidebar.divider()
st.sidebar.caption("Demo tools")

if st.sidebar.button("Load sample tickets"):
    progress = st.sidebar.progress(0, text="Processing tickets...")
    try:
        for i, (n, e, m) in enumerate(SAMPLE_TICKETS):
            process_ticket(n, e, m)
            progress.progress((i + 1) / len(SAMPLE_TICKETS), text="Processing tickets...")
            time.sleep(1)
    except Exception as err:
        st.sidebar.error(f"Stopped early: {err}")
    else:
        st.rerun()

if st.sidebar.button("Clear all tickets"):
    store.clear_all()
    st.rerun()

if page == "Customer portal":
    customer_view()
else:
    agent_view()
