from ..state import ChatbotState
from ..llm_client import client


async def timesheet_agent(state: ChatbotState, websocket=None) -> ChatbotState:
    prompt = f"You are Timesheet Agent. User message: {state['user_input']}"
    response = client.chat_stream([{"role": "user", "content": prompt}])

    reply = ""
    async for chunk in response:
        reply += chunk
        if websocket:
            await websocket.send_json({"partial_response": chunk, "agent": "timesheet"})

    state["results"].append(reply)
    return state


