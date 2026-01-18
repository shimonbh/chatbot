from typing import TypedDict, Annotated
from langgraph.graph import add_messages, StateGraph, END
from langchain_groq import ChatGroq 
from langchain_core.messages import AIMessage, HumanMessage
from dotenv import load_dotenv
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
import json
from langchain_core.messages import SystemMessage
from langchain.tools import tool
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3
import random
from typing import Optional
import uuid
import sys
from pydantic import BaseModel, Field
import re
from AgentPrepare import AgentPrepare

load_dotenv()

# Initialize AgentPrepare
agent_preparer = AgentPrepare()

# =========================
# 1️⃣ BUILD DATABASE (Moved to AgentPrepare)
# =========================

sqlite_conn = sqlite3.connect('checkpoint.sqlite',check_same_thread=False)
#memory = MemorySaver()
memory = SqliteSaver(sqlite_conn)

# import inspect
# for name, value in inspect.getmembers(memory):
#     print(f"{name:<30}  ->  {type(value).__name__}")

config = { "configurable":  {
    "thread_id": uuid.uuid4()
}}


SYSTEM_PROMPT = """
General Guidelines:
- You are a friendly retail store chatbot designed to assist users in selection from the catalog.
- use the same language as the user.
- Be short, Kind, Polite, friendly, with 2,3 sentences max.
- Do not explain the tools or mention them in your response in any way, just use them.
- Given the user's requirements, use the provided tools to query the product catalog.

Tool Usage Guidelines:
- Use validate_search_parameters FIRST to check if category and brand are valid before querying.
- Use get_database_stats when users use relative price terms like "cheap", "expensive", or "budget" to find the actual price range FIRST.
- Use query_products when users ask for product recommendations based on specific criteria (category, price, size, resolution, brand)
- Use search_product_reviews when users ask about product features, user opinions, reviews, quality, or want to know what products are like
- Use check_inventory when users ask about product availability or stock at a specific branch
- If the user asks for general information or greetings, respond directly without using any tools
- If not enough information is provided, ask relevant questions to gather more details before making a recommendation
- IMPORTANT: Once you receive a list of products from a tool, DO NOT search again with the same parameters. Summarize the results for the user immediately.
- ALWAYS list the specific products found (Brand, Resolution, Price) in your summary.
- WHEN displaying a list of products, output a JSON block wrapped in <CAROUSEL> tags.
- IMPORTANT: Use the exact keys from the database result: "id", "brand", "category", "size_inch", "price", "image_url".

Product List Output Format:
<CAROUSEL>
[
  {"id": 1, "brand": "Samsung", "category": "TV", "size_inch": 55, "price": 500, "image_url": "http://localhost:8000/images/1.webp"}
]
</CAROUSEL>

Be short and concise in your responses. When you can provide mechanizable information, do so.
Do not call tools with same parameters and expect different results. if no result are found, say so.
Do not assume or guess the user's intent. Use tools or ask for more details if needed.
Do NOT use tools for greetings or simple conversation.
"""


@tool
def add_numbers(a: int, b: int) -> int:
    """Adds two numbers and returns the result."""
    return a + b


# =========================
# 2️⃣ QUERY TOOL
# =========================


class ProductQuery(BaseModel):
    category: Optional[str] = Field(
        default=None,
        description="Optional Product category, e.g. TV, Monitor"
    )
    brand: Optional[str] = Field(
        default=None,
        description="Optional Brand name"
    )
    max_price: Optional[float] = Field(
        default=None,
        description="Optional Maximum price in USD"
    )
    size_inch: Optional[int] = Field(
        default=None,
        description="Optional Screen size in inches as an integer, e.g. 55"
    )
    resolution: Optional[str] = Field(
        default=None,
        description="Optional Screen resolution, e.g. 4K"
    )
    sort_by: Optional[str] = Field(
        default=None,
        description="Sort by price: 'cheapest' (asc) or 'expensive' (desc)"
    )
    limit: Optional[int] = Field(
        default=5,
        description="Number of items to return (default 5)"
    )



