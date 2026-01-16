from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from AgentGroq import app as agent_app, SYSTEM_PROMPT
from langchain_core.messages import HumanMessage, SystemMessage
import uuid
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

# Initialize FastAPI app
api = FastAPI(
    title="Retail Catalog Agent API",
    description="API for the Retail Catalog Chatbot Agent",
    version="1.0.0"
)

# Ensure televisions directory exists for static serving
if not os.path.exists("televisions"):
    os.makedirs("televisions")

# Mount the 'televisions' directory to serve images at /images
api.mount("/images", StaticFiles(directory="televisions"), name="images")

# Add CORS middleware to allow frontend to communicate with backend
api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (for development)
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

class ChatRequest(BaseModel):
    message: str
    thread_id: str = None

class ChatResponse(BaseModel):
    response: str
    thread_id: str

@api.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Send a message to the chatbot and get a response.
    """
    try:
        # Use provided thread_id or generate a new one
        thread_id = request.thread_id or str(uuid.uuid4())
        
        # Update config with specific thread_id
        # Note: We create a fresh config for each request to ensure thread isolation
        current_config = {"configurable": {"thread_id": thread_id}}
        
        # Prepare input state
        # We must include the SYSTEM_PROMPT so the agent knows how to behave and use tools
        state = {"messages": [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=request.message)
        ]}
        
        # Invoke the agent
        # We use invoke() to wait for the full response. 
        # For streaming responses, you would use StreamingResponse with app.stream()
        result = agent_app.invoke(state, config=current_config)
        
        # Extract the last message content (the AI's response)
        last_message = result["messages"][-1]
        response_content = last_message.content
        
        return ChatResponse(
            response=str(response_content),
            thread_id=thread_id
        )
        
    except Exception as e:
        print(f"Error processing request: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("api:api", host="0.0.0.0", port=8000, reload=True)
