# rag_agent.py
# This makes your agent importable as 'rag_agent' by ADK

# Ensure .env is loaded (since agent.py depends on it)
from dotenv import load_dotenv
load_dotenv()

# Import your actual agent
from rag_agent.agent import root_agent