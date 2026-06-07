from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from src.graph.state import AgentState
from src.tools.filesystem import filesystem_tools


def reviewer_agent(state: AgentState) -> AgentState:
    llm = ChatMistralAI(model="mistral-large-latest", temperature=0)

    changed_files = "\n".join(state["code_changes"]) if state["code_changes"] else "Unknown"

    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=(
            "You are a senior code reviewer. Review the changed files for:\n"
            "- Syntax errors\n"
            "- Logic bugs\n"
            "- Duplicate or redundant code\n"
            "- Framework/language convention violations\n"
            "- Security issues\n"
            "Read each changed file and provide structured feedback. "
            "End your review with either APPROVED or NEEDS_CHANGES."
        )),
        HumanMessage(content=(
            f"Task implemented: {state['task']}\n\n"
            f"Files changed:\n{changed_files}\n\n"
            "Please review all changed files thoroughly."
        )),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm, filesystem_tools, prompt)
    executor = AgentExecutor(agent=agent, tools=filesystem_tools, max_iterations=15, verbose=False)

    result = executor.invoke({"input": state["task"]})
    feedback = result.get("output", "")

    return {**state, "review_feedback": feedback}