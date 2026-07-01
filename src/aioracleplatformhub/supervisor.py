from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from threading import RLock
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


Priority = Literal["P0", "P1", "P2"]
TaskStatus = Literal["open", "assigned", "in_progress", "blocked", "done"]
RunStatus = Literal["planned", "in_progress", "completed", "blocked"]


class SupervisorAgentRole(BaseModel):
    agent_id: str
    display_name: str
    mission: str
    workstream: str
    default_priority: Priority
    evidence_required: list[str] = Field(default_factory=list)


class SupervisorTask(BaseModel):
    task_id: str = Field(default_factory=lambda: f"task-{uuid4().hex[:10]}")
    title: str
    description: str
    owner_agent_id: str
    priority: Priority
    status: TaskStatus = "open"
    phase: str
    acceptance_criteria: list[str] = Field(default_factory=list)
    evidence_required: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SupervisorRun(BaseModel):
    run_id: str = Field(default_factory=lambda: f"supervisor-run-{uuid4().hex[:10]}")
    objective: str
    status: RunStatus = "planned"
    assigned_task_ids: list[str] = Field(default_factory=list)
    risk_register: list[str] = Field(default_factory=list)
    release_gates: list[str] = Field(default_factory=list)
    decision_log: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SupervisorPlan(BaseModel):
    supervisor_agent_id: str = "phase2_ai_supervisor.v1"
    phase: str = "phase_2_project_expansion"
    operating_model: str
    roles: list[SupervisorAgentRole]
    backlog: list[SupervisorTask]
    latest_run: SupervisorRun | None = None
    release_gates: list[str]


DEFAULT_ROLES: list[SupervisorAgentRole] = [
    SupervisorAgentRole(
        agent_id="phase2_ai_supervisor.v1",
        display_name="Phase 2 AI Supervisor Agent",
        mission="Coordinate specialist agents, validate evidence, escalate risks, and produce release readiness recommendations.",
        workstream="program_control",
        default_priority="P0",
        evidence_required=["agent run ledger", "decision log", "risk register", "release recommendation"],
    ),
    SupervisorAgentRole(
        agent_id="code_quality_agent.v1",
        display_name="Code Quality Agent",
        mission="Find and remediate code, test, dependency, API contract, typing, and runtime defects.",
        workstream="defect_correction",
        default_priority="P0",
        evidence_required=["defect backlog", "test report", "regression checklist"],
    ),
    SupervisorAgentRole(
        agent_id="security_compliance_verifier.v1",
        display_name="Security and Compliance Agent",
        mission="Verify IAM, tenant isolation, audit, approval, privacy, SoD, data residency, and prompt/tool security controls.",
        workstream="security_compliance",
        default_priority="P0",
        evidence_required=["control matrix", "security findings", "audit evidence"],
    ),
    SupervisorAgentRole(
        agent_id="production_monitoring_agent.v1",
        display_name="Production Monitoring Agent",
        mission="Monitor health, workflow SLA, AI runtime, security, Oracle sync, incidents, and live operational risk.",
        workstream="production_monitoring",
        default_priority="P0",
        evidence_required=["dashboard inventory", "alert rules", "incident runbooks"],
    ),
    SupervisorAgentRole(
        agent_id="data_synchronization_agent.v1",
        display_name="EBS/Fusion Data Synchronization Agent",
        mission="Design EBS/Fusion parallel-run synchronization, reconciliation, exception routing, and cutover readiness checks.",
        workstream="oracle_parallel_run",
        default_priority="P0",
        evidence_required=["mapping specification", "reconciliation report", "exception report"],
    ),
]


DEFAULT_TASKS: list[SupervisorTask] = [
    SupervisorTask(
        title="Create Supervisor Agent run ledger and task assignment API",
        description="Expose a governed Phase 2 supervisor surface for agent roster, task backlog, run ledger, risks, and release gates.",
        owner_agent_id="phase2_ai_supervisor.v1",
        priority="P0",
        phase="2A",
        acceptance_criteria=[
            "Supervisor plan is available through the API.",
            "Backlog tasks persist across process restarts.",
            "Run ledger records assigned tasks, risks, decisions, and release gates.",
        ],
        evidence_required=["API response", "persistence file", "unit tests"],
    ),
    SupervisorTask(
        title="Automate defect triage and regression gate workflow",
        description="Create a repeatable flow for discovering project errors, assigning fixes, running tests, and blocking release on critical defects.",
        owner_agent_id="code_quality_agent.v1",
        priority="P0",
        phase="2B",
        acceptance_criteria=[
            "Critical defects receive owner, severity, and target release.",
            "Regression tests are linked to each remediation task.",
            "Release gate blocks unresolved critical or high findings.",
        ],
        evidence_required=["defect backlog", "test run", "release gate result"],
    ),
    SupervisorTask(
        title="Implement security and compliance control matrix",
        description="Map platform controls to IAM, tenant isolation, audit, privacy, approvals, SoD, data residency, and prompt/tool security.",
        owner_agent_id="security_compliance_verifier.v1",
        priority="P0",
        phase="2C",
        acceptance_criteria=[
            "Every write-capable action has policy and approval checks.",
            "Compliance evidence is correlation-aware.",
            "Sensitive output controls are covered by tests.",
        ],
        evidence_required=["control matrix", "audit events", "security tests"],
    ),
    SupervisorTask(
        title="Add live production monitoring operating model",
        description="Define production health, workflow SLA, AI runtime, security, and Oracle sync monitoring signals and incident routing.",
        owner_agent_id="production_monitoring_agent.v1",
        priority="P0",
        phase="2D",
        acceptance_criteria=[
            "Monitoring signal catalog is available to the API.",
            "Incident routing points to owner agents.",
            "Dead-letter and retry operations are visible.",
        ],
        evidence_required=["dashboard payload", "alert catalog", "incident runbook"],
    ),
    SupervisorTask(
        title="Design EBS/Fusion parallel-run synchronization workflow",
        description="Create mapping, reconciliation, exception, and readiness workflow definitions for Oracle EBS and Fusion Applications parallel runs.",
        owner_agent_id="data_synchronization_agent.v1",
        priority="P0",
        phase="2E",
        acceptance_criteria=[
            "Source-of-truth and reconciliation rules are explicit.",
            "Exceptions route to owners with approval-aware remediation.",
            "Cutover readiness includes variance thresholds.",
        ],
        evidence_required=["mapping spec", "reconciliation scorecard", "exception workflow"],
    ),
]


