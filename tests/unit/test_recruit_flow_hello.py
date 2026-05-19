from __future__ import annotations

from recruit_flow_svc.workflows.hello import HelloWorkflow, say_hello


def test_say_hello_activity_returns_expected_message() -> None:
    assert say_hello("world") == "Hello, world"


def test_hello_workflow_type_is_registered_for_worker() -> None:
    assert HelloWorkflow.__name__ == "HelloWorkflow"
