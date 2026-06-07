from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from src.graph.state import AgentState
from src.tools.filesystem import filesystem_tools


def context_agent(state: AgentState) -> AgentState:
    llm = ChatMistralAI(model="mistral-large-latest", temperature=0)

    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=(
            "You are a codebase explorer. Your job is to read and understand the existing project "
            "structure to gather context needed for implementation. Use the tools to explore files, "
            "find relevant modules, and collect all information needed. "
            "After exploring, provide a concise summary of what you found."
        )),
        HumanMessage(content=(
            f"Task: {state['task']}\n\n"
            f"Implementation plan:\n" + "\n".join(state["plan"]) +
            "\n\nExplore the codebase and gather all relevant context for this task."
        )),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm, filesystem_tools, prompt)
    executor = AgentExecutor(agent=agent, tools=filesystem_tools, max_iterations=15, verbose=False)

    result = executor.invoke({"input": state["task"]})
    context = result.get("output", "No context gathered")

    files_read = [t.get("tool_input", {}).get("filepath", t.get("tool_input", {}).get("path", ""))
                  for t in result.get("intermediate_steps", [])
                  if t[0].tool in ("read_file", "list_directory")]

    return {**state, "context": context, "files_read": files_read}