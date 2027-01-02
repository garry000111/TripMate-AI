import os
import asyncio
import certifi
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_groq import ChatGroq



os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

load_dotenv()


TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
AVIATION_STACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")


llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0
)

client = MultiServerMCPClient(
  {
    "tavily": {
          "transport": "streamable_http",
          "url": f"https://mcp.tavily.com/mcp/?tavilyApiKey={TAVILY_API_KEY}"
    },

    "aviationstack": {
          "transport": "stdio",
          "command": "uvx",
          "args": [
          "aviationstack-mcp"
          ],
          "env": {
            "AVIATION_STACK_API_KEY": AVIATION_STACK_API_KEY
        }
    },
    "weather": {
        "transport": "stdio",
        "command": "C:/Users/GAURAV/anaconda3/envs/travel/python.exe",
        "args": [
            "D:\TripMate-AI\custom_weather_mcp_server.py"
        ],
        "env": {
            "OPENWEATHER_API_KEY": OPENWEATHER_API_KEY
        }
    }
  }
)


async def get_all_tools():

    tools = await client.get_tools()

    print("\nAvailable MCP Tools:")

    for tool in tools:
        print(tool.name)


search_tool = None
aviationstack_tool = {}

async def initialize_mcp():
    global search_tool
    global aviationstack_tool

    if search_tool is not None and aviationstack_tool:
        return

    tools = await client.get_tools()

    print("\nAvailable MCP Tools:")

    for tool in tools:
        print(tool.name)

    # search_tool = next(
    #     tool
    #     for tool in tools
    #     if tool.name == "tavily_search"
    # )
    for tool in tools:
        if tool.name == "tavily_search":
            search_tool = tool

    

    for tool in tools:
        if tool.name != "tavily_search":
            aviationstack_tool[tool.name] = tool



async def tavily_mcp_search(query: str):
    await initialize_mcp()
    result = await search_tool.ainvoke(
        {
            "query": query
        }
    )
    return result



async def aviationstack_mcp_call(tool_name: str, tool_args: dict):
     tools = await client.get_tools()

     tool = next(
         t for t in tools if t.name == tool_name
     )

     result = await tool.ainvoke(tool_args or {})

     return result


#Weather MCP Tool
weather_tool = None
forecast_tool = None

async def initialize_weather_tools():
    global weather_tool
    global forecast_tool

    if weather_tool is not None:
        return

    tools = await client.get_tools()

    weather_tool = next(
        tool for tool in tools if tool.name == "get_current_weather"
    )

    forecast_tool = next(
        tool for tool in tools if tool.name == "get_forecast"
    )


async def weather_mcp_search(city: str):
    await initialize_weather_tools()
    result = await weather_tool.ainvoke(
        {
            "city": city
        }
    )
    return result

async def forecast_mcp_search(city: str):
    await initialize_weather_tools()
    result = await forecast_tool.ainvoke(
        {
            "city": city
        }
    )
    return result


# Destination exractor

def extract_destination(query: str):
    prompt = f"""
    Extract only the destination city or country.

    Query:
    {query}

    Return only destination name.
    """
    response = llm.invoke(prompt)

    return response.content.strip()