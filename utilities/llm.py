import os
import logging
from langchain_openai import AzureChatOpenAI

logger = logging.getLogger(__name__)


def _require_env(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise EnvironmentError(f"Missing required environment variable: '{key}'")
    return value


class LLMService:
    def __init__(self):
        self.llm = AzureChatOpenAI(
            azure_deployment=_require_env("AZURE_OPENAI_DEPLOYMENT"),
            azure_endpoint=_require_env("AZURE_OPENAI_ENDPOINT"),
            api_key=_require_env("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
            temperature=0.3,
            streaming=True,
        )

    def invoke(self, prompt: str) -> str:
        response = self.llm.invoke(prompt)
        return response.content

    def stream(self, prompt: str):
        for chunk in self.llm.stream(prompt):
            if chunk.content:
                yield chunk.content
