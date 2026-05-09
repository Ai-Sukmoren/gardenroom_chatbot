import logging
from pathlib import Path
from utilities.llm import LLMService
import pandas as pd

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent

# Load root reviews file
def _load_all_reviews() -> pd.DataFrame:
    frames = []

    root_file = BASE_DIR / "gardenroom_reviews.xlsx"
    if root_file.exists():
        frames.append(pd.read_excel(root_file))

    for xlsx in sorted((BASE_DIR / "assets").glob("Gardenroom_Reviews_*.xlsx")):
        frames.append(pd.read_excel(xlsx))

    if not frames:
        logger.error("No review files found.")
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)
    logger.info("Loaded %d total review rows from %d file(s)", len(combined), len(frames))
    return combined

df = _load_all_reviews()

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

    @staticmethod
    def function_3(question: str) -> str:
        wifi_info = {
            "wifi_name": "Gardenroom",
            "wifi_password": "gardenroom67",
        }
        prompt = f"""
You are a helpful assistant for Garden Room Hostel.

WiFi details:
Network name: {wifi_info['wifi_name']}
Password: {wifi_info['wifi_password']}

Question:
{question}
"""
        response = ""
        for chunk in llm.stream(prompt):
            response += chunk
        return response

    @staticmethod
    def function_4(question: str) -> str:
        if df.empty:
            return "No review data available."

        total = len(df)
        columns = df.columns.tolist()

        summary_lines = [f"Total reviews: {total}", f"Columns: {', '.join(columns)}"]

        for col in df.select_dtypes(include="number").columns:
            summary_lines.append(
                f"{col} — min: {df[col].min()}, max: {df[col].max()}, avg: {df[col].mean():.2f}"
            )

        for col in df.select_dtypes(include="object").columns:
            top = df[col].value_counts().head(5).to_dict()
            summary_lines.append(f"{col} top values: {top}")

        stats_context = "\n".join(summary_lines)
        sample_context = df.sample(n=min(20, total)).to_string()

        prompt = f"""
You are a data analyst for Garden Room Hostel. Analyze the review data below and answer the question thoroughly.

--- Statistics ---
{stats_context}

--- Sample Reviews ---
{sample_context}

Question:
{question}
"""
        response = ""
        for chunk in llm.stream(prompt):
            response += chunk
        return response

    @staticmethod
    def function_5(query: str) -> str:
        if df.empty:
            return "No review data available."

        # Search across all columns case-insensitively
        mask = pd.Series([False] * len(df), index=df.index)
        for col in df.columns:
            mask |= df[col].astype(str).str.contains(query, case=False, na=False)

        results = df[mask]

        if results.empty:
            return f"No reviews found matching '{query}'."

        context = results.to_string()
        prompt = f"""
You are a helpful assistant for Garden Room Hostel.

Search query: "{query}"
Matching reviews ({len(results)} found):

{context}

Present these results clearly. List each matching review with all its details.
"""
        response = ""
        for chunk in llm.stream(prompt):
            response += chunk
        return response
