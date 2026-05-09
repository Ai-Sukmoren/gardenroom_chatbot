import logging
from pathlib import Path
from utilities.llm import LLMService
import pandas as pd

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
_reviews_path = BASE_DIR / "gardenroom_reviews.xlsx"

try:
    df = pd.read_excel(_reviews_path)
    logger.info("Loaded %d review rows from %s", len(df), _reviews_path)
except FileNotFoundError:
    logger.error("Reviews file not found: %s", _reviews_path)
    df = pd.DataFrame()

llm = LLMService()


class ChainFunction:

    @staticmethod
    def function_1(question: str) -> str:
        response = ""
        for chunk in llm.stream(question):
            response += chunk
        return response

    @staticmethod
    def function_2(question: str) -> str:
        if df.empty:
            return "No review data available."

        context = df.sample(n=min(5, len(df))).to_string()
        prompt = f"""
Context:
{context}

Question:
{question}
"""
        response = ""
        for chunk in llm.stream(prompt):
            response += chunk
        return response
