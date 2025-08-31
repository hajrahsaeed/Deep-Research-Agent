import os
from dotenv import load_dotenv, find_dotenv
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel

load_dotenv(find_dotenv())

synthesis_client = AsyncOpenAI(
    api_key=os.environ.get("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
syn_model = OpenAIChatCompletionsModel(
    model="gemini-1.5-flash",   # fast/cheap is fine for synthesis
    openai_client=synthesis_client,
)

SynthesisAgent : Agent = Agent(
    name="Synthesis Agent",
    instructions=(
        "Input: a JSON string with keys:\n"
        "mode: 'single' or 'compare'\n"
        "subtasks: list of {'name': str, 'query': str}\n"
        "search_results: dict mapping subtask name -> list of {'title','url','snippet'}\n\n"
        "Output: ONLY a JSON object (no extra text) with this exact shape:\n"
        "{ 'summary': str,\n"
        " 'sections': [ {'title': str, 'highlights': [str]}, ... ] }\n\n"
        "Make 3 to 5 concise highlights per section. If sources disagree, add a bullet like "
        "'Conflict: Source A says X vs Source B says Y'. No extra prose."
    ),
    model=syn_model
)


