from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from src.graph.state import AgentState
from src.tools.filesystem import filesystem_tools


def tester_agent(state: AgentState) -> AgentState:
    llm = ChatMistralAI(model="mistral-large-latest", temperature=0)

    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=(
            "You are a QA engineer. Your job is to run the project's test suite and build commands. "
            "First detect the project type by reading composer.json, package.json, or pyproject.toml. "
            "Then run the appropriate test command. "
            "Report the results clearly. End with TEST_PASSED or TEST_FAILED."
        )),
        HumanMessage(content=(
            f"Task: {state['task']}\n\n"
            f"Files changed:\n" + "\n".join(state["code_changes"]) +
            "\n\nDetect the project type and run all tests."
        )),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm, filesystem_tools, prompt)
    executor = AgentExecutor(agent=agent, tools=filesystem_tools, max_iterations=10, verbose=False)

    result = executor.invoke({"input": state["task"]})
    test_output = result.get("output", "")
    passed = "TEST_PASSED" in test_output or "passed" in test_output.lower()

    return {**state, "test_result": test_output, "test_passed": passed}