# report_writer.py — Report Writer Agent (agent-as-tool)
import os
from dotenv import load_dotenv, find_dotenv
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel

load_dotenv(find_dotenv())

rw_client = AsyncOpenAI(
    api_key=os.environ.get("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
rw_model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",   # better writing quality
    openai_client=rw_client,
)

ReportWriterAgent = Agent(
    name="Report Writer Agent",
    instructions=(
        "Input: a JSON string with keys:\n"
        "summary: str\n"
        "sections: list of {'title': str, 'highlights': [str]}\n"
        "sources: dict mapping section title (or subtask name) -> list of {'title','url'}\n\n"
        "Output: ONLY Markdown (no extra text). Structure exactly like this:\n"
        "# Answer\n"
        "{summary}\n\n"
        "## Key Findings\n"
        "### {Section Title}\n"
        "- {highlight}\n"
        "- {highlight}\n"
        "- ... (3 to 5 bullets)\n\n"
        "## Sources\n"
        "- {Title} — {URL}\n"
        "- {Title} — {URL}\n\n"
        "Do not invent sources. Use exactly the titles and URLs provided in 'sources'."
    ),
    model=rw_model,
)
