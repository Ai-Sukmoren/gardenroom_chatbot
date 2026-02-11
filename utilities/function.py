from utilities.llm import LLMService

llm = LLMService()

class ChainFunction:
    @staticmethod
    def function_1(question: str, max_attempts: int = 3) -> str:
        for attempt in range(1, max_attempts + 1):
            try:
                response = ""
                for chunk in llm.ollama_stream(
                    f"""{question}
- in markdown format
"""
                ):
                    response += chunk
                return response

            except Exception as e:
                print(f"Error: {e} | retry {attempt}/{max_attempts}")

        return "Error: failed after multiple attempts"


chain_function = ChainFunction()
