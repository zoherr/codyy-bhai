from langgraph.graph import StateGraph, END
from src.graph.state import AgentState
from src.agents.planner import planner_agent
from src.agents.context import context_agent
from src.agents.coder import coder_agent
from src.agents.reviewer import reviewer_agent
from src.agents.tester import tester_agent


MAX_RETRIES = 2


def should_retry(state: AgentState) -> str:
    if not state["test_passed"] and state["retry_count"] < MAX_RETRIES:
        return "retry"
    return "done"


def increment_retry(state: AgentState) -> AgentState:
    return {**state, "retry_count": state["retry_count"] + 1}


def report_agent(state: AgentState) -> AgentState:
    status = "✅ Completed" if state["test_passed"] else "❌ Failed"
    files_changed = len(set(state["code_changes"]))
    files_read = len(set(state["files_read"]))

    report = (
        f"{status}\n\n"
        f"**Files Explored:** {files_read}\n"
        f"**Files Changed:** {files_changed}\n\n"
        f"**Changed Files:**\n" +
        "\n".join(f"• {f}" for f in set(state["code_changes"])) +
        f"\n\n**Test Results:**\n{state['test_result']}\n\n"
        f"**Review Summary:**\n{state['review_feedback']}"
    )

    return {**state, "final_report": report}


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("planner_node", planner_agent)
    graph.add_node("context_node", context_agent)
    graph.add_node("coder_node", coder_agent)
    graph.add_node("reviewer_node", reviewer_agent)
    graph.add_node("tester_node", tester_agent)
    graph.add_node("retry_node", increment_retry)
    graph.add_node("report_node", report_agent)

    graph.set_entry_point("planner_node")
    graph.add_edge("planner_node", "context_node")
    graph.add_edge("context_node", "coder_node")
    graph.add_edge("coder_node", "reviewer_node")
    graph.add_edge("reviewer_node", "tester_node")
    graph.add_conditional_edges("tester_node", should_retry, {"retry": "retry_node", "done": "report_node"})
    graph.add_edge("retry_node", "coder_node")
    graph.add_edge("report_node", END)

    return graph.compile()


deep_agent_graph = build_graph()