DEFAULT_RELEASE_GATES = [
    "No critical or high open defects without an approved mitigation and owner.",
    "All write-capable workflows require security and rule decisions before execution.",
    "Contract, integration, security, and eval tests pass before release recommendation.",
    "Production monitoring covers platform, AI runtime, security, and Oracle synchronization signals.",
    "Parallel-run reconciliation meets agreed tolerance by business domain and period close cycle.",
]


class SupervisorStore:
    def __init__(self, root: Path | str = "data/supervisor") -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._tasks_path = self.root / "backlog.json"
        self._runs_path = self.root / "runs.jsonl"
        self._lock = RLock()
        self._tasks: dict[str, SupervisorTask] = {}
        self._runs: dict[str, SupervisorRun] = {}
        self._load_existing()

    def plan(self) -> SupervisorPlan:
        with self._lock:
            latest = self.runs()[0] if self._runs else None
            return SupervisorPlan(
                operating_model=(
                    "The Phase 2 AI Supervisor Agent decomposes work into specialist-agent tasks, "
                    "tracks evidence, escalates risks, and evaluates release gates before production change recommendations."
                ),
                roles=DEFAULT_ROLES,
                backlog=self.tasks(),
                latest_run=latest,
                release_gates=DEFAULT_RELEASE_GATES,
            )

    def tasks(self, status: TaskStatus | None = None) -> list[SupervisorTask]:
        with self._lock:
            tasks = sorted(self._tasks.values(), key=lambda task: (task.priority, task.phase, task.created_at))
            if status:
                return [task for task in tasks if task.status == status]
            return tasks

    def create_run(self, objective: str, task_ids: list[str] | None = None) -> SupervisorRun:
        with self._lock:
            selected = task_ids or [task.task_id for task in self.tasks() if task.priority == "P0" and task.status != "done"]
            unknown = [task_id for task_id in selected if task_id not in self._tasks]
            if unknown:
                raise KeyError(f"Unknown supervisor task ids: {', '.join(unknown)}")

            run = SupervisorRun(
                objective=objective,
                status="in_progress",
                assigned_task_ids=selected,
                risk_register=[
                    "Production write actions remain blocked until approval, monitoring, and rollback gates are validated.",
                    "EBS/Fusion parallel-run tolerances must be agreed before synchronization workflows can be release-ready.",
                ],
                release_gates=DEFAULT_RELEASE_GATES,
                decision_log=[
                    "Use the hub as the only execution boundary; specialist agents must not bypass policy, audit, or approval controls.",
                    "Start Phase 2 with P0 supervisor, defect correction, security, monitoring, and EBS/Fusion synchronization tasks.",
                ],
            )
            self._runs[run.run_id] = run
            for task_id in selected:
                task = self._tasks[task_id]
                task.status = "assigned"
                task.updated_at = datetime.now(UTC)
            self._persist_tasks()
            self._append_run(run)
            return run

    def runs(self) -> list[SupervisorRun]:
        with self._lock:
            return sorted(self._runs.values(), key=lambda run: run.created_at, reverse=True)

    def _load_existing(self) -> None:
        if self._tasks_path.exists():
            tasks = json.loads(self._tasks_path.read_text(encoding="utf-8"))
            self._tasks = {task.task_id: task for task in [SupervisorTask.model_validate(item) for item in tasks]}
        else:
            self._tasks = {task.task_id: task for task in DEFAULT_TASKS}
            self._persist_tasks()

        if self._runs_path.exists():
            for line in self._runs_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    run = SupervisorRun.model_validate_json(line)
                    self._runs[run.run_id] = run

    def _persist_tasks(self) -> None:
        payload = [task.model_dump(mode="json") for task in self.tasks()]
        self._tasks_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def _append_run(self, run: SupervisorRun) -> None:
        with self._runs_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(run.model_dump(mode="json"), sort_keys=True, separators=(",", ":")) + "\n")
