from langchain.tools import Tool
from langchain.agents import AgentExecutor, create_react_agent
from langchain.chains.conversation.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate
from langchain_community.chat_models import ChatOllama

import pandas as pd
from utilities.function import ChainFunction

# Load dataframe ONCE when module loads
df = pd.read_excel(
    r"C:\Users\User\Desktop\gardenroom_chatbot\gardenroom_reviews.xlsx"
)

# Create chain instance
chain = ChainFunction()


# ------------------------
# LLM (LangChain Ollama)
# ------------------------
llm = ChatOllama(
    model="gemma3:4b",
    temperature=0.3
)


# ------------------------
# TOOLS
# ------------------------
from langchain.tools import Tool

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
    )
]



# ------------------------
# MEMORY
# ------------------------
memory = ConversationBufferWindowMemory(
    memory_key="chat_history",
    k=1,
    return_messages=True,
)


# ------------------------
# PROMPT
# ------------------------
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


# ------------------------
# CREATE AGENT
# ------------------------
agent = create_react_agent(
    llm,
    tools,
    agent_prompt
)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    memory=memory,
    verbose=False,
    handle_parsing_errors=True
)


# ------------------------
# RESPONSE FUNCTION
# ------------------------
def generate_response(prompt: str):
    response = agent_executor.invoke({"input": prompt})
    return response["output"]
