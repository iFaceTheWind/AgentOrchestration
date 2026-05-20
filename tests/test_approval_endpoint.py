from fastapi.testclient import TestClient

from src.api.routes import workflow_manager
from src.api.server import create_app
from src.orchestrator.workflow import StepStatus, WorkflowStep


AUTH_HEADERS = {"Authorization": "Bearer test-token"}


def setup_function():
    workflow_manager._workflows.clear()


def create_waiting_approval_workflow(workflow_status=StepStatus.RUNNING):
    workflow = workflow_manager.create_workflow("deploy", "requires manual approval")
    workflow.status = workflow_status
    step = WorkflowStep("human approval", lambda: None, requires_approval=True)
    step.status = StepStatus.WAITING_APPROVAL
    workflow.add_step(step)
    return workflow, step


def test_approve_human_step_when_authorized():
    workflow, step = create_waiting_approval_workflow()
    client = TestClient(create_app())

    response = client.post(
        f"/api/v2/workflows/{workflow.id}/steps/{step.id}/approve",
        json={"approved_by": "ops-user", "comment": "looks good"},
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 200
    assert response.json() == {
        "workflow_id": workflow.id,
        "step_id": step.id,
        "status": "completed",
        "approved_by": "ops-user",
    }
    assert step.status == StepStatus.COMPLETED
    assert step.result == {"approved": True, "approved_by": "ops-user"}
    assert step.approval["comment"] == "looks good"


def test_approve_human_step_requires_authorization_header():
    workflow, step = create_waiting_approval_workflow()
    client = TestClient(create_app())

    response = client.post(
        f"/api/v2/workflows/{workflow.id}/steps/{step.id}/approve",
        json={"approved_by": "ops-user"},
    )

    assert response.status_code == 401
    assert step.status == StepStatus.WAITING_APPROVAL
    assert step.result is None
    assert step.approval is None


def test_approve_human_step_rejects_malformed_request_before_mutation():
    workflow, step = create_waiting_approval_workflow()
    client = TestClient(create_app())

    response = client.post(
        f"/api/v2/workflows/{workflow.id}/steps/{step.id}/approve",
        json={"approved_by": ""},
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 422
    assert step.status == StepStatus.WAITING_APPROVAL
    assert step.result is None
    assert step.approval is None


def test_approve_human_step_rejects_malformed_path_before_mutation():
    workflow, step = create_waiting_approval_workflow()
    client = TestClient(create_app())

    response = client.post(
        f"/api/v2/workflows/not-a-uuid/steps/{step.id}/approve",
        json={"approved_by": "ops-user"},
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "workflow_id must be a valid UUID"
    assert workflow.status == StepStatus.RUNNING
    assert step.status == StepStatus.WAITING_APPROVAL
    assert step.result is None
    assert step.approval is None


def test_approve_human_step_rejects_non_running_workflow_before_mutation():
    workflow, step = create_waiting_approval_workflow(workflow_status=StepStatus.PENDING)
    client = TestClient(create_app())

    response = client.post(
        f"/api/v2/workflows/{workflow.id}/steps/{step.id}/approve",
        json={"approved_by": "ops-user"},
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 409
    assert (
        response.json()["detail"]
        == "Workflow must be running before a human step can be approved"
    )
    assert step.status == StepStatus.WAITING_APPROVAL
    assert step.result is None
    assert step.approval is None
