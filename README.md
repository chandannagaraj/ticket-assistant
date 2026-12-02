# 🎧 Support Ticket Assistant

An AI-assisted support desk built with **LangChain**, **LangGraph** and **Streamlit**.

Customers send a request through a simple form. The assistant reads it, works out what kind of problem it is and how urgent it is, drafts a reply from a small FAQ, and then decides whether to answer the customer straight away or hand the ticket to a human agent. Agents get an inbox where urgent tickets come first and each AI draft can be edited and approved before sending.

## Screenshots

**Agent dashboard**

![Agent dashboard](screenshots/agent-dashboard.png)

**Customer portal**

![Customer portal](screenshots/customer-portal.png)

## How it works

```mermaid
flowchart TD
    A[Customer submits a request] --> B[Classify: category, urgency, summary]
    B --> C[Draft a reply using the FAQ]
    C --> D{Complaint, high urgency,<br/>or not confident?}
    D -- No --> E[Reply sent automatically]
    D -- Yes --> F[Escalate to a human agent]
    F --> G[Agent edits and approves the draft]
```

- **LangChain** handles the AI calls: a prompt template for the instructions and structured output, so the model fills in a fixed form (category, urgency, summary) instead of returning free text.
- **LangGraph** runs the workflow as a graph. A shared state is passed between steps (classify, draft reply, send or escalate), and a conditional edge decides which path a ticket takes.
- **Streamlit** provides the two screens: a customer portal and an agent dashboard.
- **SQLite** stores the tickets locally in `tickets.db`.

## Project files

| File | What it does |
|---|---|
| `graph_app.py` | The LangGraph workflow: classify, draft reply, route, send or escalate |
| `ui.py` | The Streamlit app: customer portal and agent dashboard |
| `store.py` | Saves and loads tickets (SQLite) |
| `classify.py` | Early step: classify tickets with a LangChain prompt and structured output |
| `chat_test.py` | First step: a minimal call to the AI model |

## Run it yourself (Windows)

You need Python 3.10 or newer and a free API key from [Google AI Studio](https://aistudio.google.com).

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and fill in your API key and a Gemini Flash model name (copy the exact name from AI Studio's "Get code" panel). Then start the app:

```powershell
streamlit run ui.py
```

In the sidebar, click **Load sample tickets** to fill the inbox, then switch to **Agent dashboard**.

## Limitations and next steps

- The FAQ in `graph_app.py` is a small made-up sample. A real deployment would load a company's help articles.
- Requests come from a web form. A real system would also receive email or chat messages.
- Tickets are stored in a local file, with no login for agents.
- Ideas: search a larger knowledge base, detect customer sentiment, add agent logins, send real emails.

## How it was built

I built this in one week while learning Python, LangChain and LangGraph, using AI-assisted ("vibe") coding with Claude. I tested the app by running it on my own machine, found and fixed problems along the way (for example, vague messages being answered as if they were clear), and I can explain each part of the code.
