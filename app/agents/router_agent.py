import json
from ..state import ChatbotState
from ..llm_client import client


async def router_agent(state: ChatbotState) -> ChatbotState:
    if state.get("is_simple_message", False):
        state["pending_agents"] = []
        return state

    prompt = (
        "Route the message to agents (Timesheet, Leave, FAQ). Return JSON: "
        "{'next_agents':[], 'requires_human_review':false}. Message: "
        f"{state['user_input']}"
    )
    response = await client.chat([{"role": "user", "content": prompt}])

    try:
        data = json.loads(response["candidates"][0]["message"]["content"])
        state["pending_agents"] = data.get("next_agents", [])
        state["requires_human_review"] = data.get("requires_human_review", False)
    except Exception:
        state["pending_agents"] = []
        state["requires_human_review"] = True
    return state


