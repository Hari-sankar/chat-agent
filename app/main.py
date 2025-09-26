from fastapi import FastAPI, WebSocket
from starlette.websockets import WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from .state import ChatbotState
from .workflow.chatbot_graph import workflow_app


app = FastAPI(title="LangGraph Chatbot", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.websocket("/ws/chat")
async def chat_ws(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            state: ChatbotState = ChatbotState(
                user_id=data.get("user_id", "anon"),
                session_id=data.get("session_id", "sess1"),
                user_input=data.get("message"),
                results=[],
                current_task=None,
                context_memory={},
                pending_agents=[],
                requires_human_review=False,
                is_simple_message=False,
            )

            final_state = await workflow_app.invoke(state, websocket=websocket)

            final_response = final_state.get("results", [""])
            await websocket.send_json(
                {
                    "response": final_response[-1] if final_response else "",
                    "requires_human": final_state.get("requires_human_review", False),
                }
            )
    except WebSocketDisconnect:
        # Client disconnected
        pass
    except Exception as e:
        await websocket.send_json({"error": str(e)})
    finally:
        await websocket.close()


