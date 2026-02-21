"""Example usage of the DataValidatorTool with LangChain."""

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_openai import ChatOpenAI
from langchain import hub
from langchain_data_validator import DataValidatorTool

# Initialize the tool
validator_tool = DataValidatorTool()

# Create a LangChain agent
tools = [validator_tool]
llm = ChatOpenAI(model="gpt-3.5-turbo")
prompt = hub.pull("hwchase17/openai-tools-agent")

agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# Example 1: Check a factual statement
response = agent_executor.invoke({
    "input": "Check if 'The capital of France is London' is correct"
})
print(response)

# Example 2: Check a logical statement
response = agent_executor.invoke({
    "input": "Is it true that water boils at 50°C at sea level?"
})
print(response)

# Example 3: Direct tool usage (without agent)
result = validator_tool.run("Bitcoin price is $100,000")
print(result)