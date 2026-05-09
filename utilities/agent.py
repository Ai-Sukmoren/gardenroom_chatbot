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
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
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
]

memory = ConversationBufferWindowMemory(
    memory_key="chat_history",
    k=5,
    return_messages=True,
)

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
    memory=memory,
    verbose=False,
    handle_parsing_errors=True,
    max_iterations=5,
)


def generate_response(prompt: str) -> str:
    logger.info("Generating response for prompt: %.80s", prompt)
    try:
        result = agent_executor.invoke({"input": prompt})
        return result["output"]
    except Exception:
        logger.exception("Agent failed to generate response")
        raise
