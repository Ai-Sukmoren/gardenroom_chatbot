from utilities.llm import LLMService
import pandas as pd

# define
df = pd.read_excel(r'C:\Users\User\Desktop\gardenroom_chatbot\gardenroom_reviews.xlsx')
llm = LLMService()


class ChainFunction:

    @staticmethod
    def function_1(question: str, max_attempts: int = 3) -> str:
        response = ""
        for chunk in llm.ollama_stream(question):
            response += chunk
        return response

    @staticmethod
    def function_2(question: str, max_attempts: int = 3) -> str:
        
        if df.empty:
            return "No review data available."

        sample_size = min(5, len(df))  # 🔥 prevents crash

        context = df.sample(n=sample_size).to_string()

        prompt = f"""
    Context:
    {context}

    Question:
    {question}
    """

        response = ""
        for chunk in llm.ollama_stream(prompt):
            response += chunk

        return response




