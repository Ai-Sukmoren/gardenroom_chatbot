import sys
import os
from dotenv import load_dotenv

import ollama
from langchain_community.chat_models import ChatOpenAI, ChatOllama


class LLMService:
    def __init__(self, provider: str = "openai"):
        """
        provider: "openai" or "ollama"
        """
        self.provider = provider

        self._setup_paths()
        self._load_environment()

        if self.provider == "openai":
            self.model_name = "gpt-4o-mini"  # safer than gpt-5.2
            self.llm = self._init_openai()

        elif self.provider == "ollama":
            self.model_name = "gemma3:4b"
            self.llm = self._init_ollama()

        else:
            raise ValueError("Provider must be 'openai' or 'ollama'")

    # ------------------------
    # Setup
    # ------------------------

    def _setup_paths(self):
        sys.path.append(r"C:\Users\User\Desktop\gardenroom_chatbot")

    def _load_environment(self):
        load_dotenv()
        os.environ["OPENAI_API_KEY"] = os.getenv("API_KEY")
        os.environ["OPENAI_API_BASE"] = "https://api.apifree.ai/v1"

    # ------------------------
    # OpenAI
    # ------------------------

    def _init_openai(self) -> ChatOpenAI:
        return ChatOpenAI(
            model=self.model_name,
            temperature=0.7,
            streaming=False  # IMPORTANT for agent stability
        )

    # ------------------------
    # Ollama (LangChain version)
    # ------------------------

    def _init_ollama(self) -> ChatOllama:
        return ChatOllama(
            model=self.model_name,
            temperature=0.3
        )

    # ------------------------
    # Simple Invoke (Non-streaming)
    # ------------------------

    def invoke(self, prompt: str) -> str:
        response = self.llm.invoke(prompt)
        return response.content

    # ------------------------
    # OpenAI Streaming
    # ------------------------

    def openai_stream(self, prompt: str):
        for chunk in self.llm.stream(prompt):
            yield chunk.content

    # ------------------------
    # Native Ollama Streaming (Fastest)
    # ------------------------

    def ollama_stream(self, prompt: str):
        stream = ollama.chat(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            stream=True
        )

        for chunk in stream:
            yield chunk["message"]["content"]
