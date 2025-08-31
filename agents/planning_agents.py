import os
from dotenv import load_dotenv, find_dotenv
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel

load_dotenv(find_dotenv())

# Use a smaller/faster model just for planning
planner_client = AsyncOpenAI(
    api_key=os.environ.get("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
planner_model = OpenAIChatCompletionsModel(
    model="gemini-1.5-flash",           # <-- lighter model for planning
    openai_client=planner_client,
)

PlannerAgent : Agent = Agent(
    name = "Planner Agent",
    instructions = """
        You are the planning Agent. Break the user's question into a plan.
        Respond ONLY with a Python dicy literal, exact in this scema:{'mode': 'single'|'compare', 'subtasks': [{'name': str, 'query': str}, ...]}
        If the question contains 'vs' , 'versus', or 'compare', set mode='compare' and add one subtask per item.
        Otherwise use mode='single' with one subtask using the original question.
        Keep names short (Title Case). Keep queries focused (e.g., '<topic> pros and cons').
                """,
    model=planner_model
)


