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
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import pickle
import os
import sys
from pydantic import BaseModel, Field
import logging
import re
load_dotenv()





DB_NAME = "catalog1.db"




# =========================
# 1️⃣ BUILD DATABASE
# =========================

import sqlite3
import random
import json

DB_NAME = "products4.db"

from openai import OpenAI

client  = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"  # dummy value
)

def generate_product_content(brand, size, resolution, price):
    for out1 in range(5):
        prompt = f"""
                    Create a creative product description (5 short lines) and 5 realistic user comments
                    for a {brand} TV.

                    Specs:
                    - Size: {size} inch
                    - Resolution: {resolution}
                    - Price: ${price}

                    Return only a valid json format in this exact format:
                    {{
                    "description": "line1\\nline2\\nline3\\nline4\\nline5",
                    "comments": ["comment1", "comment2", "comment3", "comment4", "comment5"]
                    }}
            """

        response = client.chat.completions.create(
            model="llama-3.2-3b-instruct",
            temperature=0.95,  # 🔥 high creativity
            messages=[{"role": "user", "content": prompt}]
        )

        raw_content = response.choices[0].message.content
        for attempt in range(3):
            try:
                return json.loads(raw_content)
            except Exception as e:
                print (f"⚠️ JSON parsing error on attempt {attempt+1}: {e}")
                # If this is the last attempt, raise the error
                if attempt == 2:
                    continue
                # Ask the agent to fix the JSON format
                fix_prompt = f"""
                    The following response was supposed to be valid JSON but failed to parse:
                    ---
                    {raw_content}
                    ---
                    The original request was:
                    ---
                    {prompt}
                    ---
                    The exception was:
                    ---
                    {str(e)}
                    ---
                    Don't repeat the same mistake again
                    ---
                    dont forget to add ',' delimiter and dont forget close the json object with }}
                    Please fix the JSON format so it can be parsed correctly. Return only the corrected JSON.
                """
                fix_response = client.chat.completions.create(
                    model="llama-3.2-3b-instruct",
                    temperature=0.2,
                    messages=[{"role": "user", "content": fix_prompt}]
                )
                raw_content = fix_response.choices[0].message.content


def build_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        brand TEXT,
        size_inch INTEGER,
        resolution TEXT,
        price REAL NOT NULL,
        description TEXT,
        user_comments TEXT
    )
    """)

    brands = ["Samsung", "LG", "Dell", "AOC", "BenQ", "ASUS"]
    resolutions = ["2K", "4K", "144Hz", "3K"]
    sizes = [24, 27, 32]

    products = []

    for i in range(100):
        brand = random.choice(brands)
        size = random.choice(sizes)
        resolution = random.choice(resolutions)
        price = random.randint(400, 1300)

        print("Generating content for: ", i)
        ai_content = generate_product_content(brand, size, resolution, price)

        products.append((
            "TV",
            brand,
            size,
            resolution,
            price,
            ai_content["description"],
            json.dumps(ai_content["comments"])
        ))

    cursor.executemany("""
    INSERT INTO products (
        category, brand, size_inch, resolution, price, description, user_comments
    )
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, products)

    conn.commit()
    conn.close()

    print("✅ Database built successfully with AI-generated descriptions & comments.")






sqlite_conn = sqlite3.connect('checkpoint.sqlite',check_same_thread=False)
#memory = MemorySaver()
memory = SqliteSaver(sqlite_conn)

# import inspect
# for name, value in inspect.getmembers(memory):
#     print(f"{name:<30}  ->  {type(value).__name__}")

config = { "configurable":  {
    "thread_id": uuid.uuid4()
}}

# SYSTEM_PROMPT = """
# You are a friendly chatbot. 
# Only use the search tool when the user asks for real-world facts, news, weather,
# research, or anything requiring up-to-date information.
# Do NOT use tools for greetings or simple conversation.
# """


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
    conn = sqlite3.connect(DB_NAME)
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
    conn = sqlite3.connect(DB_NAME)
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

