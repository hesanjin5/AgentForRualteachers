"""Agent状态管理"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class AgentState:
    messages: List[Dict[str, str]] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    current_student_id: Optional[int] = None
    memory: Dict[str, Any] = field(default_factory=dict)
    retrieved_docs: List[Dict[str, Any]] = field(default_factory=list)
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    response: str = ""
    needs_reflection: bool = False
