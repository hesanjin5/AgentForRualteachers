import pytest
from app.agent.state import StudentAgentState


class TestStudentAgentStateDetailed:
    def test_all_fields_default(self):
        state = StudentAgentState()
        assert state.messages == []
        assert state.context == {}
        assert state.student_id is None
        assert state.memory == {}
        assert state.weak_points == []
        assert state.retrieved_docs == []
        assert state.tool_calls == []
        assert state.response == ""
        assert state.needs_reflection is False
        assert state.profile_updated is False

    def test_messages_assignment(self):
        msgs = [
            {"role": "user", "content": "hello"},
            {"role": "assistant", "content": "hi"}
        ]
        state = StudentAgentState(messages=msgs)
        assert len(state.messages) == 2
        assert state.messages[0]["role"] == "user"

    def test_weak_points_assignment(self):
        wps = [
            {"topic": "分数", "mastery_level": 0.3, "subject": "数学"},
            {"topic": "时态", "mastery_level": 0.5, "subject": "英语"}
        ]
        state = StudentAgentState(weak_points=wps)
        assert len(state.weak_points) == 2
        assert state.weak_points[0]["topic"] == "分数"

    def test_memory_assignment(self):
        mem = {"learning_style": "visual", "preferences": {"type": "选择题"}}
        state = StudentAgentState(memory=mem)
        assert state.memory["learning_style"] == "visual"

    def test_retrieved_docs_assignment(self):
        docs = [{"content": "test", "score": 0.9}]
        state = StudentAgentState(retrieved_docs=docs)
        assert len(state.retrieved_docs) == 1

    def test_profile_updated(self):
        state = StudentAgentState(profile_updated=True)
        assert state.profile_updated is True

    def test_needs_reflection(self):
        state = StudentAgentState(needs_reflection=True)
        assert state.needs_reflection is True
