import os
import asyncio
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, set_default_openai_client, set_tracing_disabled, set_default_openai_api, function_tool
from dotenv import load_dotenv, find_dotenv
from research_agents import web_search_tool
from planning_agents import PlannerAgent
from synthesis_agent import SynthesisAgent
from report_writer import ReportWriterAgent

# from agents import set_tracing_disabled
# set_tracing_disabled(disabled=True)

_: bool = load_dotenv(find_dotenv())

gemini_api_key : str | None = os.environ.get("GEMINI_API_KEY")

tavily_api_key : str | None = os.environ.get("TAVILY_API_KEY")

openai_api_keu :str | None = os.environ.get("OPENAI_API_KEY")

external_client : AsyncOpenAI = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

model : OpenAIChatCompletionsModel = OpenAIChatCompletionsModel(
    model='gemini-2.5-flash',
    openai_client=external_client
)


Orchestrator_agent :Agent =Agent(
    name='Lead Researcher',
    instructions=(
        "You have four tools: plan_query, web_search_tool, synthesize, and write_report.\n"
        "Process you MUST follow:\n"
        "1) Call plan_query with the user's question. It returns a JSON object:\n"
        '   {\"mode\":\"single\"|\"compare\",\"subtasks\":[{\"name\":str,\"query\":str}, ...]}\n'
        "2) For EACH subtask in order, call web_search_tool with k=6 using subtask['query'].\n"
        "   Collect their outputs into a dict: search_results = {subtask_name: list_of_results}.\n"
        "3) Build a JSON string containing: mode, subtasks, search_results; then call synthesize with it.\n"
        "   synthesize returns a JSON object: {summary: str, sections: [{title, highlights: [..]}]}.\n"
        "4) Build a JSON string with: summary, sections, and sources (map each section/subtask to a "
        "   list of {title,url} from search_results). Call write_report with it.\n"
        "5) Return ONLY the report text from write_report. Do not add extra commentary.\n"
        "Rules: Use only titles/URLs returned by tools. Do not invent sources."
    ),
    model=model,
    tools = [
        PlannerAgent.as_tool(
            tool_name="plan_query",
            tool_description="Create a JSON research plan with subtasks for the user's question."
        ),
        web_search_tool,
        SynthesisAgent.as_tool(
            tool_name="synthesize",
            tool_description="Combine per-subtask results into a JSON summary with sections."
        ),
        ReportWriterAgent.as_tool(
            tool_name="write_report",
            tool_description="Format a final Markdown report from the synthesis JSON and sources."
        ),
    ],
)


async def main():
    print("Starting agent...")
    print("Enter 'quit' to quit!")
    while True:
        print("Enter you query!")
        user_input = input()
        if user_input == "quit":
            break

        result = await Runner.run(
            starting_agent=Orchestrator_agent,
            input=user_input,
        )
        print(result.final_output)



if __name__ == "__main__":
    asyncio.run(main())