"""Workflow Manager — Defines and executes multi-step agent workflows."""

from enum import Enum
from time import time
from typing import Any, Callable, Dict, List, Optional
from uuid import UUID, uuid4


class StepStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class WorkflowStep:
    def __init__(
        self,
        name: str,
        handler: Callable,
        retries: int = 0,
        timeout: int = 300,
        requires_approval: bool = False,
    ):
        self.id = str(uuid4())
        self.name = name
        self.handler = handler
        self.retries = retries
        self.timeout = timeout
        self.requires_approval = requires_approval
        self.status = StepStatus.PENDING
        self.result: Any = None
        self.error: Optional[str] = None
        self.approval: Optional[Dict[str, Any]] = None


class Workflow:
    def __init__(self, name: str, description: str = ""):
        self.id = str(uuid4())
        self.name = name
        self.description = description
        self.steps: List[WorkflowStep] = []
        self._step_map: Dict[str, WorkflowStep] = {}
        self.status = StepStatus.PENDING

    def add_step(self, step: WorkflowStep) -> "Workflow":
        self.steps.append(step)
        self._step_map[step.id] = step
        return self

    def get_step(self, step_id: str) -> Optional[WorkflowStep]:
        return self._step_map.get(step_id)


class WorkflowManager:
    def __init__(self):
        self._workflows: Dict[str, Workflow] = {}

    def create_workflow(self, name: str, description: str = "") -> Workflow:
        workflow = Workflow(name, description)
        self._workflows[workflow.id] = workflow
        return workflow

    def get_workflow(self, workflow_id: str) -> Optional[Workflow]:
        return self._workflows.get(workflow_id)

    def list_workflows(self) -> List[Workflow]:
        return list(self._workflows.values())

    def delete_workflow(self, workflow_id: str) -> bool:
        return self._workflows.pop(workflow_id, None) is not None

    def execute_workflow(self, workflow_id: str) -> bool:
        workflow = self._workflows.get(workflow_id)
        if not workflow:
            return False

        workflow.status = StepStatus.RUNNING
        for step in workflow.steps:
            step.status = StepStatus.RUNNING
            try:
                result = step.handler()
                step.result = result
                step.status = StepStatus.COMPLETED
            except Exception as e:
                step.error = str(e)
                step.status = StepStatus.FAILED
                workflow.status = StepStatus.FAILED
                return False

        workflow.status = StepStatus.COMPLETED
        return True


class ApprovalValidationError(ValueError):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class WorkflowApprovalService:
    def __init__(self, workflow_manager: WorkflowManager):
        self.workflow_manager = workflow_manager

    def approve_human_step(
        self,
        workflow_id: str,
        step_id: str,
        approved_by: str,
        comment: Optional[str] = None,
    ) -> Dict[str, Any]:
        workflow_id = self._validate_uuid(workflow_id, "workflow_id")
        step_id = self._validate_uuid(step_id, "step_id")
        approved_by = self._validate_required_text(approved_by, "approved_by")

        workflow = self.workflow_manager.get_workflow(workflow_id)
        if not workflow:
            raise ApprovalValidationError(404, "Workflow not found")

        if workflow.status != StepStatus.RUNNING:
            raise ApprovalValidationError(
                409,
                "Workflow must be running before a human step can be approved",
            )

        step = workflow.get_step(step_id)
        if not step:
            raise ApprovalValidationError(404, "Workflow step not found")

        if not step.requires_approval:
            raise ApprovalValidationError(
                409,
                "Workflow step does not require human approval",
            )

        if step.status != StepStatus.WAITING_APPROVAL:
            raise ApprovalValidationError(409, "Workflow step is not waiting for approval")

        step.approval = {
            "approved_by": approved_by,
            "comment": comment,
            "approved_at": time(),
        }
        step.status = StepStatus.COMPLETED
        step.result = {"approved": True, "approved_by": approved_by}

        return {
            "workflow_id": workflow.id,
            "step_id": step.id,
            "status": step.status.value,
            "approved_by": approved_by,
        }

    @staticmethod
    def _validate_uuid(value: str, field_name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ApprovalValidationError(400, f"{field_name} is required")
        try:
            UUID(value)
        except ValueError as exc:
            raise ApprovalValidationError(400, f"{field_name} must be a valid UUID") from exc
        return value

    @staticmethod
    def _validate_required_text(value: str, field_name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ApprovalValidationError(400, f"{field_name} is required")
        return value.strip()

# 2019-03-27T19:58:07 update

# 2019-05-09T09:42:56 update

# 2019-12-03T10:07:42 update

# 2020-01-16T18:43:28 update

# 2020-03-20T10:40:15 update

# 2020-04-17T15:36:50 update

# 2020-05-04T14:44:01 update

# 2020-06-16T13:17:31 update

# 2020-08-05T17:00:24 update

# 2020-09-04T08:29:23 update

# 2020-09-09T17:52:02 update

# 2020-10-23T10:57:44 update

# 2020-12-05T20:55:47 update

# 2021-01-15T19:23:40 update

# 2021-02-03T20:43:12 update

# 2021-03-16T12:26:47 update

# 2021-04-20T14:33:28 update

# 2021-10-14T15:03:32 update

# 2021-10-21T17:24:55 update

# 2021-11-16T17:01:08 update

# 2021-11-22T09:51:21 update

# 2021-12-21T16:15:47 update

# 2022-03-23T16:52:27 update

# 2022-12-21T09:25:50 update

# 2023-01-09T09:55:25 update

# 2023-01-13T11:06:15 update

# 2023-01-26T11:00:59 update

# 2023-02-23T08:56:54 update

# 2023-05-17T08:07:16 update

# 2023-06-06T17:09:34 update

# 2023-06-13T10:35:28 update

# 2023-08-24T20:36:06 update

# 2023-10-30T19:10:13 update

# 2024-01-02T08:27:25 update

# 2024-01-24T12:13:15 update

# 2024-02-08T13:35:49 update

# 2024-05-07T16:09:24 update

# 2024-05-11T09:48:46 update

# 2024-05-21T19:25:41 update

# 2024-06-05T12:00:30 update

# 2024-06-25T09:40:26 update

# 2024-09-17T13:49:39 update

# 2024-10-14T17:39:35 update

# 2024-11-27T20:14:35 update

# 2024-12-25T19:31:41 update

# 2025-01-16T13:15:09 update

# 2025-02-05T14:06:59 update

# 2025-02-17T20:55:11 update

# 2025-04-30T19:36:53 update

# 2025-07-17T10:14:40 update

# 2025-08-29T12:13:15 update

# 2025-09-03T13:51:11 update

# 2025-09-19T16:08:24 update

# 2025-11-27T08:38:12 update

# 2026-01-27T13:23:38 update

# 2026-01-28T11:22:50 update
