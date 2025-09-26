from ..state import ChatbotState
from ..llm_client import client


async def initial_agent(state: ChatbotState, websocket=None) -> ChatbotState:
    prompt = (
        "Detect if message is greeting, thanks, or ending: "
        f"{state['user_input']}. Reply or 'skip'."
    )

    response = client.chat_stream([{"role": "user", "content": prompt}])

    reply = ""
    async for chunk in response:
        reply += chunk
        if websocket:
            await websocket.send_json({"partial_response": chunk, "agent": "initial"})

    if reply.strip().lower() != "skip":
        state["results"].append(reply)
        state["is_simple_message"] = True
    else:
        state["is_simple_message"] = False
    return state


