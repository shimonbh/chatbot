from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.prompts import ChatPromptTemplate
import re
import os

# --- Configuration ---
# NOTE: Using a placeholder for your local LLM setup.
# Ensure your environment or ChatOpenAI call has the correct settings.
# For simplicity, we assume the LLM is correctly configured to handle tool-calling.

# -------------------------
# 🛠️ TOOLS: The functions the agent can use
# -------------------------

@tool
def extract_filters(query: str) -> dict:
    """
    Extract product filters (size, resolution, refresh rate, max_price) from the user's query.
    This is the necessary first step to understand the user's product requirements.
    """
    filters = {}
    query_lower = query.lower()

    # Size
    if "32" in query: filters["size"] = "32-inch"
    elif "27" in query: filters["size"] = "27-inch"

    # Resolution/Refresh
    if "4k" in query_lower: filters["resolution"] = "4K"
    elif "144hz" in query_lower: filters["refresh"] = "144Hz"
    
    # Price
    price_match = re.search(r"under\s*\$?(\d+)", query_lower)
    if price_match: filters["max_price"] = int(price_match.group(1))

    return filters

@tool
def structured_product_search(filters: dict) -> list:
    """
    Search a static product catalog using structured filters for size, resolution, and price.
    This function performs database-like filtering, which is essential for accurate price and spec matching.
    It simulates a fast, precise lookup in a structured product database.
    """
    products = [
        {"name": "Monitor A", "size": "32-inch", "resolution": "4K", "price": 950},
        {"name": "Monitor B", "size": "32-inch", "resolution": "2K", "price": 899},
        {"name": "Monitor C", "size": "32-inch", "resolution": "4K", "price": 1200},
        {"name": "Samsung U32R", "size": "32-inch", "resolution": "4K", "price": 830},
        {"name": "LG UltraFine 32UN880", "size": "32-inch", "resolution": "4K", "price": 1100},
        {"name": "AOC 32G2", "size": "32-inch", "resolution": "2K", "price": 780},
        {"name": "Monitor D", "size": "27-inch", "resolution": "4K", "price": 850},
        {"name": "Dell UltraSharp U2720Q", "size": "27-inch", "resolution": "4K", "price": 700},
        {"name": "BenQ PD2700U", "size": "27-inch", "resolution": "3K", "price": 650},
        {"name": "ASUS TUF 27", "size": "27-inch", "resolution": "144Hz", "price": 550},
        {"name": "Samsung Odyssey G5", "size": "27-inch", "resolution": "144Hz", "price": 499},
    ]

    # Apply filters based on what was extracted
    filtered_products = []
    
    size_filter = filters.get("size")
    resolution_filter = filters.get("resolution")
    refresh_filter = filters.get("refresh")
    max_price_filter = filters.get("max_price", float("inf"))

    for p in products:
        size_match = p["size"] == size_filter if size_filter else True
        resolution_match = p["resolution"] == resolution_filter if resolution_filter else True
        refresh_match = p.get("refresh") == refresh_filter if refresh_filter else True # assuming some products might not have 'refresh' key
        price_match = p["price"] <= max_price_filter
        
        # Combine checks
        if size_match and resolution_match and refresh_match and price_match:
            filtered_products.append(p)
            
    return filtered_products

@tool
def rerank_products(products: list) -> list:
    """
    Rerank (sort) the list of products by a key criteria, such as ascending price.
    This step is essential for presenting the *best* options first.
    """
    # Sort by price, ascending
    return sorted(products, key=lambda x: x["price"])

# NOTE: The 'summarize_results' tool is removed. The final LLM step should use its own
# reasoning capabilities to summarize the final results provided by the tools.


# -------------------------
# 🤖 LLM & AGENT SETUP
# -------------------------

# 1. LLM Setup (use your local configuration)
llm = ChatOpenAI(
    model="llama-3.2-3b-instruct",
    openai_api_key="lm-studio",
    openai_api_base="http://localhost:1234/v1",
    # Set temperature to 0 for reliable tool calling
    temperature=0.0
)

# 2. Define the Tools
tools = [extract_filters, structured_product_search, rerank_products]

# 3. Define the Prompt Template for the Agent
# This tells the LLM its role and how to use the tools.
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful product search assistant. Your goal is to accurately find and summarize products based on the user's criteria. "
            "You MUST use the provided tools in a logical sequence to answer the question. "
            "First, use `extract_filters`. Then, use `structured_product_search`. Finally, use `rerank_products` before giving the final, summarized answer. "
            "Do NOT use tools if the answer can be determined immediately (e.g., a simple greeting).",
        ),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ]
)

# 4. Create the Tool-Calling Agent
# This binds the prompt, the LLM, and the tools together.
agent = create_tool_calling_agent(llm, tools, prompt)

# 5. Create the Agent Executor
# This is the runnable object that executes the agent's decisions.
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

# -------------------------
# 🚀 RUN THE AGENT
# -------------------------

def run_real_agent(user_query: str) -> str:
    """
    Executes the LangChain Agent Executor for dynamic tool-calling.
    """
    print(f"\n=== Starting REAL Agent Workflow ===")
    print(f"User Query: {user_query}\n")
    
    # The agent_executor decides which tool to call next based on the LLM's reasoning
    result = agent_executor.invoke({"input": user_query})
    
    return result["output"]

# Agent invocation
user_input = "Show me 32-inch 4K monitors under $1000 and summarize the best options"
result = run_real_agent(user_input)

print("\nFINAL ANSWER:")
print(result)