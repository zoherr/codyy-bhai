from typing import TypedDict, Annotated, List, Optional
from operator import add


class AgentState(TypedDict):
    task: str
    plan: List[str]
    context: str
    files_read: Annotated[List[str], add]
    code_changes: Annotated[List[str], add]
    review_feedback: str
    test_result: str
    test_passed: bool
    retry_count: int
    final_report: str
    error: Optional[str]
