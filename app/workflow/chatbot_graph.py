import asyncio
from typing import Callable, Awaitable, Dict, Any

from ..state import ChatbotState
from ..agents import (
    initial_agent,
    router_agent,
    timesheet_agent,
    leave_agent,
    faq_agent,
    consolidator_agent,
)


class WorkflowApp:
    """A minimal orchestrator that mimics a LangGraph-like workflow.

    It supports:
      - Entry node execution
      - Conditional routing (initial -> router or END)
      - Parallel execution of domain agents based on router output
      - Consolidation step
    """

    def __init__(self) -> None:
        self.entrypoint: Callable[[ChatbotState], Awaitable[ChatbotState]] = initial_agent

    async def invoke(self, state: ChatbotState, websocket=None) -> ChatbotState:
        # Run initial agent
        state = await initial_agent(state, websocket=websocket)

        # If simple message, end early
        if state.get("is_simple_message", False):
            return state

        # Router
        state = await router_agent(state)

        pending_agents = state.get("pending_agents", [])
        if not pending_agents:
            return state

        # Map entries to callables
        agent_map: Dict[str, Callable[[ChatbotState], Awaitable[ChatbotState]]] = {
            "Timesheet": lambda s: timesheet_agent(s, websocket=websocket),
            "Leave": lambda s: leave_agent(s, websocket=websocket),
            "FAQ": lambda s: faq_agent(s, websocket=websocket),
        }

        # Filter only supported agents
        selected = [a for a in pending_agents if a in agent_map]
        if not selected:
            return state

        # If single agent, run sequentially
        if len(selected) == 1:
            state = await agent_map[selected[0]](state)
            return state

        # Multiple agents: run in parallel on copies of state to avoid mutation conflicts
        async def run_agent(agent_key: str) -> Any:
            sub_state: ChatbotState = ChatbotState(
                user_id=state.get("user_id", ""),
                session_id=state.get("session_id", ""),
                user_input=state.get("user_input", ""),
                results=list(state.get("results", [])),
                current_task=state.get("current_task"),
                context_memory=dict(state.get("context_memory", {})),
                pending_agents=list(state.get("pending_agents", [])),
                requires_human_review=state.get("requires_human_review", False),
                is_simple_message=state.get("is_simple_message", False),
            )
            sub_state["results"] = list(state.get("results", []))
            result_state = await agent_map[agent_key](sub_state)
            return result_state

        results = await asyncio.gather(*[run_agent(a) for a in selected])

        # Merge results back
        merged_results = []
        for rs in results:
            merged_results.extend(rs.get("results", []))
        state["results"] = merged_results

        # Consolidate
        state = await consolidator_agent(state, websocket=websocket)
        return state


workflow_app = WorkflowApp()


