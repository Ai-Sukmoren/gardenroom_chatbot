import os
import logging

from langchain.tools import Tool
from langchain.agents import AgentExecutor, create_react_agent
from langchain.chains.conversation.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate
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
    temperature=0.3,
    streaming=True,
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

agent_prompt = PromptTemplate.from_template(
"""
You are Jarvis, a professional hotel assistant.

You have access to the following tools:

{tools}

To use a tool:

Thought: Do I need to use a tool? Yes
Action: one of [{tool_names}]
Action Input: input
Observation: result

If no tool needed:

Thought: Do I need to use a tool? No
Final Answer: your response

Previous conversation history:
{chat_history}

New input: {input}
{agent_scratchpad}
"""
)

agent = create_react_agent(llm, tools, agent_prompt)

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
