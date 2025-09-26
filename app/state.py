from typing import TypedDict, List, Optional, Dict, Any


class ChatbotState(TypedDict, total=False):
    user_id: str
    session_id: str
    user_input: str
    results: List[str]
    current_task: Optional[str]
    context_memory: Dict[str, Any]
    pending_agents: List[str]
    requires_human_review: bool
    is_simple_message: bool