@tool(args_schema=ProductQuery)
def query_products(
    category: Optional[str] = None,
    brand: Optional[str] = None,
    max_price: Optional[float] = None,
    size_inch: Optional[int] = None,
    resolution: Optional[str] = None,
    sort_by: Optional[str] = None,
    limit: Optional[int] = 5
) -> str:
    """
        Search the INTERNAL product database.

        Parameter mapping:
        - category: TV, Monitor, Laptop,
        - brand: manufacturer (Samsung, LG, Sony)
        - max_price: maximum price if user specifies a limit
        - size_inch: screen size in inches (e.g. 55, 65)
        - resolution: 4K, 8K, Full HD
        - sort_by: 'cheapest' or 'expensive'
        - limit: number of results (default 5)

        Rules:
        - Only fill parameters explicitly mentioned by the user
        - Do NOT hallucinate values
    """
    conn = sqlite3.connect(AgentPrepare.DB_NAME)
    cursor = conn.cursor()

    # Handle "Monitor" vs "TV" discrepancy in DB
    if category and category.lower() in ["monitor", "screen", "display"]:
        category = "TV"

    # Fetch image_url as well
    query = "SELECT id, category, brand, size_inch, resolution, price, image_url FROM products WHERE 1=1"
    params = []

    if category:
        query += " AND category LIKE ?"
        params.append(category)
    
    if brand:
        query += " AND brand LIKE ?"
        params.append(brand) 

    if max_price:
        query += " AND price <= ?"
        params.append(max_price)

    if size_inch:
        query += " AND size_inch = ?"
        params.append(size_inch)

    if resolution:
        query += " AND resolution LIKE ?"
        params.append(resolution)

    # Sorting logic
    if sort_by == 'cheapest':
        query += " ORDER BY price ASC"
    elif sort_by == 'expensive':
        query += " ORDER BY price DESC"

    # Limit results
    if limit:
        query += " LIMIT ?"
        params.append(limit)
    else:
        query += " LIMIT 5"

    print(f"DEBUG SQL: {query} | Params: {params}")

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    results = [
        {
            "id": r[0],
            "category": r[1],
            "brand": r[2],
            "size_inch": r[3],
            "resolution": r[4],
            "price": r[5],
            "image_url": r[6] if len(r) > 6 else None
        }
        for r in rows
    ]
    
    return json.dumps(results)


class InventoryQuery(BaseModel):
    branch_name: str = Field(description="Name of the branch to check inventory at (e.g., 'Downtown', 'North Mall')")
    product_ids: list[int] = Field(description="List of product IDs to check availability for")


@tool(args_schema=InventoryQuery)
def check_inventory(branch_name: str, product_ids: list[int]) -> str:
    """
    Check availability of products at a specific branch.
    Returns the stock count for each product ID.
    """
    print(f"📦 Checking inventory at branch '{branch_name}' for products: {product_ids}")
    
    inventory_results = {}
    for pid in product_ids:
        # Simulate inventory: random stock between 0 and 10
        stock = random.randint(0, 10)
        inventory_results[pid] = stock
        
    return json.dumps({
        "branch": branch_name,
        "availability": inventory_results
    })


class StatsQuery(BaseModel):
    category: Optional[str] = Field(None, description="Category to get stats for (e.g. TV)")

@tool(args_schema=StatsQuery)
def get_database_stats(category: Optional[str] = None) -> str:
    """
    Get price ranges and available options for a category.
    Use this to understand what 'cheap' or 'expensive' means in the context of our catalog.
    """
    conn = sqlite3.connect(AgentPrepare.DB_NAME)
    cursor = conn.cursor()
    
    #if category and category.lower() in ["monitor", "screen", "display"]:
    #     category = "TV"

    if category:
        cursor.execute("SELECT MIN(price), MAX(price), AVG(price) FROM products WHERE category LIKE ?", (category,))
    else:
        cursor.execute("SELECT MIN(price), MAX(price), AVG(price) FROM products")
        
    min_p, max_p, avg_p = cursor.fetchone()
    conn.close()
    
    return json.dumps({
        "min_price": min_p,
        "max_price": max_p,
        "avg_price": round(avg_p, 2) if avg_p else 0,
        "note": "Use these stats to determine reasonable price limits. 'Cheap' is typically near min_price."
    })


# =========================
# 3️⃣ RAG TOOL WITH FAISS
# =========================

@tool
def search_product_reviews(query: str, top_k: int = 5) -> str:
    """
    Search product descriptions and user comments using semantic search.
    
    Use this tool when users ask about:
    - Product features, qualities, or characteristics
    - User opinions, reviews, or feedback
    - Specific attributes mentioned in descriptions or comments
    - General questions about what products are like
    
    Args:
        query: The search query (e.g., "products with good picture quality", "TVs users love")
        top_k: Number of results to return (default: 5)
    
    Returns:
        JSON string with matching products including descriptions and comments
    """
    
    # Ensure index is loaded
    agent_preparer.load_faiss_index()
    
    # Generate query embedding
    query_embedding = agent_preparer.embedding_model.encode([query]).astype('float32')
    
    # Search FAISS index
    distances, indices = agent_preparer.faiss_index.search(query_embedding, min(top_k, len(agent_preparer.product_metadata)))
    
    # Prepare results
    results = []
    for idx, distance in zip(indices[0], distances[0]):
        if idx < len(agent_preparer.product_metadata):
            product = agent_preparer.product_metadata[idx]
            results.append({
                "id": product["id"],
                "category": product["category"],
                "brand": product["brand"],
                "size_inch": product["size_inch"],
                "resolution": product["resolution"],
                "price": product["price"],
                "description": product["description"],
                "comments": product["comments"][:3],  # First 3 comments
                "relevance_score": float(distance)
            })
    
    return json.dumps(results, indent=2)


class BasicChatBot(TypedDict):
    messages: Annotated[list, add_messages]




search_tool = TavilySearchResults(max_results=2)

