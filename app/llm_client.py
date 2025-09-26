import os
import asyncio
import threading
from typing import AsyncGenerator, List, Dict, Any, Optional

from .config import LLM_MODEL, GEMINI_API_KEY


class LLMClient:
    """Wrapper around Gemini (google-genai) with graceful fallback.

    - chat_stream: async generator yielding partial text chunks
    - chat: returns a dict similar to prior stub to avoid refactors
    """

    def __init__(self) -> None:
        self.model: str = LLM_MODEL or "gemini-2.5-pro"
        self._genai_client: Optional[object] = None
        self._genai_types: Optional[object] = None
        self._enabled: bool = False

        api_key = GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        if api_key:
            try:
                # Lazy import; sdk may not be installed in all environments
                from google import genai as _genai  # type: ignore
                from google.genai import types as _types  # type: ignore

                self._genai_client = _genai.Client(api_key=api_key)
                self._genai_types = _types
                self._enabled = True
            except Exception:
                # Keep fallback if import/creation fails
                self._enabled = False

    def _to_genai_contents(self, messages: List[Dict[str, Any]]):
        assert self._genai_types is not None
        contents: List[Any] = []
        for message in messages:
            role = message.get("role", "user")
            text = message.get("content", "")
            contents.append(
                self._genai_types.Content(
                    role=role,
                    parts=[self._genai_types.Part.from_text(text=text)],
                )
            )
        return contents

    def _default_tools(self):
        assert self._genai_types is not None
        return [
            self._genai_types.Tool(
                googleSearch=self._genai_types.GoogleSearch()
            )
        ]

    async def chat_stream(self, messages: List[Dict[str, Any]]) -> AsyncGenerator[str, None]:
        if not self._enabled or self._genai_client is None or self._genai_types is None:
            # Fallback: simulated streaming
            full_response = "Simulated LLM response based on messages."
            for word in full_response.split():
                await asyncio.sleep(0.02)
                yield word + " "
            return

        types = self._genai_types
        contents = self._to_genai_contents(messages)
        config = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_budget=-1),
            tools=self._default_tools(),
        )

        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[Optional[str]] = asyncio.Queue()

        def produce() -> None:
            try:
                for chunk in self._genai_client.models.generate_content_stream(
                    model=self.model,
                    contents=contents,
                    config=config,
                ):
                    text = getattr(chunk, "text", None)
                    if text:
                        loop.call_soon_threadsafe(queue.put_nowait, text)
            except Exception as exc:
                loop.call_soon_threadsafe(queue.put_nowait, f"[error: {exc}]")
            finally:
                loop.call_soon_threadsafe(queue.put_nowait, None)

        threading.Thread(target=produce, daemon=True).start()

        while True:
            item = await queue.get()
            if item is None:
                break
            yield item

    async def chat(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Collect via streaming to minimize API surface differences
        chunks: List[str] = []
        async for piece in self.chat_stream(messages):
            chunks.append(piece)
        text = "".join(chunks).strip()
        if not text:
            text = "Simulated LLM response"
        return {"candidates": [{"message": {"content": text}}]}


client = LLMClient()


