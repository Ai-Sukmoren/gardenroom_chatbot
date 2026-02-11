from utilities.llm import LLMService

llm = LLMService()

class ChainFunction:
    @staticmethod
    def function_1(question: str, max_attempts: int = 3) -> str:
        response = ""
        for chunk in llm.ollama_stream(question):
            response += chunk
        return response

chain_function = ChainFunction()

