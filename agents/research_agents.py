import os
import asyncio
from agents import function_tool
from dotenv import load_dotenv, find_dotenv
from tavily import TavilyClient

_: bool = load_dotenv(find_dotenv())

gemini_api_key : str | None = os.environ.get("GEMINI_API_KEY")

tavily_api_key : str | None = os.environ.get("TAVILY_API_KEY")

tavily_client = TavilyClient(tavily_api_key)


@function_tool
def web_search_tool(query: str,k: int = 8) -> dict:
    response = tavily_client.search(
        query=query,
        search_depth="advanced",
        include_answer=False,
        max_results=k,
    )

    items = response.get("results",[]) or []

    results_list: list[dict] = []

    for item in items:
        title = item.get("title") or "(No title)"
        url = (item.get("url") or "").strip()
        snippet = item.get("content") or item.get("snippet") or "(No snippet)"

        if not url:
            continue  # skip empties to avoid broken links

        results_list.append({"title": title, "url": url, "snippet": snippet})

    return {"results": results_list}
        
