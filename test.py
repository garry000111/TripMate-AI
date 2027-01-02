from backend import run_travel_agent
from tools.tavily_tool import tavily_search
from tools.flight_tool import search_flights
from mcp_client import get_all_tools
import asyncio



# res = tavily_search("Best hotels in India")
# print(res)

# res = search_flights(" flights from New York to London")
# print(res)

# user_input = "I want to travel from New York to London next month. Please find me the best flights and hotels for a 5-day trip and my budget is $2000."

# response = run_travel_agent(user_input=user_input, thread_id="test_thread_1")

# print("Final Itinerary:")
# print(response["answer"])


if __name__ == "__main__":
    asyncio.run(get_all_tools())