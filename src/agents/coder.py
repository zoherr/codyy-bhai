from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from src.graph.state import AgentState
from src.tools.filesystem import filesystem_tools


def coder_agent(state: AgentState) -> AgentState:
    llm = ChatMistralAI(model="mistral-large-latest", temperature=0)

    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=(
            "You are an expert software engineer. Implement the requested feature by writing "
            "and modifying files using the available tools. Follow the plan exactly. "
            "Write clean, idiomatic code that follows the conventions you found in the codebase. "
            "After implementation, list all files you modified."
        )),
        HumanMessage(content=(
            f"Task: {state['task']}\n\n"
            f"Plan:\n" + "\n".join(state["plan"]) +
            f"\n\nCodebase context:\n{state['context']}\n\n"
            "Now implement the feature."
        )),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm, filesystem_tools, prompt)
    executor = AgentExecutor(agent=agent, tools=filesystem_tools, max_iterations=25, verbose=False)

    result = executor.invoke({"input": state["task"]})
    output = result.get("output", "")

    code_changes = [t[0].tool_input.get("filepath", "")
                    for t in result.get("intermediate_steps", [])
                    if t[0].tool == "write_file"]

    return {**state, "code_changes": code_changes, "error": None}