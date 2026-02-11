import ollama
from langchain_community.chat_models import ChatOllama


class LLMService:
    def __init__(self):
        self.model_name = "gemma3:4b"
        self.llm = self._init_ollama()

    def _init_ollama(self) -> ChatOllama:
        return ChatOllama(
            model=self.model_name,
            temperature=0.3
        )

    # Non-streaming (for agent)
    def invoke(self, prompt: str) -> str:
        response = self.llm.invoke(prompt)
        return response.content

    # Native streaming (for UI if needed)
    def ollama_stream(self, prompt: str):
        stream = ollama.chat(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            stream=True
        )

        for chunk in stream:
            yield chunk["message"]["content"]
