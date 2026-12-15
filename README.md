# 🧠 RecallDesk

### Never Solve It Twice.

Every solved problem makes the next solution faster.

## Overview

RecallDesk is a shared-memory AI customer support platform powered by Meko MCP. It helps support teams retrieve previously solved customer issues, evaluate relevant knowledge and reuse solutions with human oversight.

## The Problem

Customer support teams repeatedly investigate similar problems because knowledge remains fragmented across tickets and individual agents.

RecallDesk transforms verified solutions into reusable collective memory.

## Key Features

- Semantic memory retrieval powered by Meko MCP
- Memory Researcher and Resolution Assistant workflows
- Human-in-the-loop verification
- Verified solution storage
- Interactive impact analytics
- Ticket history and resolution tracking
- Demo Mode and Live Mode
- Modern responsive Streamlit interface

## Technology Stack

- Python
- Streamlit
- Meko MCP
- SQLite
- Plotly
- Pandas

## Live Demo

https://recalldesk.streamlit.app

## Installation

Clone the repository:

```bash
git clone https://github.com/AANCHAL1018/RecallDesk.git
cd RecallDesk
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file containing your Meko configuration:

```env
MEKO_API_KEY=your_api_key
MEKO_MCP_URL=https://mcp.mekodata.ai/mcp
MEKO_DATAPACK_ID=your_datapack_id
MEKO_CONVERSATION_ID=your_conversation_id
MEKO_AGENT_ID=your_agent_id
```

Run the application:

```bash
streamlit run app.py
```

Demo Mode allows users to explore simulated workflows. Live Mode connects to Meko and records ticket activity.

## How It Works

1. Submit a customer support ticket.
2. Retrieve relevant collective memories.
3. Evaluate potential solutions.
4. Review recommendations when required.
5. Save verified solutions for future retrieval.
6. Track performance through Impact Analytics.

## Impact Measurement

RecallDesk tracks memory match rates, resolution outcomes, recorded handling times, human review decisions and saved solutions.

A memory match does not necessarily indicate successful reuse. Handling-time comparisons are observational.

## Future Scope

- Multi-agent collaboration
- Role-based access control
- Enterprise helpdesk integrations
- Persistent cloud database
- Advanced memory quality management
- Token usage measurement

## Hackathon Challenge

**Never Solve It Twice**

Built with Meko MCP to demonstrate the value of collective intelligence and reusable knowledge.