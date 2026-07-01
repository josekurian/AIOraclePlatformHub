from pathlib import Path

from fastapi.testclient import TestClient

from aioracleplatformhub.api import app
from aioracleplatformhub.supervisor import SupervisorStore


def test_supervisor_plan_includes_phase2_agents_and_release_gates(tmp_path: Path) -> None:
    store = SupervisorStore(tmp_path / "supervisor")

    plan = store.plan()

    assert plan.supervisor_agent_id == "phase2_ai_supervisor.v1"
    assert any(role.agent_id == "code_quality_agent.v1" for role in plan.roles)
    assert any(role.agent_id == "data_synchronization_agent.v1" for role in plan.roles)
    assert any(task.phase == "2E" for task in plan.backlog)
    assert any("write-capable workflows" in gate for gate in plan.release_gates)


def test_supervisor_run_assigns_p0_tasks_and_persists(tmp_path: Path) -> None:
    root = tmp_path / "supervisor"
    store = SupervisorStore(root)

    run = store.create_run("Start Phase 2 expansion execution.")
    reloaded = SupervisorStore(root)

    assert run.status == "in_progress"
    assert run.assigned_task_ids
    assert all(task.status == "assigned" for task in reloaded.tasks() if task.task_id in run.assigned_task_ids)
    assert reloaded.runs()[0].run_id == run.run_id
    assert "hub as the only execution boundary" in reloaded.runs()[0].decision_log[0]


def test_supervisor_api_endpoints_are_available() -> None:
    client = TestClient(app)

    plan = client.get("/v1/supervisor/plan")
    backlog = client.get("/v1/supervisor/backlog")
    run = client.post("/v1/supervisor/runs", json={"objective": "Start Phase 2 P0 execution."})
    runs = client.get("/v1/supervisor/runs")
    catalog = client.get("/v1/catalog")

    assert plan.status_code == 200
    assert backlog.status_code == 200
    assert run.status_code == 200
    assert runs.status_code == 200
    assert plan.json()["phase"] == "phase_2_project_expansion"
    assert run.json()["assigned_task_ids"]
    assert any(agent["agent_id"] == "phase2_ai_supervisor.v1" for agent in catalog.json()["agents"])
