import json
import asyncio
from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
import operator
from api import pdf

# Define the state of our graph
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    context: str

# Streaming helper - Simplified approach
async def stream_graph(user_input: str):
    # 1. Yield "Searching" tool event
    yield f"data: {json.dumps({'type': 'tool', 'content': '🔍 Searching documents...'})}\n\n"
    
    # Check for "financial" intent to trigger Generative UI
    if "financial" in user_input.lower() or "summary" in user_input.lower():
        ui_event = {
            "type": "ui",
            "component": "FinancialCard",
            "data": {
                "metrics": [
                    {"label": "Total Revenue", "value": "$5.2M", "change": "+12.5%", "isPositive": True},
                    {"label": "Net Profit", "value": "$1.8M", "change": "+8.2%", "isPositive": True},
                    {"label": "Expenses", "value": "$3.4M", "change": "-2.1%", "isPositive": True},
                    {"label": "Active Users", "value": "45.2K", "change": "-1.5%", "isPositive": False},
                ]
            }
        }
        yield f"data: {json.dumps(ui_event)}\n\n"
    
    # 2. Retrieve PDF context
    pdf_text = pdf.get_pdf_text("sample.pdf") or "No PDF context available."
    yield f"data: {json.dumps({'type': 'tool', 'content': '📄 Reading PDF sources...'})}\n\n"
    
    # 3. Build prompt with context
    system_prompt = (
        "You are a helpful AI assistant.\n"
        "For greetings (e.g., 'hi', 'hello') or general pleasantries, respond naturally and politely without citations.\n"
        "For specific questions or requests for information, Answer ONLY using the provided context below.\n"
        "Do not use any external knowledge or information not in the context for factual queries.\n"
        "If the answer is not found in the context, simply say 'This information is not available in the provided document.'\n"
        "CRITICAL: When using the context, you MUST cite your sources using EXACTLY this format: [1, p.X] where X is the page number.\n"
        "Example: 'RAG combines LLMs with retrieval [1, p.2].'\n"
        "Always include the square brackets [ ] around citations.\n"
        "The source is always [1] since there is only one document.\n\n"
        "Context:\n"
        f"{pdf_text[:4000]}..."
        "\n\nSource: [1] sample.pdf"
    )
    
    print(f"DEBUG: PDF text length: {len(pdf_text)}")
    print(f"DEBUG: System prompt:\n{system_prompt}\n")
    print(f"DEBUG: User input: {user_input}")
    
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_input)
    ]
    
    # 4. Stream from OpenAI directly
    model = ChatOpenAI(model="gpt-4o-mini", streaming=True)
    
    try:
        async for chunk in model.astream(messages):
            if chunk.content:
                token_data = json.dumps({"type": "token", "content": chunk.content})
                yield f"data: {token_data}\n\n"
    except Exception as e:
        print(f"Streaming error: {e}")
        import traceback
        traceback.print_exc()
        yield f"data: {json.dumps({'type': 'token', 'content': 'Error generating response.'})}\n\n"

    yield "data: [DONE]\n\n"
