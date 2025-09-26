from ..state import ChatbotState
from ..llm_client import client


async def consolidator_agent(state: ChatbotState, websocket=None) -> ChatbotState:
    if len(state["results"]) <= 1:
        return state

    prompt = f"Merge these responses into one coherent reply:\n{state['results']}"
    response = client.chat_stream([{"role": "user", "content": prompt}])

    final_reply = ""
    async for chunk in response:
        final_reply += chunk
        if websocket:
            await websocket.send_json({"partial_response": chunk, "agent": "consolidator"})

    state["results"] = [final_reply]
    return state