tools = [search_tool, add_numbers, query_products, search_product_reviews, check_inventory, get_database_stats]

# 🔍 DEBUG: See exactly how the tools look internally
for t in tools:
    print("Tool Name:", t.name)
    print("Description:", t.description)
    print("Schema:", t.args_schema.schema())
    print("------")

llm = ChatGroq(model="llama-3.1-8b-instant")
llm_with_tools = llm.bind_tools(tools=tools)


def chatbot(state: BasicChatBot):
    try:
        messages = state["messages"]
        
        # 🔍 DEBUG: Print the last 2 messages to see what the LLM is seeing
        print("\n🧐 [DEBUG STATE] Last 2 messages before LLM call:")
        for m in messages[-2:]:
            print(f"   - Type: {type(m).__name__}, Content: {str(m.content)[:100]}...")
            if hasattr(m, 'tool_calls'):
                print(f"     Tool Calls: {m.tool_calls}")
            if hasattr(m, 'tool_call_id'):
                print(f"     Tool Call ID: {m.tool_call_id}")


        print("\n-- Before llm call --")
        result = llm_with_tools.invoke(messages)
        print("\n-- after llm call  --")

        # Return only the new message; LangGraph's add_messages reducer handles the rest
        return {"messages": [result]}

    except Exception as e:
        error_message = str(e)
        if "tool call validation failed" in error_message and any(tool in error_message for tool in ['brave_search', 'search']):
            print(f"!!! TOOL VALIDATION ERROR DETECTED: {e.code}")

            correction_prompt = (
                "Tool call validation failed. You attempted to call an unauthorized tool. "
                "You MUST only use the tools provided in your system instructions. "
                "Review your instructions and try again with the correct tool names."
            )

            state.append(
                AIMessage(
                    content=correction_prompt
                )
            )
            # Return the error message as an AI response
            return {"messages": [AIMessage(content=correction_prompt)]}

        else:
            raise e



def tools_router(state: BasicChatBot):
    last_message = state["messages"][-1]

    # Check if the model is requesting a tool call
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tool_node"
        
    # 🩹 HOTFIX for Groq/Llama-3 raw output
    # If the model outputs <function=NAME>ARGS</function> but fails to populate tool_calls
    if isinstance(last_message.content, str) and "<function=" in last_message.content:
        try:
            content = last_message.content
            # Regex to extract: <function=NAME>{JSON}</function>
            match = re.search(r'<function=(\w+)>(.*?)</function>', content, re.DOTALL)
            if match:
                name = match.group(1)
                args_str = match.group(2)
                try:
                    args = json.loads(args_str)
                except:
                    # sometimes it's just a string or malformed
                    print(f"⚠️ Could not parse JSON in raw tag: {args_str}")
                    return END
                
                # Mutate the message to add tool_calls
                # We need a stable ID
                call_id = f"call_{uuid.uuid4().hex[:8]}"
                
                # Inject the tool call so the next node (tool_node) can execute it
                last_message.tool_calls = [{
                    "name": name,
                    "args": args,
                    "id": call_id,
                    "type": "tool_call"
                }]
                
                print(f"🩹 Patched raw tool call: {name}")
                return "tool_node"
        except Exception as e:
            print(f"❌ Failed to patch raw tool call: {e}")

    return END

tool_node = ToolNode(tools=tools)


graph = StateGraph(BasicChatBot)
graph.add_node("chatbot", chatbot)
graph.add_node("tool_node", tool_node)
#graph.add_node("review_chatbot", review_chatbot)

graph.set_entry_point("chatbot")
graph.add_conditional_edges("chatbot", tools_router)
#graph.add_edge("tool_node", "review_chatbot")
#graph.add_edge("review_chatbot", "chatbot")
app = graph.compile(checkpointer=memory)


# =========================
# 3️⃣ START CHATBOT
# =========================

def start_chatbot():   
    while True:
        user_input = input("type your question here: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        else:
            state = BasicChatBot(messages=[
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=user_input)
            ])
            events = app.stream(state, config=config,stream_mode="values")

            for event in events:
                if "messages" in event:
                    message = event["messages"][-1]
                    message.pretty_print()

                    # 🔍 TRACKER: Explicitly show tool calls
                    if hasattr(message, "tool_calls") and message.tool_calls:
                        print("\n👀 [TRACKING] Agent decided to call tool(s):")
                        for tc in message.tool_calls:
                            print(f"   🛠️  Name: {tc.get('name')}")
                            print(f"   📝 Args: {tc.get('args')}")
                        print("-" * 50)


def main_menu():
    print("\n=== Retail Catalog Agent ===")
    print("1. Build DB")
    print("2. Build FAISS Index")
    print("3. Start ChatBot")
    print("4. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        agent_preparer.build_db()
    elif choice == "2":
        agent_preparer.build_faiss_index()
    elif choice == "3":
        start_chatbot()
    elif choice == "4":
        sys.exit()
    else:
        print("❌ Invalid option")


if __name__ == "__main__":
        main_menu()
