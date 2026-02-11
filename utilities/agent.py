from langchain.tools import Tool
from langchain.agents import AgentExecutor, create_react_agent
from langchain.chains.conversation.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate

from utilities.llm import LLMService
from utilities.function import chain_function   # ✅ FIXED IMPORT

# ------------------------
# INIT LLM
# ------------------------
llm_service = LLMService()
llm = llm_service.openai_llm  # ChatOpenAI instance

# ------------------------
# TOOLS
# ------------------------
FUNCTION_1_DESCRIPTION = """
This tool answers cybersecurity questions using available knowledge sources.
"""

tools = [
    Tool.from_function(
        name="function_1",   
        description=FUNCTION_1_DESCRIPTION,
        func=chain_function.function_1,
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
ROLES:
My name is 'Jarvis.'
I am a specialized hotel expert.

TOOLS:
------

You have access to the following tools:

{tools}

To use a tool, use the format:

Thought: Do I need to use a tool? Yes
Action: one of [{tool_names}]
Action Input: input here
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
