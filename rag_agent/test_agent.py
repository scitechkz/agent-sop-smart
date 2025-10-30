from google.adk import Agent

def hello_world() -> str:
    return "Hello from ADK!"

agent = Agent(
    name="test_agent",
    description="A minimal test agent",
    model="gemini-1.5-flash-latest",
    instruction="Respond with hello.",
    tools=[hello_world],
)