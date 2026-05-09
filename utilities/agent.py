import os
import logging

from langchain.tools import Tool
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.memory import ConversationBufferWindowMemory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import AzureChatOpenAI

from utilities.function import ChainFunction
from utilities.llm import _require_env

logger = logging.getLogger(__name__)

chain = ChainFunction()

llm = AzureChatOpenAI(
    azure_deployment=_require_env("AZURE_OPENAI_DEPLOYMENT"),
    azure_endpoint=_require_env("AZURE_OPENAI_ENDPOINT"),
    api_key=_require_env("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2025-01-01-preview"),
    temperature=1,
)

tools = [
    Tool.from_function(
        name="function_1",
        description="Use this tool to answer hotel-related questions.",
        func=chain.function_1,
        return_direct=True,
    ),
    Tool.from_function(
        name="function_2",
        description="Use this tool to analyze customer review data and answer questions based on reviews.",
        func=chain.function_2,
        return_direct=True,
    ),
    Tool.from_function(
        name="function_3",
        description="Use this tool to provide WiFi network name and password.",
        func=chain.function_3,
        return_direct=True,
    ),
    Tool.from_function(
        name="function_4",
        description="Use this tool to perform deep analysis on all customer reviews — trends, ratings, common complaints, praises, or any statistics across the full review dataset.",
        func=chain.function_4,
        return_direct=True,
    ),
    Tool.from_function(
        name="function_5",
        description="Use this tool to search for specific reviews by visitor name, keyword, date, or any term. Input should be the search term only (e.g. a visitor's name).",
        func=chain.function_5,
        return_direct=True,
    ),
]

agent_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are Jarvis, a professional hotel assistant for Garden Room Hostel in Bangkok. Help guests with their questions professionally and concisely."),
    MessagesPlaceholder("chat_history", optional=True),
    ("human", "{input}"),
    MessagesPlaceholder("agent_scratchpad"),
])

agent = create_tool_calling_agent(llm, tools, agent_prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=False,
    handle_parsing_errors=True,
    max_iterations=5,
)


def make_memory(k: int = 10) -> ConversationBufferWindowMemory:
    return ConversationBufferWindowMemory(
        memory_key="chat_history",
        k=k,
        return_messages=True,
    )


def generate_response(prompt: str, memory: ConversationBufferWindowMemory) -> str:
    logger.info("Generating response for prompt: %.80s", prompt)
    try:
        result = agent_executor.invoke({
            "input": prompt,
            "chat_history": memory.chat_memory.messages,
        })
        output = result["output"]
        memory.save_context({"input": prompt}, {"output": output})
        return output
    except Exception:
        logger.exception("Agent failed to generate response")
        raise
