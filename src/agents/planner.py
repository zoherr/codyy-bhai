from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage, SystemMessage
from src.graph.state import AgentState


def planner_agent(state: AgentState) -> AgentState:
    llm = ChatMistralAI(model="mistral-large-latest", temperature=0)

    messages = [
        SystemMessage(content=(
            "You are a senior software architect. Given a feature request, break it down "
            "into a clear, numbered implementation plan. Each step should be a concrete action. "
            "Output only the numbered list, nothing else."
        )),
        HumanMessage(content=f"Feature request: {state['task']}"),
    ]

    response = llm.invoke(messages)
    plan_text = response.content.strip()
    plan_steps = [line.strip() for line in plan_text.splitlines() if line.strip()]

    return {**state, "plan": plan_steps}