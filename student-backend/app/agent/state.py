from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

@dataclass
class StudentAgentState:
    messages: List[Dict[str, str]] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    student_id: Optional[int] = None
    memory: Dict[str, Any] = field(default_factory=dict)
    weak_points: List[Dict[str, Any]] = field(default_factory=list)
    retrieved_docs: List[Dict[str, Any]] = field(default_factory=list)
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    response: str = ""
    needs_reflection: bool = False
    profile_updated: bool = False
