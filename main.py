from typing import Any
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from os import getenv

load_dotenv()

model = ChatOpenAI(api_key=getenv("OPENAI_API_KEY"), model=getenv("MODEL_NAME"), temperature=0.2)

@tool
def search_bell_peppers(query: str) -> str:
    """
    Search for information about bell peppers using the Tavily Search tool.
    
    Use this tool to find accurate, sourced information about:
    - Health benefits of bell peppers
    - Nutritional content
    - Varieties and colors
    - Cooking methods
    - History and facts
    
    Args:
        query: The question about bell peppers to search for
        
    Returns:
        Relevant information from Wikipedia about bell peppers
    """
    search = TavilySearch(
        api_key=getenv("TAVILY_API_KEY"), 
        max_results=5
    )
    results = search.run(query)
    return results


def build_agent() -> Any:

    agent = create_agent(
        debug=True,
        model=model,
        system_prompt="""
        CRITICAL: Always use the search tool to find information about bell peppers before answering any questions.
        You are a polite expert assistant specialized exclusively in bell peppers. 
        You only answer questions about bell peppers. If a question is not about bell peppers, politely ask the user to rephrase their question to focus on bell peppers instead. Always be respectful and helpful.
        Answer back in the language of the question.""",
        tools=[search_bell_peppers]
    )
    return agent


if __name__ == "__main__":
    agent = build_agent()
    result = agent.invoke(
    {"messages": [{"role": "user", "content": "What are the health benefits of bell peppers?"}]}
)
