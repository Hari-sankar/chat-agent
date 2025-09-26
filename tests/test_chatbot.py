from fastapi.testclient import TestClient
from chatbot_project.app.main import app


client = TestClient(app)


def test_websocket_final_response_present():
    with client.websocket_connect("/ws/chat") as ws:
        ws.send_json({"user_id": "u1", "session_id": "s1", "message": "hello"})
        final = None
        for _ in range(200):
            data = ws.receive_json()
            if "response" in data:
                final = data
                break
        assert final is not None
        assert isinstance(final["response"], str)