FAISS_INDEX_PATH = "faiss_product_index.bin"
FAISS_METADATA_PATH = "faiss_product_metadata.pkl"

# Global variables for FAISS index
faiss_index = None
product_metadata = None
embedding_model = None

# Thread lock for safe loading
import threading
index_lock = threading.Lock()


def build_faiss_index():
    """Build FAISS index from product descriptions and comments"""
    global faiss_index, product_metadata, embedding_model
    
    print("🔨 Building FAISS index...")
    
    # Load embedding model
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # Fetch all products from database
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, category, brand, size_inch, resolution, price, description, user_comments FROM products")
    products = cursor.fetchall()
    conn.close()
    
    if not products:
        print("❌ No products found in database. Please build the database first.")
        return
    
    # Prepare texts for embedding
    texts = []
    metadata = []
    
    for product in products:
        prod_id, category, brand, size_inch, resolution, price, description, user_comments = product
        
        # Parse comments JSON
        try:
            comments = json.loads(user_comments) if user_comments else []
        except:
            comments = []
        
        # Combine description and comments into searchable text
        combined_text = f"Description: {description}\n\nUser Comments: {' | '.join(comments)}"
        
        texts.append(combined_text)
        metadata.append({
            "id": prod_id,
            "category": category,
            "brand": brand,
            "size_inch": size_inch,
            "resolution": resolution,
            "price": price,
            "description": description,
            "comments": comments
        })
    
    # Generate embeddings
    print(f"🔢 Generating embeddings for {len(texts)} products...")
    embeddings = embedding_model.encode(texts, show_progress_bar=True)
    embeddings = np.array(embeddings).astype('float32')
    
    # Create FAISS index
    dimension = embeddings.shape[1]
    faiss_index = faiss.IndexFlatL2(dimension)
    faiss_index.add(embeddings)
    
    # Save index and metadata
    faiss.write_index(faiss_index, FAISS_INDEX_PATH)
    with open(FAISS_METADATA_PATH, 'wb') as f:
        pickle.dump(metadata, f)
    
    product_metadata = metadata
    
    print(f"✅ FAISS index built successfully with {faiss_index.ntotal} products!")


def load_faiss_index():
    """Load FAISS index and metadata with thread safety"""
    global faiss_index, product_metadata, embedding_model
    
    # Optimization: Check if already loaded to avoid lock overhead
    if faiss_index is not None and product_metadata is not None and embedding_model is not None:
        return

    with index_lock:
        # Double-check inside lock
        if faiss_index is not None:
            return

        if not os.path.exists(FAISS_INDEX_PATH) or not os.path.exists(FAISS_METADATA_PATH):
            print("⚠️ FAISS index not found. Building new index...")
            build_faiss_index()
            return
        
        print("📂 Loading FAISS index...")
        faiss_index = faiss.read_index(FAISS_INDEX_PATH)
        
        with open(FAISS_METADATA_PATH, 'rb') as f:
            product_metadata = pickle.load(f)
        
        # Load embedding model
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        print(f"✅ FAISS index loaded with {faiss_index.ntotal} products!")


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
    global faiss_index, product_metadata, embedding_model
    
    # Ensure index is loaded
    load_faiss_index()
    
    # Generate query embedding
    query_embedding = embedding_model.encode([query]).astype('float32')
    
    # Search FAISS index
    distances, indices = faiss_index.search(query_embedding, min(top_k, len(product_metadata)))
    
    # Prepare results
    results = []
    for idx, distance in zip(indices[0], distances[0]):
        if idx < len(product_metadata):
            product = product_metadata[idx]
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
        build_db()
    elif choice == "2":
        build_faiss_index()
    elif choice == "3":
        start_chatbot()
    elif choice == "4":
        sys.exit()
    else:
        print("❌ Invalid option")


if __name__ == "__main__":
        main_menu()
